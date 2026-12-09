"""Inspect decoded RGB frames, real caption masks, owner translation and encoded sound."""
import json
import math
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .audio_mix import loudness
from .media import FFMPEG, FONT, FPS, HEIGHT, SKILL, WIDTH, probe, sha256
from .tts_align import CAPTION_ORIGIN, caption_box, font


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def check_ledger(ledger, report):
    subprocess.run([sys.executable,SKILL/"scripts/b9_check_stroke_schedule.py",
                    ledger,"--report",report],check=True,stdout=subprocess.DEVNULL)
    result = json.loads(report.read_text())
    require(result["peak_simultaneous_writing"] == 1,"Pen concurrency")
    return result


def bounds(mask):
    rows = np.flatnonzero(mask.any(axis=1))
    cols = np.flatnonzero(mask.any(axis=0))
    if rows.size:
        return [int(cols[0]),int(rows[0]),int(cols[-1]),int(rows[-1])]
    return None


def expected_caption(text):
    im = Image.new("L",(WIDTH,72))
    ImageDraw.Draw(im).text((CAPTION_ORIGIN[0],CAPTION_ORIGIN[1]-648),text,anchor="mm",
                            font=font(),fill=255)
    return np.asarray(im)>65


def gif_preview(video, output, interval=None):
    # A single input stream with a fixed paper/ink palette keeps memory bounded.
    # Reserve antialiasing shades between the paper and each ink/UI color.
    from .strokes import INK, BLUE, RED, GREEN, AMBER, PAPER
    from PIL import ImageColor
    colors = []
    for color in (INK,BLUE,RED,GREEN,AMBER,"#697C96","#565656","#DEA645"):
        bg,fg = map(ImageColor.getrgb,(PAPER,color))
        colors.extend(tuple(round(b+(f-b)*i/31) for b,f in zip(bg,fg)) for i in range(32))
    palette = Image.new("RGB",(16,16))
    palette.putdata(colors)
    palette_path = output.parent/"output/cache/palette.png"
    palette.save(palette_path)
    crop = ["-ss",str(interval[0]),"-t",str(interval[1]-interval[0])] if interval else []
    subprocess.run(FFMPEG+["-v","error","-y",*crop,"-i",str(video),"-i",str(palette_path),
                   "-filter_complex","[0:v]fps=8,scale=640:360:flags=lanczos[v];"
                   "[v][1:v]paletteuse=dither=none","-threads","1","-loop","0",str(output)],check=True)
    require(output.stat().st_size<=4_000_000,"GIF size exceeds 4 MB")


