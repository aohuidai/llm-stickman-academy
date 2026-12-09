"""Inspect a delivery with python -m academy_ui.qa_inspector video.mp4."""
import argparse
import ast
import io
import json
import re
import subprocess
from fractions import Fraction
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import numpy as np
from .audio_pipeline import probe, stamp
from .theme import PAPER_BG, INK

UNICODE_MATH_SCRIPT_RE = re.compile(r"[\u2070-\u209F\u00B2\u00B3\u00B9\u1D2C-\u1D6A\u221A]")
TEXT_LIKE_CALLS = {"Text", "make_token_pill", "add_section_header", "make_paper_badge"}


def make_contact_sheet(video_path, out_png, cols=3, rows=2):
    if min(cols, rows) < 1:
        raise ValueError("Contact sheet dimensions must be positive")
    stream = next(s for s in probe(video_path)["streams"] if s["codec_type"] == "video")
    fps = float(Fraction(stream["avg_frame_rate"]))
    duration = float(stream["duration"])
    w, h, footer = 640, round(640*stream["height"]/stream["width"]), 32
    sheet = Image.new("RGB", (cols*w, rows*(h+footer)), PAPER_BG)
    draw = ImageDraw.Draw(sheet)
    for i in range(cols*rows):
        time = max(0, min(duration-1/fps, duration*(i+.5)/(rows*cols)))
        frame = subprocess.check_output(["ffmpeg","-v","error","-ss",str(time),"-i",str(video_path),
            "-map","0:v:0","-frames:v","1","-vf",f"scale={w}:{h}","-f","image2pipe","-c:v","png","-"])
        x, y = i%cols*w, i//cols*(h+footer)
        sheet.paste(Image.open(io.BytesIO(frame)), (x,y))
        draw.text((x+12,y+h+5), stamp(round(time*1000)), fill=INK, font=ImageFont.load_default(size=17))
    sheet.save(out_png, format="PNG")
    return Path(out_png)


def verify_video(video_path, min_duration=15.0, *, min_height=480, min_fps=15, max_silence=2.0):
    """Check 16:9 preview-or-better picture and decode audio for long silent intervals."""
    info = probe(video_path)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    audio = next((s for s in info["streams"] if s["codec_type"] == "audio"), {})
    w, h = video.get("width",0), video.get("height",0)
    duration = float(video.get("duration", info["format"].get("duration", 0)))
    ratio = video.get("avg_frame_rate","0")
    fps = float(Fraction(ratio)) if ratio != "0/0" else 0
    silences = []
    if audio:
        log = subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",str(video_path),"-map","0:a:0",
            "-af",f"silencedetect=noise=-50dB:d={max_silence}","-f","null","-"],
            check=True, capture_output=True).stderr.decode(errors="replace")
        start = 0
        for kind, number in re.findall(r"silence_(start|end):\s*([0-9.eE+-]+)", log):
            if kind == "start":
                start = float(number)
            else:
                silences.append({"start":start,"end":float(number)})
    checks = dict(resolution=h >= min_height and abs(w-h*16/9)<=2, fps=fps>=min_fps,
                  duration=duration>=min_duration, audio=bool(audio), silence=bool(audio) and not silences)
    return dict(passed=all(checks.values()), checks=checks, width=w, height=h, fps=fps,
                duration=duration, audio_codec=audio.get("codec_name"), silences=silences)


def check_scene_static_rules(py_path, max_chinese_chars=28):
    tree = ast.parse(Path(py_path).read_text(encoding="utf-8-sig"))
    findings = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        name = getattr(func, "attr", getattr(func, "id", ""))
        if name == "set_color_by_tex":
            findings.append(dict(line=node.lineno, rule="set_color_by_tex"))
        if name in TEXT_LIKE_CALLS:
            str_nodes = list(node.args) + [kw.value for kw in node.keywords if kw.arg in ("text", "ep_tag", "chapter_title", "citation_text")]
            literal = "".join(
                n.value
                for arg in str_nodes
                for n in ast.walk(arg)
                if isinstance(n, ast.Constant) and isinstance(n.value, str)
            )
            if name == "Text" and len(re.findall(r"[\u3400-\u9fff]", literal)) > max_chinese_chars:
                findings.append(dict(line=node.lineno, rule="long_chinese_text"))
            bad_glyphs = UNICODE_MATH_SCRIPT_RE.findall(literal)
            if bad_glyphs:
                findings.append(dict(line=node.lineno, rule="unicode_math_script", glyphs=sorted(set(bad_glyphs))))
    return findings


