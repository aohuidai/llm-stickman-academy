"""Verify every landed query against its blue ink in its own column."""
import json
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from full_episode import EP, LANES, ROOT, VIDEO, prepare
from engine.delivery import audio_evidence, review
from engine.media import FONT, FPS, write_json
from engine.qa_verify import check_ledger, verify
from episodes.ep01_transformer.pilot_20s import query_pixels


def lane_mask(left):
    def mask(rgb):
        result = np.zeros(rgb.shape[:2], dtype=bool)
        result[250:450,left-5:left+74] = query_pixels(rgb[250:450,left-5:left+74])
        return result
    return mask


def finish():
    _, cues, alignment, duration, board = prepare()
    drag = board.edits[0]
    panels = [(cues[i].end-.08,title) for i,title in [
        (2,'谁在提问'),(9,'相差两格'),(12,'同移两格'),(16,'八位同学'),
        (18,'两组就位'),(22,'缓存比较'),(28,'专家加权'),(35,'架构对照')]]
    panels += [(drag.motion-.04,'选中'),((drag.motion+drag.land)/2,'移动'),
               (drag.land+.02,'对齐'),(drag.end+.02,'释放')]
    masks = {op.gid:lane_mask(x) for op,x in zip(board.edits,LANES)}
    report = verify(VIDEO,board,cues,board.edits,duration,EP/'contact-sheet.png',
                    EP/'preview.gif',panels,masks,(drag.select-.5,board.edits[-1].end+.8))
    marks = [(round(t*FPS),title) for (t,_),title in zip(board.cuts,[
        '一个词进教室','钟面上的相对位置','把查询头拖到小组','三种缓存配置','八位专家选两位','整层架构对照'])]
    stats = json.loads((EP/'output/cache/mix.json').read_text())
    report.update(stroke_schedule=check_ledger(EP/'stroke-ledger.json',EP/'stroke-check.json'),
                  alignment=alignment,mix=stats,encoded_mix_evidence=audio_evidence(VIDEO,duration,stats),
                  chapters=marks,automated_media_checks='pass',normal_speed_audiovisual_review='pending')
    from engine.renderer import frame
    cover = Image.new('RGB',(1280,720),'#FDFDFC')
    cover.paste(frame(board,[],cues[0].end-.1).crop((92,155,400,480)),(75,227))
    draw=ImageDraw.Draw(cover)
    for x,y,title,size,color in [(95,89,'一个词经过大模型，会遇到谁？',70,'#1C1E21'),
          (440,246,'RoPE     认座位',55,'#2563EB'),(440,361,'GQA      借笔记',55,'#059669'),
          (440,476,'MoE      找老师',55,'#AD6105')]:
        draw.text((x,y),title,font=ImageFont.truetype(str(FONT),size),fill=color)
    cover.save(EP/'thumbnail.png')
    chapters='\n'.join(f'- {int(n/FPS)//60:02}:{int(n/FPS)%60:02} {title}' for n,title in marks)
    (EP/'publishing-kit.md').write_text("""# EP03 · 认座位、借笔记、找老师

## 备选标题

1. 一个词经过大模型，会遇到谁？
2. 同桌一起换座，注意力分数会变吗？
3. 八个查询头，两本笔记，缓存省多少？
4. 八位老师为什么只叫醒两位？
5. 一张白板读懂 RoPE、GQA 和稀疏 MoE

## Bilibili / YouTube 简介

跟着一个词进教室。在钟面上验证两个词一起平移时夹角如何保持，再把八位同学拖到两组，数一数少存了几份键和值。最后跟着路由器，看同一个输入怎样由两位专家分别加工、加权汇合。

论文：[RoFormer](https://arxiv.org/abs/2104.09864) · [GQA](https://arxiv.org/abs/2305.13245) · [Mixtral of Experts](https://arxiv.org/abs/2401.04088)

## 章节

"""+chapters+"""

## 置顶评论

假如八个查询头改成四组，每组有几个人？在相同头宽和序列长度下，缓存是原来多大？

#RoPE #GQA #MoE #大语言模型 #注意力机制

"""+(EP/'music-credits.md').read_text())
    write_json(EP/'qa-report.json', report)
    report['perceptual_completeness_gate']=review(EP,VIDEO,'M4 EP03',report,board,marks)
    write_json(EP/'qa-report.json', report)
    dest=ROOT/'previews'/EP.name
    dest.mkdir(exist_ok=True,parents=True)
    for name in ('contact-sheet.png','thumbnail.png','preview.gif'):
        shutil.copyfile(EP/name,dest/name)


if __name__=='__main__':
    finish()
