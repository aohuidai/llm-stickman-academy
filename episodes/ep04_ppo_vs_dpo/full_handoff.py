"""Verify the inverse reward expression against encoded blue pixels."""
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
        (1,'试卷接龙'),(7,'人选答案'),(17,'四位搭档'),(20,'更新成本'),
        (24,'成对比较'),(26,'反解奖励'),(31,'偏好损失'),(34,'两种更新')]]
    panels += [(drag.motion-.04,'选中'),((drag.motion+drag.land)/2,'移动'),
               (drag.land+.02,'对齐'),(drag.end+.02,'释放')]
    masks = query_pixels
    report = verify(VIDEO,board,cues,board.edits,duration,EP/'contact-sheet.png',
                    EP/'preview.gif',panels,masks,(drag.select-.5,board.edits[-1].end+.8))
    marks = [(round(t*FPS),title) for (t,_),title in zip(board.cuts,[
        '为什么继续出题','人选答案','四模型排练','采样与更新','把奖励代回来','直接偏好损失','两条训练路径'])]
    stats = json.loads((EP/'output/cache/mix.json').read_text())
    report.update(stroke_schedule=check_ledger(EP/'stroke-ledger.json',EP/'stroke-check.json'),
                  alignment=alignment,mix=stats,encoded_mix_evidence=audio_evidence(VIDEO,duration,stats),
                  chapters=marks,automated_media_checks='pass',normal_speed_audiovisual_review='pending')
    from engine.renderer import frame
    cover = Image.new('RGB',(1280,720),'#FDFDFC')
    cover.paste(frame(board,[],cues[0].end-.1).crop((92,155,400,480)),(75,227))
    draw=ImageDraw.Draw(cover)
    for x,y,title,size,color in [(95,89,'模型怎样学会回答问题？',70,'#1C1E21'),
          (440,246,'PPO   四位搭档一起排练',49,'#2563EB'),
          (440,389,'DPO   两份答案直接比较',49,'#059669')]:
        draw.text((x,y),title,font=ImageFont.truetype(str(FONT),size),fill=color)
    cover.save(EP/'thumbnail.png')
    chapters='\n'.join(f'- {int(n/FPS)//60:02}:{int(n/FPS)%60:02} {title}' for n,title in marks)
    (EP/'publishing-kit.md').write_text("""# EP04 · 从文字接龙到听懂指令

## 备选标题

1. 为什么问模型一道题，它却接着出题？
2. PPO 的四位搭档各管什么？
3. 拖动一条公式，看 DPO 怎样省掉奖励裁判
4. 同一道题的两份答案，怎样变成训练信号？
5. 一张白板比较 PPO 和 DPO

## Bilibili / YouTube 简介

从一道关于浮冰的问题出发，看人类偏好如何指导策略更新。先跟演员、参考、裁判和教练排练一轮，再把奖励反解式拖进成对比较公式，观察同题常数消失。

[InstructGPT](https://arxiv.org/abs/2203.02155) · [DPO](https://arxiv.org/abs/2305.18290)

## 章节

"""+chapters+"""

## 置顶评论

如果两份回答来自不同问题，公式里的常数还能直接相消吗？

#RLHF #PPO #DPO #大语言模型 #偏好学习

"""+(EP/'music-credits.md').read_text())
    write_json(EP/'qa-report.json', report)
    report['perceptual_completeness_gate']=review(EP,VIDEO,'M5 EP04',report,board,marks)
    write_json(EP/'qa-report.json', report)
    dest=ROOT/'previews'/EP.name
    dest.mkdir(exist_ok=True,parents=True)
    for name in ('contact-sheet.png','thumbnail.png','preview.gif'):
        shutil.copyfile(EP/name,dest/name)


if __name__=='__main__':
    finish()
