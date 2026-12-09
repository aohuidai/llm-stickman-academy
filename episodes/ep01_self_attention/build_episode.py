"""Build EP01 (Attention Is All You Need · Self-Attention) at 1080p60 with locked audio, subtitles, previews, and QA."""
from __future__ import annotations

import concurrent.futures
import json
import os
import subprocess
import sys
import time
from pathlib import Path

EP_DIR = Path(__file__).resolve().parent
REPO_DIR = EP_DIR.parents[1]
if str(REPO_DIR) not in sys.path:
    sys.path.insert(0, str(REPO_DIR))

from academy_ui.audio_pipeline import compose_video, probe
from academy_ui.qa_inspector import check_scene_static_rules, make_contact_sheet, verify_video

SCENES = [
    ("scene_01_hook", "scene_01_hook.py", "Scene01Hook"),
    ("scene_02_qkv_geometry", "scene_02_qkv_geometry.py", "Scene02QKVGeometry"),
    ("scene_03_sqrt_dk", "scene_03_sqrt_dk.py", "Scene03SqrtDk"),
    ("scene_04_value_multihead", "scene_04_value_multihead.py", "Scene04ValueMultihead"),
    ("scene_05_synthesis", "scene_05_synthesis.py", "Scene05Synthesis"),
]

BELOW_NORMAL = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)


def render_one_scene(idx: int, scene_id: str, filename: str, cls_name: str, expected_dur: float) -> Path:
    py_path = EP_DIR / filename
    findings = check_scene_static_rules(py_path)
    if findings:
        raise RuntimeError(f"Static rule violation in {filename}: {findings}")

    media_dir = EP_DIR / "output" / "media_1080p" / f"s{idx:02d}"
    media_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, "-m", "manim", "-qh",
        "--media_dir", str(media_dir),
        str(py_path), cls_name,
    ]
    t0 = time.time()
    print(f"[RENDER START] {scene_id} ({cls_name}) ...", flush=True)
    res = subprocess.run(
        cmd,
        cwd=str(REPO_DIR),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=BELOW_NORMAL,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Manim failed for {scene_id}:\n{res.stderr[-2000:]}\n{res.stdout[-1000:]}")

    stem = py_path.stem
    raw_mp4 = media_dir / "videos" / stem / "1080p60" / f"{cls_name}.mp4"
    if not raw_mp4.exists():
        matches = list(media_dir.rglob(f"{cls_name}.mp4"))
        if not matches:
            raise FileNotFoundError(f"Rendered MP4 not found for {cls_name} under {media_dir}")
        raw_mp4 = matches[0]

    raw_dur = float(next(s for s in probe(raw_mp4)["streams"] if s["codec_type"] == "video")["duration"])
    print(f"[RENDER DONE]  {scene_id}: raw={raw_dur:.3f}s expected={expected_dur:.3f}s wall={time.time()-t0:.1f}s", flush=True)

    # Frame-accurate duration lock (video only, 1920x1080 60fps yuv420p) so zero cumulative sync drift occurs
    norm_dir = EP_DIR / "output" / "norm_1080p"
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
    return norm_mp4


def make_editorial_thumbnail(master_mp4: Path, out_png: Path) -> None:
    """Create a crisp 1080p warm-paper editorial thumbnail from Scene 3's signature visual + title banner."""
    from PIL import Image, ImageDraw, ImageFont

    # Extract clean 1920x1080 frame from Scene 1 peak chord (~00:00:08.5)
    raw_frame = EP_DIR / "output" / "_thumb_base.png"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-ss", "8.6", "-i", str(master_mp4),
            "-frames:v", "1", str(raw_frame),
        ],
        check=True,
    )
    img = Image.open(raw_frame).convert("RGBA")
    draw = ImageDraw.Draw(img)

    # Subtle bottom-left warm editorial banner covering only the empty lower strip cleanly
    win_fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    serif = ImageFont.truetype(str(win_fonts / "NotoSerifSC-VF.ttf"), 84)
    sans = ImageFont.truetype(str(win_fonts / "NotoSansSC-VF.ttf"), 34)
    mono = ImageFont.truetype(str(win_fonts / "consola.ttf"), 28)

    # Draw crisp bottom warm-paper panel (y=680..1080) with subtle hairline rule
    draw.rectangle([(0, 660), (1920, 1080)], fill=(248, 245, 238, 245))
    draw.line([(96, 662), (1824, 662)], fill=(207, 199, 184, 255), width=3)

    draw.text((100, 704), "EP 01  ·  ATTENTION IS ALL YOU NEED (VASWANI ET AL., 2017)", font=mono, fill=(90, 100, 117, 255))
    draw.text((96, 762), "自注意力的几何本质", font=serif, fill=(30, 36, 48, 255))
    draw.text((100, 886), "从原论文 Figure 4 跨词指代、点积投影到脚注 4 缩放因子 √d_k", font=sans, fill=(109, 40, 217, 255))
    draw.text((100, 956), "LLM Visual Academy · 暖白学术数形结合系列", font=sans, fill=(90, 100, 117, 255))

    img.convert("RGB").save(out_png, format="PNG")
    raw_frame.unlink(missing_ok=True)


