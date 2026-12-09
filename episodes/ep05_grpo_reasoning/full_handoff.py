"""Audit the blue score cards against the encoded frames."""
import json
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from full_episode import EP, ROOT, VIDEO, prepare
from engine.delivery import audio_evidence, review
from engine.media import FONT, FPS, write_json
from engine.qa_verify import check_ledger, verify
from episodes.ep01_transformer.pilot_20s import query_pixels


def finish():
    _, cues, alignment, duration, board = prepare()
    drag = board.edits[0]
    panels = [(cues[i].end-.08,title) for i,title in [
        (3,'两套训练状态'),(8,'同题四解'),(13,'规则评分'),(15,'组内标尺'),
        (19,'相对优势'),(25,'裁剪与参照'),(30,'回头验算'),(34,'第一季全图')]]
    panels += [(drag.motion-.04,'选中'),((drag.motion+drag.land)/2,'移动'),
               (drag.land+.02,'对齐'),(drag.end+.02,'释放')]
    masks = query_pixels
    report = verify(VIDEO,board,cues,board.edits,duration,EP/'contact-sheet.png',
                    EP/'preview.gif',panels,masks,(drag.select-.5,board.edits[-1].end+.8))
    marks = [(round(t*FPS),title) for (t,_),title in zip(board.cuts,[
        '长推理的账单','同题多解','规则评分','组内标尺','裁剪与参照','等等，再验一次','第一季回顾'])]
    stats = json.loads((EP/'output/cache/mix.json').read_text())
    report.update(stroke_schedule=check_ledger(EP/'stroke-ledger.json',EP/'stroke-check.json'),
                  alignment=alignment,mix=stats,encoded_mix_evidence=audio_evidence(VIDEO,duration,stats),
                  chapters=marks,automated_media_checks='pass',normal_speed_audiovisual_review='pending')
    from engine.renderer import frame
    cover = Image.new('RGB',(1280,720),'#FDFDFC')
    cover.paste(frame(board,[],cues[26].end-.1).crop((110,213,425,580)),(110,246))
    draw=ImageDraw.Draw(cover)
    for x,y,title,size,color in [(100,85,'四份答案，一把尺子',78,'#1C1E21'),
          (478,257,'GRPO 怎样省下价值网络？',51,'#2563EB'),
          (480,390,'0，0，2，2',53,'#1C1E21'),
          (480,505,'−1，−1，+1，+1',51,'#059669')]:
        draw.text((x,y),title,font=ImageFont.truetype(str(FONT),size),fill=color)
    cover.save(EP/'thumbnail.png')
    chapters='\n'.join(f'- {int(n/FPS)//60:02}:{int(n/FPS)%60:02} {title}' for n,title in marks)
    (EP/'publishing-kit.md').write_text("""# EP05 · 四份答案，一把尺子

## 备选标题

1. 同一道题做四遍，为什么能省下一套价值网络？
2. GRPO 的优势，拿四张分数卡就能算
3. 从零分到负一：跟着白板推一遍组内标准化
4. 模型为什么会说“等等，我再检查一下”？
5. 第一季收官：从注意力到推理训练

## Bilibili / YouTube 简介

从一加到十，看四份回答怎样按正确性与格式得分。把分数拖到同一把标尺上，再看裁剪与 KL 如何约束策略更新。最后回到 DeepSeek-R1-Zero 的自我检查现象，以及第一季的五站路线。

[DeepSeekMath](https://arxiv.org/abs/2402.03300) · [DeepSeek-R1](https://arxiv.org/abs/2501.12948)

## 章节

"""+chapters+"""

## 置顶评论

如果四份回答都得两分，这把尺子还能告诉模型该偏向哪一份吗？

#GRPO #DeepSeekMath #DeepSeekR1 #推理模型 #强化学习

"""+(EP/'music-credits.md').read_text())
    write_json(EP/'qa-report.json', report)
    report['perceptual_completeness_gate']=review(EP,VIDEO,'M6 EP05',report,board,marks)
    write_json(EP/'qa-report.json', report)
    dest=ROOT/'previews'/EP.name
    dest.mkdir(exist_ok=True,parents=True)
    for name in ('contact-sheet.png','thumbnail.png','preview.gif'):
        shutil.copyfile(EP/name,dest/name)


if __name__=='__main__':
    finish()
