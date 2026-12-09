"""Run python -m academy_ui.audio_pipeline narration.json output_directory.

Input: {"scenes":[{"scene_id":"intro","beats":[{"text":"注意力。","pause_after_sec":0.3}]}]}.
Beat times are scene-local seconds. SRT times are episode-global. Paths are
relative to the timings file. A run publishes its manifest after all clips exist.
"""
import argparse
import asyncio
import json
import os
import re
import subprocess
import wave
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
from urllib.request import getproxies

import edge_tts
import aiohttp
import numpy as np
from scipy.io import wavfile
from PIL import Image, ImageDraw, ImageFont
from .theme import INK, PAPER_BG, SANS_FONT

VOICE = "zh-CN-YunyangNeural"
SR = 24000


def probe(path):
    result = subprocess.check_output(["ffprobe", "-v", "error", "-show_streams",
                                      "-show_format", "-of", "json", str(path)])
    return json.loads(result)


def stamp(ms):
    seconds, ms = divmod(ms, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"


async def _speak(line, path, voice, rate, pitch, proxy):
    routes = [proxy] if proxy is not None else list(dict.fromkeys([getproxies().get("https"), None]))
    for i, route in enumerate(routes):
        try:
            await edge_tts.Communicate(line, voice, rate=rate, pitch=pitch, proxy=route,
                                       connect_timeout=8, receive_timeout=25).save(str(path))
            return
        except (aiohttp.ClientError, edge_tts.exceptions.EdgeTTSException, TimeoutError):
            if i == len(routes)-1:
                raise


async def build_narration(narration_json, out_dir, *, voice=VOICE, rate="+0%", pitch="+0Hz", proxy=None):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    spec = json.loads(Path(narration_json).read_text(encoding="utf-8-sig"))
    if isinstance(spec, list):
        spec = {"scenes": [{"scene_id": sid, "beats": list(beats)}
                           for sid, beats in groupby(spec, key=lambda beat: beat["scene_id"])]}
    scenes, cues, episode_samples = [], [], 0
    with TemporaryDirectory(dir=out) as tmp:
        work = Path(tmp)
        assets = work / ("audio_" + uuid4().hex)
        assets.mkdir()
        for i, scene in enumerate(spec["scenes"], 1):
            beats, chunks, samples = [], [], 0
            for j, beat in enumerate(scene["beats"], 1):
                line = " ".join((beat.get("narration_zh") or beat.get("text", "")).split())
                subtitle = " ".join(beat.get("subtitle_zh", line).split())
                pause = float(beat.get("pause_after_sec", 0))
                if not line or not np.isfinite(pause) or pause < 0:
                    raise ValueError("Each beat needs text and a finite nonnegative pause")
                clip = assets / f"s{i:02}_b{j:03}.mp3"
                await _speak(line, clip, voice, rate, pitch, proxy)
                wav = clip.with_suffix(".wav")
                subprocess.run(["ffmpeg","-loglevel","error","-i",clip,"-ar",str(SR),"-ac","1",wav], check=True)
                duration = float(probe(wav)["streams"][0]["duration"])
                _, data = wavfile.read(wav)
                start = samples
                samples += len(data)
                beats.append(dict(beat, text=line, start=start/SR, end=samples/SR,
                                  duration_ms=round(duration*1000), audio_path=wav.relative_to(work).as_posix()))
                begin, end = [stamp(round((episode_samples+n)*1000/SR)) for n in (start, samples)]
                cues.append(f"{len(cues)+1}\n{begin} --> {end}\n{subtitle}\n")
                gap = round(pause*SR)
                chunks.extend([data, np.zeros(gap, dtype=np.int16)])
                samples += gap
            track = assets / f"scene_{i:02}.wav"
            wavfile.write(track, SR, np.concatenate(chunks))
            scenes.append(dict(scene_id=scene.get("scene_id", i), beats=beats,
                               start=episode_samples/SR, scene_duration=samples/SR,
                               audio_path=track.relative_to(work).as_posix()))
            episode_samples += samples
        master = assets/"episode.wav"
        with wave.open(str(master), "wb") as episode:
            episode.setparams((1, 2, SR, 0, "NONE", "not compressed"))
            for scene in scenes:
                with wave.open(str(work/scene["audio_path"]), "rb") as source:
                    while chunk := source.readframes(SR):
                        episode.writeframesraw(chunk)
        manifest = dict(scenes=scenes, duration=episode_samples/SR,
                        audio_path=master.relative_to(work).as_posix())
        assets.rename(out/assets.name)
        for name, content in [("narration.srt", "\n".join(cues)),
                              ("narration_timings.json", json.dumps(manifest, ensure_ascii=False, indent=2))]:
            path = work/name
            path.write_text(content, encoding="utf-8")
            path.replace(out/name)
    return manifest


def _seconds(value):
    h, m, s, ms = map(int, re.split("[:,]", value.strip()))
    return h*3600+m*60+s+ms/1000


def _subtitle_strip(work, srt, width, height, duration, font_path):
    """FFconcat sparse RGBA cues keep memory independent of episode duration."""
    font_path = font_path or Path(os.environ.get("WINDIR", "C:/Windows"))/"Fonts"/"NotoSansSC-VF.ttf"
    font = ImageFont.truetype(str(font_path), max(12, round(height*.042)))
    if SANS_FONT not in font.getname()[0]:
        raise ValueError(f"Expected {SANS_FONT}, found {font.getname()}")
    blank = Image.new("RGBA", (width, round(height*.10)))
    blank.save(work/"blank.png")
    timeline = []
    def hold(filename, seconds):
        if seconds > 0:
            timeline.extend([f"file '{filename}'", "option framerate 1000", f"duration {seconds:.6f}"])
    cursor = 0
    for i, block in enumerate(re.split(r"\n\s*\n", Path(srt).read_text(encoding="utf-8-sig").strip())):
        if not block:
            continue
        _, times, *lines = block.splitlines()
        start, end = map(_seconds, times.split("-->"))
        if start < cursor or end <= start:
            raise ValueError("Subtitle cues must be ordered and non-overlapping")
        hold("blank.png", start-cursor)
        text = " ".join(lines)
        size = min(font.size, max(1, int(font.size*width*.90/max(1,font.getlength(text)))))
        img = blank.copy()
        ImageDraw.Draw(img).text((width/2,img.height/2), text, font=font.font_variant(size=size),
                                 fill=INK, stroke_width=max(1,height//600), stroke_fill=PAPER_BG, anchor="mm")
        name = f"cue{i}.png"
        img.save(work/name)
        hold(name, end-start)
        cursor = end
    hold("blank.png", duration-cursor)
    timeline.append("file 'blank.png'")
    (work/"strip.ffconcat").write_text("\n".join(timeline)+"\n", encoding="ascii")


def compose_video(video_path, audio_path, srt_path, out_path, *, cue_times=(0,), font_path=None):
    """Burn an episode SRT over a picture-locked video with a matching narration track."""
    video, audio, dest = map(lambda p: Path(p).resolve(), (video_path, audio_path, out_path))
    stream = next(s for s in probe(video)["streams"] if s["codec_type"] == "video")
    duration = float(stream["duration"])
    audio_duration = float(probe(audio)["format"]["duration"])
    if abs(duration-audio_duration) > 0.15:
        raise ValueError(f"Picture and narration durations differ: {duration:g}s vs {audio_duration:g}s")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        work = Path(tmp)
        _subtitle_strip(work, srt_path, stream["width"], stream["height"], duration, font_path)
        # Damped fundamental and inharmonic overtone, with a soft mallet attack.
        t = np.arange(round(.4*SR))/SR
        note = .014*(1-np.exp(-t/.005))*np.exp(-t/.075)*(
            np.sin(2*np.pi*392*t)+.28*np.sin(2*np.pi*1031*t))
        effects = np.zeros(round(duration*SR), dtype=np.float32)
        for when in cue_times:
            index = round(when*SR)
            if 0 <= index < len(effects):
                segment = effects[index:index+len(note)]
                segment += note[:len(segment)]
        wavfile.write(work/"effects.wav", SR, effects)
        mix = "[1:a][2:a]amix=inputs=2:normalize=0"
        cmd = ["ffmpeg","-hide_banner","-nostats","-i",video,"-i",audio,"-i","effects.wav"]
        measurement = subprocess.run(cmd+["-filter_complex",mix+",loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json[a]",
            "-map","[a]","-f","null","-"],cwd=work, capture_output=True, check=True).stderr.decode(errors="replace")
        stats = json.loads(measurement[measurement.rindex("{"):measurement.rindex("}")+1])
        norm = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={stats['input_i']}:"
                f"measured_TP={stats['input_tp']}:measured_LRA={stats['input_lra']}:"
                f"measured_thresh={stats['input_thresh']}:offset={stats['target_offset']}:linear=true")
        # Check the resampled master: short gated speech can shift after loudnorm.
        master = work/"normalized.wav"
        subprocess.run(cmd+["-loglevel","error","-filter_complex",mix+","+norm+"[a]",
                            "-map","[a]","-ar","48000","-c:a","pcm_f32le",master], cwd=work, check=True)
        def integrated(path):
            log = subprocess.run(["ffmpeg","-nostats","-i",path,"-map","0:a:0","-af",
                                  "loudnorm=print_format=json","-f","null","-"],
                                 check=True, capture_output=True).stderr.decode(errors="replace")
            value = float(json.loads(log[log.rindex("{"):log.rindex("}")+1])["input_i"])
            if not np.isfinite(value):
                raise ValueError("Narration has no measurable integrated loudness")
            return value

        gain = -16 - integrated(master)
        def gain_filter():
            return f"volume={gain}dB,alimiter=limit=0.96:level=0:latency=1"
        graph = "[0:v][2:v]overlay=0:H-h-H*0.028[v]"
        rendered = work/("render"+dest.suffix)
        subprocess.run(["ffmpeg","-loglevel","error","-i",video,"-i",master,"-f","concat",
                            "-safe","0","-i","strip.ffconcat","-filter_complex",graph,
                            "-map","[v]","-map","1:a","-af",gain_filter(),"-c:v","libx264",
                            "-pix_fmt","yuv420p","-c:a","aac","-ar","48000","-t",str(duration),rendered],
                       cwd=work, check=True)
        for iteration in range(3):
            error = -16 - integrated(rendered)
            if abs(error) <= 0.3:
                break
            gain += error
            revised = work/(f"gain{iteration}"+dest.suffix)
            subprocess.run(["ffmpeg","-v","error","-i",rendered,"-i",master,"-map","0:v:0",
                            "-map","1:a","-c:v","copy","-af",gain_filter(),"-c:a","aac",
                            "-ar","48000","-t",str(duration),revised], check=True)
            rendered = revised
        rendered.replace(dest)
    return dest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("narration_json")
    parser.add_argument("out_dir")
    parser.add_argument("--voice", default=VOICE)
    parser.add_argument("--rate", default="+0%")
    parser.add_argument("--pitch", default="+0Hz")
    parser.add_argument("--proxy")
    asyncio.run(build_narration(**vars(parser.parse_args())))
