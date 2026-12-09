"""Audit the four draft tokens against the encoded frames."""
import json
import shutil

import subprocess
from PIL import Image, ImageDraw, ImageFont
from full_episode import EP, ROOT, VIDEO, prepare, CHAPTERS
from engine.delivery import audio_evidence, review
from engine.media import FFMPEG, FONT, FPS, write_json
from engine.qa_verify import check_ledger, verify
from episodes.ep01_transformer.pilot_20s import query_pixels


def finish():
    _, cues, alignment, duration, board = prepare()
    drag = board.edits[0]
    panels = [(cues[i].end-.08,title) for i,title in [
        (3,'每步读取权重'),(7,'助手起草'),(14,'接受率'),(17,'拒收并截断'),
        (20,'两份分布'),(26,'补足缺口'),(28,'还原目标分布'),(33,'速度账本')]]
    panels += [(drag.motion-.04,'选中'),((drag.motion+drag.land)/2,'移动'),
               (drag.land+.02,'对齐'),(drag.end+.02,'释放')]
    masks = query_pixels
    report = verify(VIDEO,board,cues,board.edits,duration,EP/'contact-sheet.png',
                    EP/'preview.gif',panels,masks,(drag.select-.5,board.edits[-1].end+.8))
    marks = [(round(t*FPS),title) for (t,_),title in zip(board.cuts,CHAPTERS)]
    stats = json.loads((EP/'output/cache/mix.json').read_text())
    report.update(stroke_schedule=check_ledger(EP/'stroke-ledger.json',EP/'stroke-check.json'),
                  alignment=alignment,mix=stats,encoded_mix_evidence=audio_evidence(VIDEO,duration,stats),
                  chapters=marks,automated_media_checks='pass',normal_speed_audiovisual_review='pending')
    silence = subprocess.run(FFMPEG+['-i',str(VIDEO),'-vn','-af','silencedetect=n=-60dB:d=3','-f','null','-'],
                             check=True,capture_output=True,text=True)
    assert 'silence_start:' not in silence.stderr
    report['silent_intervals_over_3s_at_minus60db'] = []
    from engine.renderer import frame
    cover = Image.new('RGB',(1280,720),'#FDFDFC')
    cover.paste(frame(board,[],cues[33].end).crop((85,192,300,460)),(78,300))
    cover.paste(frame(board,[],cues[33].end).crop((910,192,1140,460)),(960,300))
    strip=frame(board,[],cues[9].end).crop((198,410,1056,537))
    cover.paste(strip.resize((665,99),Image.Resampling.LANCZOS),(307,345))
    draw=ImageDraw.Draw(cover)
    for x,y,title,size,color in [(90,65,'投机采样',76,'#1C1E21'),
          (94,185,'教授一次能审几个词？',58,'#1C1E21'),
          (307,515,'四词起草，一次并行验证',48,'#2563EB')]:
        draw.text((x,y),title,font=ImageFont.truetype(str(FONT),size),fill=color)
    cover.save(EP/'thumbnail.png')
    chapters='\n'.join(f'- {int(n/FPS)//60:02}:{int(n/FPS)%60:02} {title}' for n,title in marks)
    (EP/'publishing-kit.md').write_text("""# EP08 · 投机采样

## 备选标题

1. 教授一次能审几个词？
2. 小模型先写四个字，大模型怎样接手？
3. 一个字被拒，下一张草稿为什么也要撤？
4. 六成变三成：投机采样的概率账
5. 投机解码何时能缩短等待？

## Bilibili / YouTube 简介

跟着「窗外雨点落下」的一轮草稿，看大模型如何并行打分、逐格验收。第三张卡被拒后，用三个字的概率算清残差重采样，再算这笔加速账。

[Leviathan 等，ICML 2023](https://proceedings.mlr.press/v202/leviathan23a.html) · [Chen 等，2023](https://arxiv.org/abs/2302.01318)

## 章节

"""+chapters+"""

## 置顶评论

假如第一张卡总被拒，草稿写八个词还是两个词更划算？

#投机采样 #投机解码 #大模型推理 #SpeculativeDecoding

"""+(EP/'music-credits.md').read_text())
    write_json(EP/'qa-report.json', report)
    report['perceptual_completeness_gate']=review(EP,VIDEO,'Season 2 EP08',report,board,marks)
    write_json(EP/'qa-report.json', report)
    dest=ROOT/'previews'/EP.name
    dest.mkdir(exist_ok=True,parents=True)
    for name in ('contact-sheet.png','thumbnail.png','preview.gif'):
        shutil.copyfile(EP/name,dest/name)


if __name__=='__main__':
    finish()
