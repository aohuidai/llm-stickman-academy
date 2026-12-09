"""Audit the new KV block against the encoded frames."""
import json
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFont
from full_episode import EP, ROOT, VIDEO, prepare
from engine.delivery import audio_evidence, review
from engine.media import FFMPEG, FONT, FPS, write_json
from engine.qa_verify import check_ledger, verify
from episodes.ep01_transformer.pilot_20s import query_pixels


def finish():
    _, cues, alignment, duration, board = prepare()
    drag = board.edits[0]
    panels = [(cues[i].end-.08,title) for i,title in [
        (3,'六把空椅'),(9,'连续预留'),(14,'逻辑页表'),(18,'落位后补表'),
        (20,'分叉共享'),(24,'写时复制'),(29,'尾页账单'),(33,'按需分配')]]
    panels += [(drag.motion-.04,'选中'),((drag.motion+drag.land)/2,'移动'),
               (drag.land+.02,'对齐'),(drag.end+.02,'释放')]
    masks = query_pixels
    report = verify(VIDEO,board,cues,board.edits,duration,EP/'contact-sheet.png',
                    EP/'preview.gif',panels,masks,(drag.select-.5,board.edits[-1].end+.8))
    marks = [(round(t*FPS),title) for (t,_),title in zip(board.cuts,[
        '餐厅等位','键值缓存','页表与物理槽','共享前缀','写时复制','尾页账单','按需分配'])]
    stats = json.loads((EP/'output/cache/mix.json').read_text())
    report.update(stroke_schedule=check_ledger(EP/'stroke-ledger.json',EP/'stroke-check.json'),
                  alignment=alignment,mix=stats,encoded_mix_evidence=audio_evidence(VIDEO,duration,stats),
                  chapters=marks,automated_media_checks='pass',normal_speed_audiovisual_review='pending')
    silence = subprocess.run(FFMPEG + ["-i", str(VIDEO), "-vn", "-af",
        "silencedetect=noise=-55dB:d=3", "-f", "null", "-"], capture_output=True,
        text=True, check=True).stderr
    if "silence_start:" in silence:
        raise ValueError("Encoded mix contains a silence interval of at least three seconds")
    report["silence_check"] = {"threshold_dbfs": -55, "minimum_seconds": 3,
                               "detected_intervals": 0}
    from engine.renderer import frame
    cover = Image.new('RGB',(1280,720),'#FDFDFC')
    cover.paste(frame(board,[],cues[30].end-.1).crop((95,205,335,500)),(110,246))
    draw=ImageDraw.Draw(cover)
    for x,y,title,size,color in [(100,85,'六把空椅，为什么还要等位？',78,'#1C1E21'),
          (478,257,'KV Cache 的显存分页术',51,'#2563EB'),
          (480,390,'甲　→　五号、二号',53,'#1C1E21'),
          (480,505,'乙　→　五号、八号',51,'#059669')]:
        draw.text((x,y),title,font=ImageFont.truetype(str(FONT),size),fill=color)
    cover.save(EP/'thumbnail.png')
    chapters='\n'.join(f'- {int(n/FPS)//60:02}:{int(n/FPS)%60:02} {title}' for n,title in marks)
    (EP/'publishing-kit.md').write_text("""# EP06 · KV Cache 与 PagedAttention

## 备选标题

1. 六把椅子空着，为什么还要等位？
2. vLLM 如何给第五个词元找座位？
3. 两个回答，一份前缀：白板演示写时复制
4. 九个词元占几页？算清 KV Cache 尾页浪费
5. 从餐厅订座到 GPU 页表，读懂 PagedAttention

## Bilibili / YouTube 简介

餐厅给四个人圈出十把椅子，门外又来了一桌。跟着老板把连续预留改成按需分页，再把第五个词元拖到物理二号槽。分叉产生两个回答时，哪一页可以一直共用，哪一页要先复制？片尾用九个词元算一笔尾页账。

[Kwon 等，SOSP 2023](https://doi.org/10.1145/3600006.3613165)

## 章节

"""+chapters+"""

## 置顶评论

如果分叉时最后一页刚好写满，乙追加一个词元时，还需要复制旧页吗？

#PagedAttention #vLLM #KVCache #大模型推理 #显存管理

"""+(EP/'music-credits.md').read_text())
    write_json(EP/'qa-report.json', report)
    report['perceptual_completeness_gate']=review(EP,VIDEO,'S2 EP06',report,board,marks)
    write_json(EP/'qa-report.json', report)
    dest=ROOT/'previews'/EP.name
    dest.mkdir(exist_ok=True,parents=True)
    for name in ('contact-sheet.png','thumbnail.png','preview.gif'):
        shutil.copyfile(EP/name,dest/name)


if __name__=='__main__':
    finish()