def make_preview_gif(master_mp4: Path, out_gif: Path) -> None:
    """Create a lightweight 640px animated highlight GIF (Scene 1 chord + Scene 3 Softmax snap-back)."""
    tmp_dir = EP_DIR / "output" / "_gif_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    clip1 = tmp_dir / "c1.mp4"
    clip2 = tmp_dir / "c2.mp4"
    palette = tmp_dir / "palette.png"

    # 3.5s from Scene 1 (6.5s..10.0s: plum chord sweep) + 4.5s from Scene 3 (~103.5s..108.0s: sqrt(d_k) snap-back)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-ss", "6.2", "-t", "3.6", "-i", str(master_mp4),
         "-an", "-vf", "fps=10,scale=640:-1:flags=lanczos", "-c:v", "libx264", "-crf", "18", str(clip1)],
        check=True,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-ss", "101.5", "-t", "4.4", "-i", str(master_mp4),
         "-an", "-vf", "fps=10,scale=640:-1:flags=lanczos", "-c:v", "libx264", "-crf", "18", str(clip2)],
        check=True,
    )
    concat_txt = tmp_dir / "concat.txt"
    concat_txt.write_text(f"file '{clip1.as_posix()}'\nfile '{clip2.as_posix()}'\n", encoding="ascii")
    merged = tmp_dir / "merged.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
         "-c", "copy", str(merged)],
        check=True,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(merged),
         "-vf", "palettegen=max_colors=128:stats_mode=diff", str(palette)],
        check=True,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(merged), "-i", str(palette),
         "-lavfi", "paletteuse=dither=bayer:bayer_scale=3", str(out_gif)],
        check=True,
    )


def main() -> None:
    audio_dir = EP_DIR / "output" / "audio"
    timings = json.loads((audio_dir / "narration_timings.json").read_text(encoding="utf-8-sig"))
    scene_map = {s["scene_id"]: s for s in timings["scenes"]}

    # 1. Parallel 1080p60 rendering across 3 worker threads (BelowNormal priority)
    t_all = time.time()
    norm_paths: dict[int, Path] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futs = {}
        for idx, (sid, fname, cls_name) in enumerate(SCENES, 1):
            exp_dur = float(scene_map[sid]["scene_duration"])
            futs[pool.submit(render_one_scene, idx, sid, fname, cls_name, exp_dur)] = idx
        for fut in concurrent.futures.as_completed(futs):
            idx = futs[fut]
            norm_paths[idx] = fut.result()

    # 2. Stitch normalized 1080p60 scenes seamlessly
    concat_file = EP_DIR / "output" / "scenes_1080p.ffconcat"
    concat_lines = [f"file '{norm_paths[i].as_posix()}'" for i in range(1, len(SCENES) + 1)]
    concat_file.write_text("\n".join(concat_lines) + "\n", encoding="ascii")

    stitched_mp4 = EP_DIR / "output" / "ep01_picture_1080p60.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_file),
            "-c", "copy", str(stitched_mp4),
        ],
        check=True,
        creationflags=BELOW_NORMAL,
    )

    # 3. Compose final master with -16 LUFS audio, subtle scene-boundary chimes, and warm-paper Noto Sans SC captions
    master_wav = audio_dir / timings["audio_path"]
    srt_path = audio_dir / "narration.srt"
    final_mp4 = EP_DIR / "output" / "ep01-self-attention-1080p60.mp4"
    scene_cues = tuple(float(s["start"]) for s in timings["scenes"])
    print("[COMPOSE] Mastering 1080p60 video + audio (-16 LUFS) + subtitles ...", flush=True)
    compose_video(stitched_mp4, master_wav, srt_path, final_mp4, cue_times=scene_cues)

    # Copy SRT to tracked episode root
    (EP_DIR / "ep01-self-attention.srt").write_bytes(srt_path.read_bytes())

    # 4. Run hard QA verification & generate 12-frame master contact sheet, thumbnail, and preview GIF
    qa = verify_video(final_mp4, min_duration=180.0, min_height=1080, min_fps=58, max_silence=2.5)
    qa["size_bytes"] = final_mp4.stat().st_size
    qa["size_mib"] = round(final_mp4.stat().st_size / (1024 * 1024), 2)
    qa["build_wall_sec"] = round(time.time() - t_all, 1)
    qa["static_rules_violations"] = {
        fname: check_scene_static_rules(EP_DIR / fname) for _, fname, _ in SCENES
    }
    (EP_DIR / "qa-report.json").write_text(json.dumps(qa, ensure_ascii=False, indent=2), encoding="utf-8")

    make_contact_sheet(final_mp4, EP_DIR / "contact-sheet.png", cols=4, rows=3)
    make_editorial_thumbnail(final_mp4, EP_DIR / "thumbnail.png")
    make_preview_gif(final_mp4, EP_DIR / "preview.gif")

    print("QA_REPORT:", json.dumps(qa, ensure_ascii=False), flush=True)
    if not qa["passed"] or any(qa["static_rules_violations"].values()):
        raise SystemExit("HARD QA FAILED!")
    print(f"EP01_MASTER_BUILD_SUCCESS: {final_mp4} ({qa['size_mib']} MiB)", flush=True)


if __name__ == "__main__":
    main()