def verify(video, board, cues, edit, duration, sheet_path, gif_path, panels, owner_mask, preview_interval=None):
    info = probe(video)
    v, a = ([s for s in info["streams"] if s["codec_type"] == typ][0] for typ in ("video","audio"))
    frames = round(duration*FPS)
    require((v["width"],v["height"],v["codec_name"],v["pix_fmt"],v["avg_frame_rate"]) ==
            (WIDTH,HEIGHT,"h264","yuv420p",f"{FPS}/1"),"Unexpected video format")
    require(a["codec_name"]=="aac" and int(a["channels"])==2,"Unexpected audio format")
    require(int(v["nb_frames"])==frames and abs(float(a["duration"])-duration)<1/FPS
            and abs(float(info["format"]["duration"])-duration)<1/FPS,"Duration mismatch")
    audio = loudness(video)
    require(-18<=audio["integrated_lufs"]<=-14 and audio["true_peak_dbtp"]<0,"Encoded audio level")
    require(all(x.end<=y.start for x,y in zip(cues,cues[1:])),"Overlapping captions")
    caption_rows = [dict(text=c.text, start=c.start, end=c.end, bbox=caption_box(c.text),
                         worst_mask_iou=1.0, frames_seen=0) for c in cues]
    masks = [expected_caption(c.text) for c in cues]
    edits = edit if isinstance(edit,list) else [edit]
    audits = [[] for _ in edits]
    for op in edits:
        require(not any(s.start<op.end and s.end>op.select for s in board.strokes),"Writing during drag")
        require(any(s.scene==op.scene and s.start>=op.end for s in board.strokes),"No writing resumes")
    step = lambda t: min(frames-1,math.ceil(t*FPS))
    samples = {step(t):label for t,label in panels}
    require(len(samples)==12,"Contact sheet needs 12 distinct frames")
    sheet = Image.new("RGB",(4*320,3*211),"#F1F0EC")
    labels = ImageDraw.Draw(sheet)
    small = ImageFont.truetype(str(FONT),17)
    all_bounds = [WIDTH,HEIGHT,0,0]
    min_paper = 1.0
    cmd = FFMPEG+["-v","error","-i",str(video),"-map","0:v","-threads","1","-f","rawvideo",
                  "-pix_fmt","rgb24","pipe:1"]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as decoder:
        try:
            for no in range(frames):
                raw = decoder.stdout.read(WIDTH*HEIGHT*3)
                require(len(raw)==WIDTH*HEIGHT*3,f"Truncated frame {no}")
                rgb = np.frombuffer(raw,np.uint8).reshape(HEIGHT,WIDTH,3)
                t = no/FPS
                # Filter encoder ringing; count visible ink including nib and temporary UI.
                ink = (rgb[:,:,0]<195) | (rgb[:,:,1]<195) | (rgb[:,:,2]<195)
                box = bounds(ink[:648])
                require(box and box[0]>=60 and box[1]>=48 and box[2]<=1220 and box[3]<=605,
                        f"Diagram safe area at frame {no}: {box}")
                all_bounds = [min(all_bounds[0],box[0]), min(all_bounds[1],box[1]),
                              max(all_bounds[2],box[2]), max(all_bounds[3],box[3])]
                min_paper = min(min_paper,1-ink.mean())
                cap = ink[648:]
                active = next((i for i,c in enumerate(cues) if c.start<=t<c.end),None)
                if active is None:
                    require(not cap.any(),f"Stray caption at frame {no}")
                else:
                    mask = masks[active]
                    iou = np.count_nonzero(mask & cap)/np.count_nonzero(mask | cap)
                    require(iou>.83,f"Caption glyph mismatch at frame {no}: {iou}")
                    row = caption_rows[active]
                    row["worst_mask_iou"] = min(row["worst_mask_iou"],round(iou,4))
                    row["frames_seen"] += 1
                for op,audit in zip(edits,audits):
                    if op.select-.12 <= t < op.end+.30:
                        mask_for_op = owner_mask[op.gid] if isinstance(owner_mask, dict) else owner_mask
                        actual = bounds(mask_for_op(rgb[:605]))
                        expected = op.box(t)
                        require(actual and max(abs(x-y) for x,y in zip(actual,expected))<=4,
                                f"Owner pixel bounds at {t}: {actual} vs {expected}")
                        audit.append(dict(frame=no,time_seconds=round(t,5),bounds_px=actual))
                if no in samples:
                    index = sorted(samples).index(no)
                    x,y = index%4*320,index//4*211
                    sheet.paste(Image.frombytes("RGB",(WIDTH,HEIGHT),raw).resize(
                        (320,180),Image.Resampling.LANCZOS),(x,y))
                    labels.text((x+13,y+183),f"{t:05.2f} s    {samples[no]}",font=small,fill="#424640")
            require(not decoder.stdout.read(1),"Unexpected extra frames")
        finally:
            decoder.stdout.close()
        require(decoder.wait()==0,"Video decode failed")
    require(all(r["frames_seen"] for r in caption_rows),"Caption missed the frame grid")
    evidence = []
    for op,audit in zip(edits,audits):
        positions = len({tuple(r["bounds_px"][:2]) for r in audit})
        require(positions>=10,"Insufficient intermediate motion")
        evidence.append({**op.evidence(),"encoded_frame_bounds":audit,"distinct_positions":positions,
                         "writing_paused":True,"resumed_writing":True})
    sheet.save(sheet_path)
    gif_preview(video,gif_path,preview_interval)
    return dict(sha256=sha256(video),streams=[v,a],duration_seconds=duration,frames_decoded=frames,
                audio=audio,caption_checks=caption_rows,diagram_bounds_px=all_bounds,
                min_paper_fraction=round(min_paper,5),
                editor_drag_evidence=evidence if isinstance(edit,list) else evidence[0],
                sheet_frame_indices=sorted(samples),gif_bytes=gif_path.stat().st_size)
