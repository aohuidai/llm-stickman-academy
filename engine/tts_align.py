"""Record one uninterrupted Yunxi take and align cues to its service metadata."""
import asyncio
import hashlib
import json
import subprocess
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path

import edge_tts
from PIL import ImageFont

from .media import FONT, probe, sha256, write_json

VOICE = "zh-CN-YunxiNeural"
CAPTION_ORIGIN = (640, 674)


@dataclass(frozen=True)
class Cue:
    text: str
    start: float
    end: float


@lru_cache
def font():
    return ImageFont.truetype(str(FONT), 32)


@lru_cache
def glyph_ranges():
    chars = subprocess.check_output(["fc-query", "--format=%{charset}", FONT], text=True)
    ranges = []
    for item in chars.split():
        a, *b = item.split("-")
        ranges.append((int(a, 16), int(b[0] if b else a, 16)))
    return ranges


def caption_box(text):
    if not text.strip() or len(text.splitlines()) != 1 or "\n" in text or "\r" in text:
        raise ValueError("Caption must be one nonempty semantic line")
    for char in set(text):
        if not any(a <= ord(char) <= b for a, b in glyph_ranges()):
            raise ValueError(f"Missing caption glyph U+{ord(char):04X}")
    x, y = CAPTION_ORIGIN
    l, t, r, b = font().getbbox(text, anchor="mm")
    box = (x+l, y+t, x+r, y+b)
    if box[0] < 80 or box[2] > 1200 or box[1] < 648 or box[3] > 700:
        raise ValueError(f"Rephrase at a semantic break before synthesis: {text}")
    return box


def timestamp(seconds):
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def synthesize(lines, cache, srt):
    """Each authored line is a sentence. Reuse only a hash-verified identical take."""
    for line in lines:
        caption_box(line)
    script = "".join(lines)
    cache = Path(cache)
    cache.mkdir(exist_ok=True, parents=True)
    stem = hashlib.sha256((VOICE + "|+0%|" + script).encode()).hexdigest()[:16]
    audio = cache / f"{stem}.mp3"
    metadata = cache / f"{stem}.jsonl"
    receipt = cache / f"{stem}.json"
    if not (receipt.exists() and audio.exists() and metadata.exists()
            and json.loads(receipt.read_text()) == [sha256(audio), sha256(metadata)]):
        service = edge_tts.Communicate(script, VOICE, rate="+0%", boundary="SentenceBoundary")
        asyncio.run(service.save(str(audio), str(metadata)))
        write_json(receipt, [sha256(audio), sha256(metadata)])
    events = [json.loads(row) for row in metadata.read_text().splitlines()]
    events = [e for e in events if e["type"] == "SentenceBoundary"]
    # The service may emit several sentence events for one semantic caption.
    # Require exact text coverage, and retain every original boundary in the receipt.
    groups = []
    index = 0
    for line in lines:
        remaining = line
        first = index
        while remaining:
            if index >= len(events) or not events[index]["text"] or not remaining.startswith(events[index]["text"]):
                raise ValueError(f"Speech boundaries differ at caption {line!r}")
            remaining = remaining[len(events[index]["text"]):]
            index += 1
        groups.append((first, index - 1))
    if index != len(events):
        raise ValueError("Unexpected trailing speech boundaries")
    duration = float(probe(audio)["format"]["duration"])
    cues = []
    for line, (first, i) in zip(lines, groups):
        e = events[i]
        start = events[first]["offset"] / 1e7
        end = (e["offset"] + e["duration"]) / 1e7
        # Some service boundaries include the onset of the following sentence.
        next_start = events[i + 1]["offset"] / 1e7 if i+1 < len(events) else duration
        end = min(end, next_start, duration)
        if not 0 <= start < end:
            raise ValueError("Invalid service boundary")
        cues.append(Cue(line, start, end))
    Path(srt).write_text("".join(
        f"{i}\n{timestamp(c.start)} --> {timestamp(c.end)}\n{c.text}\n\n"
        for i, c in enumerate(cues, 1)))
    alignment = dict(voice=VOICE, rate="+0%", duration=duration, audio_sha256=sha256(audio),
                     raw_boundaries=events, cues=[asdict(c) for c in cues])
    return audio, cues, alignment
