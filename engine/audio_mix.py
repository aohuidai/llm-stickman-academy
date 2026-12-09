"""Measure stems before applying mix gains. Keep licensed originals and edit receipts."""
import json
import re
import subprocess
from pathlib import Path

from .media import FFMPEG, NODE, SKILL, sha256

LIBRARY = SKILL / "scripts/audio-library.mjs"


def loudness(path):
    result = subprocess.run(FFMPEG + ["-i", str(path), "-vn", "-af", "ebur128=peak=true",
                            "-f", "null", "-"], capture_output=True, text=True, check=True)
    summary = result.stderr.rsplit("Summary:", 1)[-1]
    return {key: float(re.search(pattern, summary)[1]) for key, pattern in
            [("integrated_lufs", r"I:\s+([-\d.]+) LUFS"), ("true_peak_dbtp", r"Peak:\s+([-\d.]+) dBFS")]}


def wav(inputs, graph, path, duration):
    args = [v for inp in inputs for v in ("-i",str(inp))]
    subprocess.run(FFMPEG + ["-v","error","-y",*args,"-filter_complex",graph,"-map","[out]",
                   "-ar","48000","-ac","2","-threads","1","-t",str(duration),str(path)],check=True)


def mix(episode, voice, duration, music_id, effects, cache=None):
    """effects contains (library ID, frame-synchronous time in seconds, purpose)."""
    folder = episode / "audio"
    cache = cache or episode / "output/cache"
    cache.mkdir(parents=True, exist_ok=True)
    ids = list(dict.fromkeys([music_id, *(row[0] for row in effects)]))
    subprocess.run([NODE,LIBRARY.resolve(),"export","--ids",",".join(ids),"--out",folder],check=True,
                   stdout=subprocess.DEVNULL)
    items = {a["id"]:a for a in json.loads((folder/"audio-selection.json").read_text())["assets"]}
    assets = {k:folder/v["path"] for k,v in items.items()}
    for k in ids:
        if sha256(assets[k]) != items[k]["sha256"]:
            raise ValueError(f"Audio fingerprint mismatch for {k}")
    if items[music_id]["license"]["id"] != "CC-BY-4.0":
        raise ValueError("Select a CC-BY 4.0 music recording")
    narration, bed, ducked = [cache/name for name in ("narration.wav","bed.wav","ducked.wav")]
    wav([voice],"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,apad[out]",narration,duration)
    stats = loudness(narration)
    gain = -16-stats["integrated_lufs"]
    leveled = cache/"leveled.wav"
    wav([narration], f"[0:a]volume={gain}dB,alimiter=limit=0.79:level=false:latency=1[out]",
        leveled,duration)
    stats = loudness(leveled)
    wav([assets[music_id]], f"[0:a]atrim=duration={duration},afade=d=0.5,"
        f"afade=t=out:st={duration-.85}:d=0.85[out]",bed,duration)
    wav([bed,leveled], "[0:a][1:a]sidechaincompress="
        "threshold=0.035:ratio=2:attack=40:release=320[out]",ducked,duration)
    voice_level = stats["integrated_lufs"]
    music_gain = voice_level-26-loudness(ducked)["integrated_lufs"]
    filters = ["[0:a]anull[v]",f"[1:a]volume={music_gain}dB[m]"]
    stems = ["[v]","[m]"]
    sfx_levels = []
    for i,(asset,t,reason) in enumerate(effects,2):
        # Peak measure suits short taps, which can fall below the integrated LUFS gate.
        log = subprocess.run(FFMPEG+["-i",str(assets[asset]),"-af","volumedetect","-f","null","-"],
                             check=True,capture_output=True,text=True).stderr
        pk = float(re.search(r"max_volume: ([-\d.]+) dB",log)[1])
        target = stats["true_peak_dbtp"]-17
        filters.append(f"[{i}:a]volume={target-pk}dB,adelay={round(t*1000)}:all=1[s{i}]")
        stems.append(f"[s{i}]")
        sfx_levels.append(dict(id=asset,time=t,reason=reason,peak_target_dbfs=target))
    filters.append("".join(stems)+f"amix=inputs={len(stems)}:normalize=0:duration=first[out]")
    master = cache/"master.wav"
    wav([leveled,ducked,*(assets[a] for a,_,_ in effects)],";".join(filters),master,duration)
    credit = (folder/"CREDITS.md").read_text()
    (episode/"music-credits.md").write_text(credit+"\n## 本片实际编辑\n\n"
        f"《{items[music_id]['title']}》取开头 {duration:g} 秒，与白板动画同步，片头淡入 0.50 秒，片尾淡出 0.85 秒。"
        "以旁白驱动侧链压缩，音乐综合响度低于旁白 26 LU。\n\n"+
        "\n".join(f"- {items[k]['title']} · {t:.3f} 秒 · {r}。调整增益并混入立体声。" for k,t,r in effects)+"\n")
    return master, dict(music_id=music_id,music_sha256=items[music_id]["sha256"],
                        narration_lufs=voice_level,ducked_music_lufs=voice_level-26,
                        effects=sfx_levels,master=loudness(master))
