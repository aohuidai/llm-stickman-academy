"""Reusable 1080p60 episode renderer, audio/subtitle master, preview packager, and hard QA gate.

Usage:
    python -m academy_ui.episode_builder episodes/ep02_flash_attention --workers 3 --cleanup-temp
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .audio_pipeline import compose_video, probe, stamp
from .qa_inspector import (
    _display_units,
    check_contact_sheet_visual,
    check_scene_static_rules,
    make_contact_sheet,
    verify_video,
)

BELOW_NORMAL = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
MAX_SCENE_DURATION_DRIFT_SEC = 4.0


def _pick_font(candidates: list[str], size: int, weight: int | None = None) -> ImageFont.FreeTypeFont:
    win_fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    for name in candidates:
        p = win_fonts / name
        if p.exists():
            font = ImageFont.truetype(str(p), size)
            if weight is not None and "VF" in p.name.upper():
                try:
                    font.set_variation_by_axes([weight])
                except Exception:  # noqa: BLE001
                    pass
            return font
    return ImageFont.load_default(size=size)


def _fit_text_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    candidates: list[str],
    max_size: int,
    max_width: int,
    min_size: int = 20,
    weight: int | None = None,
):
    size = max_size
    while size >= min_size:
        font = _pick_font(candidates, size, weight=weight)
        if draw.textlength(text, font=font) <= max_width:
            return font
        size -= 2
    return _pick_font(candidates, min_size, weight=weight)


def _split_spoken_clauses(text: str, max_units: float = 24.0) -> list[str]:
    """Split a long spoken narration beat into natural single-line Chinese subtitle clauses."""
    clean = " ".join(text.split())
    if _display_units(clean) <= max_units:
        return [clean]
    # Primary split at sentence-ending punctuation
    pieces = [p.strip() for p in re.split(r"(?<=[。？！；])", clean) if p.strip()]
    clauses: list[str] = []
    for piece in pieces:
        if _display_units(piece) <= max_units:
            clauses.append(piece)
            continue
        # Secondary split at commas / colons / pauses, then pack greedily
        subparts = [s.strip() for s in re.split(r"(?<=[，、：])", piece) if s.strip()]
        buf = ""
        for sp in subparts:
            if not buf:
                buf = sp
            elif _display_units(buf + sp) <= max_units:
                buf += sp
            else:
                clauses.append(buf)
                buf = sp
        if buf:
            clauses.append(buf)
    # Merge tiny trailing fragments (< 5 display units) back into the previous clause if safe
    merged: list[str] = []
    for cl in clauses:
        if merged and _display_units(cl) < 5.0 and _display_units(merged[-1] + cl) <= max_units + 2.0:
            merged[-1] += cl
        else:
            merged.append(cl)
    # Strip trailing weak comma/period for cleaner caption aesthetics while keeping ? / !
    return [re.sub(r"[，。；、]+$", "", c).strip() or c for c in merged]


def build_synced_srt(timings: dict, out_srt: Path, max_units: float = 24.0) -> Path:
    """Build a synchronized single-line SRT; expand compressed summary captions to verbatim spoken clauses."""
    cues: list[str] = []
    idx = 1
    for scene in timings["scenes"]:
        scene_start = float(scene["start"])
        for beat in scene["beats"]:
            b_start = scene_start + float(beat["start"])
            b_end = scene_start + float(beat["end"])
            narr = " ".join((beat.get("narration_zh") or beat.get("text", "")).split())
            sub = " ".join((beat.get("subtitle_zh") or narr).split())
            dur = max(0.05, b_end - b_start)
            # If subtitle is an overly compressed summary (<65% of spoken narration and beat > 5.5s), expand verbatim
            if dur >= 5.0 and len(sub) < 0.65 * len(narr):
                segments = _split_spoken_clauses(narr, max_units=max_units)
            elif _display_units(sub) > max_units + 2.0:
                segments = _split_spoken_clauses(sub, max_units=max_units)
            else:
                segments = [sub]

            weights = [max(1.0, _display_units(seg)) for seg in segments]
            total_w = sum(weights)
            cursor = b_start
            for k, (seg, w) in enumerate(zip(segments, weights)):
                seg_end = b_end if k == len(segments) - 1 else cursor + dur * (w / total_w)
                if seg_end <= cursor:
                    seg_end = cursor + 0.05
                cues.append(f"{idx}\n{stamp(round(cursor * 1000))} --> {stamp(round(seg_end * 1000))}\n{seg}\n")
                idx += 1
                cursor = seg_end
    out_srt.write_text("\n".join(cues), encoding="utf-8")
    return out_srt


def render_one_scene(
    ep_dir: Path,
    repo_dir: Path,
    idx: int,
    scene_id: str,
    filename: str,
    cls_name: str,
    expected_dur: float,
) -> dict:
    py_path = ep_dir / filename
    findings = check_scene_static_rules(py_path)
    if findings:
        raise RuntimeError(f"Static rule violation in {filename}: {findings}")

    media_dir = ep_dir / "output" / "media_1080p" / f"s{idx:02d}"
    media_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, "-m", "manim", "-qh",
        "--media_dir", str(media_dir),
        str(py_path), cls_name,
    ]
    t0 = time.time()
    print(f"[RENDER START] {scene_id} ({cls_name}) expected={expected_dur:.2f}s ...", flush=True)
    res = subprocess.run(
        cmd,
        cwd=str(repo_dir),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=BELOW_NORMAL,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Manim failed for {scene_id}:\n{res.stderr[-2500:]}\n{res.stdout[-1000:]}")

    stem = py_path.stem
    raw_mp4 = media_dir / "videos" / stem / "1080p60" / f"{cls_name}.mp4"
    if not raw_mp4.exists():
        matches = list(media_dir.rglob(f"{cls_name}.mp4"))
        if not matches:
            raise FileNotFoundError(f"Rendered MP4 not found for {cls_name} under {media_dir}")
        raw_mp4 = matches[0]

    raw_dur = float(next(s for s in probe(raw_mp4)["streams"] if s["codec_type"] == "video")["duration"])
    drift = raw_dur - expected_dur
    wall = round(time.time() - t0, 1)
    print(
        f"[RENDER DONE]  {scene_id}: raw={raw_dur:.3f}s expected={expected_dur:.3f}s drift={drift:+.3f}s wall={wall}s",
        flush=True,
    )
    if abs(drift) > MAX_SCENE_DURATION_DRIFT_SEC:
        raise RuntimeError(
            f"Scene {scene_id} duration drift {drift:+.2f}s exceeds limit +/-{MAX_SCENE_DURATION_DRIFT_SEC}s "
            f"(raw={raw_dur:.2f}s vs expected={expected_dur:.2f}s)"
        )

    norm_dir = ep_dir / "output" / "norm_1080p"
    norm_dir.mkdir(parents=True, exist_ok=True)
    norm_mp4 = norm_dir / f"{idx:02d}_{scene_id}.mp4"
    pad_sec = max(0.0, expected_dur - raw_dur + 0.5)
    vf = f"scale=1920:1080:flags=lanczos,fps=60,tpad=stop_mode=clone:stop_duration={pad_sec:.3f}"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(raw_mp4),
            "-an", "-vf", vf,
            "-t", f"{expected_dur:.6f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
            str(norm_mp4),
        ],
        check=True,
        creationflags=BELOW_NORMAL,
    )
    return dict(
        idx=idx,
        scene_id=scene_id,
        file=filename,
        class_name=cls_name,
        raw_duration=round(raw_dur, 3),
        expected_duration=round(expected_dur, 3),
        drift_sec=round(drift, 3),
        wall_sec=wall,
        norm_mp4=norm_mp4,
    )


def make_editorial_thumbnail(ep_dir: Path, master_mp4: Path, cfg: dict, duration: float, out_png: Path) -> None:
    """Create a crisp 1080p warm-paper editorial cover using Source Han Serif SC Heavy."""
    ts = float(cfg.get("thumbnail_time_sec", min(10.0, duration * 0.12)))
    ts = max(1.0, min(duration - 1.5, ts))
    raw_frame = ep_dir / "output" / "_thumb_base.png"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-ss", f"{ts:.3f}", "-i", str(master_mp4),
            "-frames:v", "1", str(raw_frame),
        ],
        check=True,
        creationflags=BELOW_NORMAL,
    )
    img = Image.open(raw_frame).convert("RGBA")
    draw = ImageDraw.Draw(img)

    # Subtle bottom editorial plate covering y=652..1080 (keeps top visual crisp and unobstructed)
    draw.rectangle([(0, 652), (1920, 1080)], fill=(248, 245, 238, 248))
    draw.line([(96, 654), (1824, 654)], fill=(207, 199, 184, 255), width=3)

    paper_tag = cfg.get("paper_tag", f"{cfg.get('ep_code', 'EP')}  ·  ARXIV:{cfg.get('arxiv_id', '')}")
    title_zh = cfg.get("title_zh", cfg.get("slug", "LLM Visual Academy"))
    subtitle_zh = cfg.get("subtitle_zh", "")
    series_tag = cfg.get("series_tag", "LLM Visual Academy · 暖白学术数形结合系列")

    mono = _fit_text_font(draw, paper_tag, ["consolab.ttf", "consola.ttf"], 27, 1720, 18)
    serif = _fit_text_font(
        draw,
        title_zh,
        ["NotoSerifSC-VF.ttf", "Noto Sans SC Bold (TrueType).otf", "Source Han Serif SC Heavy (TrueType).ttf"],
        86,
        1720,
        44,
        weight=800,
    )
    sans_sub = _fit_text_font(
        draw,
        subtitle_zh,
        ["Noto Sans SC Bold (TrueType).otf", "Noto Sans SC Medium (TrueType).otf", "NotoSansSC-VF.ttf"],
        35,
        1720,
        22,
    )
    sans_meta = _fit_text_font(
        draw,
        series_tag,
        ["Noto Sans SC Medium (TrueType).otf", "NotoSansSC-VF.ttf"],
        28,
        1720,
        20,
    )

    draw.text((100, 694), paper_tag, font=mono, fill=(90, 100, 117, 255))
    draw.text((96, 746), title_zh, font=serif, fill=(30, 36, 48, 255))
    if subtitle_zh:
        draw.text((100, 882), subtitle_zh, font=sans_sub, fill=(109, 40, 217, 255))
    draw.text((100, 954), series_tag, font=sans_meta, fill=(90, 100, 117, 255))

    img.convert("RGB").save(out_png, format="PNG")
    raw_frame.unlink(missing_ok=True)


def make_preview_gif(ep_dir: Path, master_mp4: Path, cfg: dict, duration: float, out_gif: Path) -> None:
    """Create a lightweight 640px animated highlight GIF from 2 peak visual windows."""
    tmp_dir = ep_dir / "output" / "_gif_tmp"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir, ignore_errors=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)

    raw_clips = cfg.get("gif_clips") or [
        {"start": max(2.0, duration * 0.08), "duration": 3.5},
        {"start": max(10.0, duration * 0.54), "duration": 4.0},
    ]
    clip_paths = []
    for idx, clip in enumerate(raw_clips[:3], 1):
        cdur = max(1.5, min(5.0, float(clip.get("duration", 3.5))))
        start = max(0.5, min(max(0.5, duration - cdur - 0.5), float(clip.get("start", 5.0))))
        out_clip = tmp_dir / f"c{idx}.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-ss", f"{start:.3f}", "-t", f"{cdur:.3f}", "-i", str(master_mp4),
                "-an", "-vf", "fps=10,scale=640:-1:flags=lanczos",
                "-c:v", "libx264", "-crf", "18", str(out_clip),
            ],
            check=True,
            creationflags=BELOW_NORMAL,
        )
        clip_paths.append(out_clip)

    concat_txt = tmp_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in clip_paths) + "\n", encoding="ascii")
    merged = tmp_dir / "merged.mp4"
    palette = tmp_dir / "palette.png"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(merged)],
        check=True,
        creationflags=BELOW_NORMAL,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(merged), "-vf", "palettegen=max_colors=128:stats_mode=diff", str(palette)],
        check=True,
        creationflags=BELOW_NORMAL,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(merged), "-i", str(palette), "-lavfi", "paletteuse=dither=bayer:bayer_scale=3", str(out_gif)],
        check=True,
        creationflags=BELOW_NORMAL,
    )


def build_episode(
    ep_dir: Path,
    *,
    workers: int = 3,
    min_duration: float = 140.0,
    cleanup_temp: bool = False,
) -> dict:
    ep_dir = ep_dir.resolve()
    repo_dir = ep_dir.parents[1]
    cfg_path = ep_dir / "episode_config.json"
    if not cfg_path.exists():
        raise FileNotFoundError(f"Missing {cfg_path}")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
    scenes_cfg = cfg["scenes"]
    slug = cfg["slug"]

    audio_dir = ep_dir / "output" / "audio"
    timings = json.loads((audio_dir / "narration_timings.json").read_text(encoding="utf-8-sig"))
    scene_map = {s["scene_id"]: s for s in timings["scenes"]}

    # Fail fast on static rules across all scenes before spending render compute
    static_violations = {
        sc["file"]: check_scene_static_rules(ep_dir / sc["file"]) for sc in scenes_cfg
    }
    if any(static_violations.values()):
        raise RuntimeError(f"Static rules failed before render: {json.dumps(static_violations, ensure_ascii=False)}")

    t_all = time.time()
    max_workers = max(1, min(3, int(workers)))
    scene_results: dict[int, dict] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        futs = {}
        for idx, sc in enumerate(scenes_cfg, 1):
            sid = sc["scene_id"]
            if sid not in scene_map:
                raise KeyError(f"Scene {sid} missing from narration_timings.json")
            exp_dur = float(scene_map[sid]["scene_duration"])
            fut = pool.submit(
                render_one_scene,
                ep_dir,
                repo_dir,
                idx,
                sid,
                sc["file"],
                sc["class_name"],
                exp_dur,
            )
            futs[fut] = idx
        for fut in concurrent.futures.as_completed(futs):
            idx = futs[fut]
            scene_results[idx] = fut.result()

    concat_file = ep_dir / "output" / "scenes_1080p.ffconcat"
    concat_lines = [f"file '{scene_results[i]['norm_mp4'].as_posix()}'" for i in range(1, len(scenes_cfg) + 1)]
    concat_file.write_text("\n".join(concat_lines) + "\n", encoding="ascii")

    stitched_mp4 = ep_dir / "output" / f"{slug}_picture_1080p60.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_file),
            "-c", "copy", str(stitched_mp4),
        ],
        check=True,
        creationflags=BELOW_NORMAL,
    )

    master_wav = audio_dir / timings["audio_path"]
    srt_path = build_synced_srt(timings, audio_dir / "narration_synced.srt", max_units=24.0)
    final_mp4 = ep_dir / "output" / f"{slug}-1080p60.mp4"
    scene_cues = tuple(float(s["start"]) for s in timings["scenes"])
    print(f"[COMPOSE] Mastering {final_mp4.name} (-16 LUFS + synced subtitles) ...", flush=True)
    compose_video(stitched_mp4, master_wav, srt_path, final_mp4, cue_times=scene_cues)

    (ep_dir / f"{slug}.srt").write_bytes(srt_path.read_bytes())

    qa = verify_video(final_mp4, min_duration=min_duration, min_height=1080, min_fps=58, max_silence=2.5)
    qa["size_bytes"] = final_mp4.stat().st_size
    qa["size_mib"] = round(final_mp4.stat().st_size / (1024 * 1024), 2)
    qa["build_wall_sec"] = round(time.time() - t_all, 1)
    qa["static_rules_violations"] = static_violations
    qa["scenes"] = [
        {k: v for k, v in scene_results[i].items() if k != "norm_mp4"}
        for i in range(1, len(scenes_cfg) + 1)
    ]

    sheet_png = ep_dir / "contact-sheet.png"
    make_contact_sheet(final_mp4, sheet_png, cols=4, rows=3)
    visual_qa = check_contact_sheet_visual(sheet_png, cols=4, rows=3)
    qa["visual_sanity"] = visual_qa
    qa["passed"] = bool(qa["passed"] and visual_qa["passed"] and not any(static_violations.values()))

    make_editorial_thumbnail(ep_dir, final_mp4, cfg, qa["duration"], ep_dir / "thumbnail.png")
    make_preview_gif(ep_dir, final_mp4, cfg, qa["duration"], ep_dir / "preview.gif")

    (ep_dir / "qa-report.json").write_text(json.dumps(qa, ensure_ascii=False, indent=2), encoding="utf-8")
    print("QA_REPORT:", json.dumps(qa, ensure_ascii=False), flush=True)

    if not qa["passed"]:
        raise RuntimeError(f"HARD QA FAILED for {slug}")

    if cleanup_temp:
        for rel in [
            "media_preview",
            "output/media_1080p",
            "output/norm_1080p",
            "output/_gif_tmp",
            f"output/{slug}_picture_1080p60.mp4",
            "output/scenes_1080p.ffconcat",
        ]:
            target = ep_dir / rel
            if target.is_dir():
                shutil.rmtree(target, ignore_errors=True)
            elif target.is_file():
                target.unlink(missing_ok=True)
        print(f"[CLEANUP] Removed heavy intermediate render caches for {slug}", flush=True)

    print(f"EPISODE_MASTER_BUILD_SUCCESS: {final_mp4} ({qa['size_mib']} MiB)", flush=True)
    return qa


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode_dir")
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--min-duration", type=float, default=140.0)
    parser.add_argument("--cleanup-temp", action="store_true")
    args = parser.parse_args()
    build_episode(
        Path(args.episode_dir),
        workers=args.workers,
        min_duration=args.min_duration,
        cleanup_temp=args.cleanup_temp,
    )


if __name__ == "__main__":
    main()
