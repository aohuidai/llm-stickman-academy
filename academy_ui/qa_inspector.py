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
from .audio_pipeline import probe, stamp
from .theme import PAPER_BG, INK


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
        if name == "Text":
            arg = node.args[0] if node.args else next((kw.value for kw in node.keywords if kw.arg=="text"), None)
            if arg:
                literal = "".join(n.value for n in ast.walk(arg)
                                  if isinstance(n, ast.Constant) and isinstance(n.value,str))
                if len(re.findall(r"[\u3400-\u9fff]", literal)) > max_chinese_chars:
                    findings.append(dict(line=node.lineno, rule="long_chinese_text"))
    return findings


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
