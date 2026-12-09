"""Shared tools for the fixed 720p studio delivery profile."""
import hashlib
import json
import subprocess
from pathlib import Path

WIDTH, HEIGHT, FPS = 1280, 720, 24
SKILL = Path("/home/ubuntu/.codex/skills/directing-stickman-videos")
NODE = Path("/opt/stickman-llm-studio/tools/node22/bin/node")
FONT = Path("/opt/stickman-llm-studio/fonts/LXGWWenKai-Medium.ttf")
FFMPEG = ["nice", "-n", "15", "ffmpeg", "-hide_banner", "-nostdin", "-threads", "1",
          "-filter_threads", "1", "-filter_complex_threads", "1"]


def probe(path):
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]))


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def sha256(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()