def check_contact_sheet_visual(sheet_png, cols=4, rows=3, footer_px=32):
    """Verify warm-paper backdrop compliance and non-blank visual density across contact-sheet tiles."""
    img = np.asarray(Image.open(sheet_png).convert("RGB"), dtype=float)
    h, w, _ = img.shape
    tw, th = w // cols, h // rows
    paper = np.array([248.0, 245.0, 238.0])
    paper_ratios, ink_ratios, dark_ratios = [], [], []
    for r in range(rows):
        for c in range(cols):
            y1 = max(r * th + 1, (r + 1) * th - footer_px)
            tile = img[r * th:y1, c * tw:(c + 1) * tw]
            dist = np.linalg.norm(tile - paper, axis=-1)
            paper_ratios.append(float((dist < 28.0).mean()))
            ink_ratios.append(float((dist >= 32.0).mean()))
            dark_ratios.append(float((tile.mean(axis=-1) < 55.0).mean()))
    active_frac = sum(1 for x in ink_ratios if x >= 0.015) / max(1, len(ink_ratios))
    checks = dict(
        warm_paper=min(paper_ratios) >= 0.45,
        not_dark_mode=max(dark_ratios) <= 0.35,
        non_blank_mean=float(np.mean(ink_ratios)) >= 0.02,
        non_blank_tiles=active_frac >= 0.80,
    )
    return dict(
        passed=all(checks.values()),
        checks=checks,
        min_paper_ratio=round(min(paper_ratios), 3),
        mean_ink_ratio=round(float(np.mean(ink_ratios)), 3),
        max_dark_ratio=round(max(dark_ratios), 3),
        active_tile_fraction=round(active_frac, 3),
    )


def _display_units(text):
    units = 0.0
    for ch in text:
        units += 1.0 if "\u3400" <= ch <= "\u9fff" or ord(ch) > 0x2E80 else 0.55
    return units


def validate_narration_json(narration_path, max_subtitle_units=26.0, min_scenes=3):
    """Validate structure, timing safety, and single-line subtitle budgets of narration.json."""
    spec = json.loads(Path(narration_path).read_text(encoding="utf-8-sig"))
    if isinstance(spec, list):
        grouped = {}
        for beat in spec:
            grouped.setdefault(beat["scene_id"], []).append(beat)
        scenes = [{"scene_id": k, "beats": v} for k, v in grouped.items()]
    else:
        scenes = spec.get("scenes", [])
    errors = []
    total_zh = 0
    beat_count = 0
    if len(scenes) < min_scenes:
        errors.append(f"Expected at least {min_scenes} scenes, got {len(scenes)}")
    for scene in scenes:
        sid = scene.get("scene_id", "unknown")
        beats = scene.get("beats", [])
        if not beats:
            errors.append(f"Scene {sid} has no beats")
        for idx, beat in enumerate(beats, 1):
            beat_count += 1
            narr = " ".join((beat.get("narration_zh") or beat.get("text", "")).split())
            sub = " ".join((beat.get("subtitle_zh") or narr).split())
            pause = beat.get("pause_after_sec", 0)
            if not narr:
                errors.append(f"{sid} beat {idx}: empty narration")
            if not isinstance(pause, (int, float)) or not np.isfinite(pause) or pause < 0 or pause > 3.0:
                errors.append(f"{sid} beat {idx}: invalid pause_after_sec={pause}")
            units = _display_units(sub)
            if units > max_subtitle_units:
                errors.append(f"{sid} beat {idx}: subtitle too long ({units:.1f} units > {max_subtitle_units}): {sub}")
            total_zh += len(re.findall(r"[\u3400-\u9fff]", narr))
    return dict(passed=not errors, scenes=len(scenes), beats=beat_count, total_zh_chars=total_zh, errors=errors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video")
    parser.add_argument("--min-duration", type=float, default=15)
    parser.add_argument("--sheet")
    args = parser.parse_args()
    report = verify_video(args.video, args.min_duration)
    print(json.dumps(report, indent=2))
    if args.sheet:
        make_contact_sheet(args.video, args.sheet)
    raise SystemExit(int(not report["passed"]))
