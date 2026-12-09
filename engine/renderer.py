"""Paint a single antialiased frame at a time and feed a single x264 encoder."""
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from .media import FFMPEG, FPS, HEIGHT, WIDTH
from .strokes import PAPER
from .tts_align import CAPTION_ORIGIN, caption_box, font

SCALE = 2


def frame(board, cues, t):
    scene = next(name for start,name in reversed(board.cuts) if start <= t)
    edits = {e.gid:e for e in board.edits if e.scene == scene and e.select <= t}
    img = Image.new("RGB",(WIDTH*SCALE,HEIGHT*SCALE),PAPER)
    d = ImageDraw.Draw(img)
    nib = None
    for s in board.strokes:
        if s.scene != scene or t < s.start:
            continue
        pts = s.visible(t)
        dx,dy = edits[s.gid].offset(t) if s.gid in edits else (0,0)
        if hasattr(board, "motion_offset"):
            mx,my = board.motion_offset(scene,s.gid,t)
            dx,dy = dx+mx,dy+my
        xy = [(round((x+dx)*SCALE),round((y+dy)*SCALE)) for x,y in pts]
        width = round(s.width*SCALE)
        d.line(xy, fill=s.color, width=width,joint="curve")
        for x,y in (xy[0],xy[-1]):
            r = width/2
            d.ellipse((x-r,y-r,x+r,y+r),fill=s.color)
        if t < s.end:
            nib = xy[-1]
    if nib:
        x,y = nib
        shape = [(0,0),(2,-8),(13,-21),(18,-17),(7,-4)]
        pts = [(x+a*SCALE,y+b*SCALE) for a,b in shape]
        d.polygon(pts,fill="#DEA645",outline="#493E30",width=SCALE)
        d.polygon([pts[0],pts[1],pts[-1]],fill="#272421")
    for e in edits.values():
        e.ui(d,t,SCALE)
    img = img.resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS)
    for cue in cues:
        if cue.start <= t < cue.end:
            ImageDraw.Draw(img).text(CAPTION_ORIGIN,cue.text,anchor="mm",font=font(),fill="#565656")
            break
    return img


def render(board, cues, audio, output, duration):
    if board.clock > duration or board.cuts[0][0] != 0:
        raise ValueError("Animation falls outside the output interval")
    for c in cues:
        caption_box(c.text)
    target = Path(output)
    staging = target.with_suffix(".partial.mp4")
    cmd = FFMPEG + ["-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",
                    f"{WIDTH}x{HEIGHT}","-r",str(FPS),"-i","pipe:0","-i",str(audio),
                    "-map","0:v","-map","1:a","-c:v","libx264","-threads:v","1",
                    "-preset","medium","-crf","22","-pix_fmt","yuv420p","-c:a","aac",
                    "-threads:a","1","-b:a","160k","-t",str(duration),"-movflags","+faststart",str(staging)]
    try:
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
            try:
                for i in range(round(duration*FPS)):
                    encoder.stdin.write(frame(board,cues,i/FPS).tobytes())
            finally:
                encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError("Video encode failed")
        staging.replace(target)
    finally:
        staging.unlink(missing_ok=True)
