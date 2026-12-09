"""Verify EP02 and derive publication assets from the measured episode."""
import json
import shutil
from PIL import ImageDraw, ImageFont
from full_episode import EP, ROOT, VIDEO, prepare
from engine.delivery import audio_evidence, review
from engine.media import FONT, FPS, write_json
from engine.qa_verify import check_ledger, verify
from engine.renderer import frame
from episodes.ep01_transformer.pilot_20s import query_pixels


def finish():
    _, cues, alignment, duration, board = prepare()
    drag = board.edits[0]
    panels = [(cues[i].end-.1, title) for i, title in [
        (2,'学徒取菜'), (5,'冷库往返'), (8,'平方表'), (13,'反复读写'),
        (22,'暂存两项'), (26,'重新定标'), (28,'归一化'), (35,'工程总结')]]
    panels.extend([(drag.select+.08,'选中'), ((drag.motion+drag.land)/2,'拖动'),
                   (drag.land+.05,'对齐'), (drag.end+.65,'释放')])
    report = verify(VIDEO,board,cues,[drag],duration,EP/'contact-sheet.png',EP/'preview.gif',
                    panels,query_pixels,(drag.select-1,drag.end+1))
    marks = [(round(t*FPS),title) for (t,_),title in zip(board.cuts,[
        '等待冷库的大厨','平方级中间表','拖一块到灶台','在线更新最大值','精确注意力与长上下文'])]
    stats = json.loads((EP/'output/cache/mix.json').read_text())
    report.update(stroke_schedule=check_ledger(EP/'stroke-ledger.json',EP/'stroke-check.json'),
                  alignment=alignment,mix=stats,encoded_mix_evidence=audio_evidence(VIDEO,duration,stats),
                  chapters=marks,automated_checks='pass',normal_speed_audiovisual_review='pending')
    cover = frame(board,[],cues[2].end-.08)
    ImageDraw.Draw(cover).text((640,548),'FlashAttention：大厨为什么在等菜？',anchor='mm',
              font=ImageFont.truetype(str(FONT),50),fill='#1C1E21')
    cover.save(EP/'thumbnail.png')
    chapters = '\n'.join(f'- {int(n/FPS)//60:02}:{int(n/FPS)%60:02} {title}' for n,title in marks)
    (EP/'publishing-kit.md').write_text("""# EP02 · FlashAttention

## 备选标题

1. 大厨为什么在等菜？一块白板看懂 FlashAttention
2. 显存里的百万格表，去哪儿了？
3. 亲手拖一块数据，看懂片上计算
4. 最大值从二变五，Softmax 怎么接着算？
5. 每对词都算，显存怎么省？

## Bilibili / YouTube 简介

跟着厨房学徒，把一盘查询、键和值从冷库搬上灶台。用一个最大值从二变五的例子，看清分子、分母为什么要一起缩放，以及长序列计算怎样从更少的显存读写中获益。

论文：[Dao 等，NeurIPS 2022](https://arxiv.org/abs/2205.14135)

## 章节

"""+chapters+"""

## 置顶评论

如果只把旧分母乘以新比例，却忘了旧分子，最后一行的输出会怎样？

#FlashAttention #大模型 #注意力机制 #GPU #算法可视化

"""+(EP/'music-credits.md').read_text())
    write_json(EP/'qa-report.json',report)
    report['perceptual_completeness_gate']=review(EP,VIDEO,'M3 EP02',report,board,marks)
    write_json(EP/'qa-report.json',report)
    dest=ROOT/'previews'/EP.name
    dest.mkdir(parents=True,exist_ok=True)
    for name in ('thumbnail.png','contact-sheet.png','preview.gif'):
        shutil.copyfile(EP/name,dest/name)


if __name__=='__main__':
    finish()
