"""Verify the encoded EP01 and derive its contact sheet, excerpt, cover and chapters."""
import json
import math
import resource
import shutil
import subprocess
import wave
from contextlib import ExitStack
from datetime import datetime, timezone

import numpy as np
from PIL import ImageDraw, ImageFont

from engine.audio_mix import loudness
from engine.media import FFMPEG, FONT, FPS, NODE, SKILL, sha256, write_json
from engine.qa_verify import check_ledger, require, verify
from engine.renderer import frame
from engine.stickman import actor
from engine.strokes import AMBER, BLUE, GREEN, INK, RED, Board, bezier
from episodes.ep01_transformer.full_episode import EP, ROOT, apple, prepare
from episodes.ep01_transformer.pilot_20s import query_pixels


def thumbnail():
    b=Board(812)
    b.canvas("cover",0)
    actor(b,"questioner",926,415,3.15,"confused")
    apple(b,"fruit",1075,287,1.45)
    b.path("question",bezier((845,215),(808,192),(798,176),(805,149)),AMBER,5)
    b.icon("insight","spark",1070,158,68,color=AMBER,width=5)
    b.path("underline",bezier((85,464),(236,480),(560,477),(723,459)),BLUE,7)
    im=frame(b,[],b.clock)
    d=ImageDraw.Draw(im)
    def text(x,y,line,size,fill,thickness=0):
        d.text((x,y),line,font=ImageFont.truetype(str(FONT),size),anchor="lt",
               fill=fill,stroke_width=thickness,stroke_fill=fill)
    text(86,92,"Transformer  /  自注意力",43,BLUE)
    text(80,211,"同一个苹果",105,INK,2)
    text(76,340,"怎么变了意思？",91,INK,2)
    text(86,546,"跟着一张 Q 卡，看懂注意力",44,GREEN)
    text(837,123,"?",78,RED)
    im.save(EP/"thumbnail.png")


def chapters(board,cues):
    cuts={name:start for start,name in board.cuts}
    marks=[(0,"排队传话，小明的名字去哪了"),(cuts["library"],"图书馆里的 Q、K、V"),
           (cuts["two-apples"],"吃苹果，还是苹果发布会"),(cuts["lookup"],"同一张 Q 卡走过三个键"),
           (cues[16].start,"为什么点积要除以根号维度"),(cuts["readout"],"Softmax 权重与值的加权和"),
           (cuts["heads"],"八个头如何拼成一个结果"),(cuts["positions"],"用座位号记住词序"),
           (cuts["highway"],"残差近路与层归一化"),(cuts["transformer"],"拼回编码器和解码器")]
    return [(math.ceil(t*FPS),name) for t,name in marks]


def publishing(marks):
    rows=[]
    for no,name in marks:
        sec=no//FPS
        rows.append(f"{sec//60:02d}:{sec%60:02d} {name}")
    (EP/"publishing-kit.md").write_text("""# EP01 · Transformer 与自注意力

## 五个备选标题

1. 同一个“苹果”，怎么就从水果变成了公司？
2. 把 Q 卡拖过三个键，算出你的第一行自注意力
3. Transformer 为什么要除以根号？从 0、2、4 三个分数讲起
4. 火柴人戴上八副眼镜之后，终于读懂了这句话
5. 三分钟拼回 2017 年的 Transformer，从小明到下一个词

## B 站 / YouTube 简介

“我吃苹果”和“我去苹果发布会”里的苹果，怎样得到不同的向量？把句子搬进图书馆，看每个词如何用 Query 找 Key，再带回 Value。跟着同一张查询卡算一遍点积、缩放和 Softmax，最后从八头注意力、位置编码、残差连接和 LayerNorm，拼回原论文的编码器与解码器。

片里的 0、2、4 是为了让你能手算的示例分数。权重是四舍五入后的近似值。[原论文 · Vaswani 等，2017](https://arxiv.org/abs/1706.03762)

## 视频章节

"""+'\n'.join(rows)+"""

## 置顶评论

“苹果开花了”和“苹果开店了”，只换一个字。假如你拿着“苹果”的 Q 卡，两个句子里你分别会给哪个词更高的权重？说说理由。

## 标签

Transformer, 自注意力, Self-Attention, QKV, Softmax, Multi-Head Attention, 位置编码, LayerNorm, 深度学习, 大语言模型, Attention Is All You Need

## 发布时随附的署名

“Carefree” Kevin MacLeod (incompetech.com). Licensed under Creative Commons Attribution 4.0. 本片截取音乐开头，与动画同步，调整增益，添加淡入淡出和旁白侧链压缩。[原曲](https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1400037) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

选中与落位音效取自 Kenney 的 Interface Sounds 和 RPG Audio，按动作调整音量、对齐画面，授权为 CC0 1.0。白板汉字笔画使用 Make Me a Hanzi 的 Arphic 字形中线。[音频完整署名](music-credits.md) · [汉字笔画授权](ARPHICPL.TXT)
""")


from engine.delivery import audio_evidence, review


def finish():
    _,cues,alignment,duration,b=prepare()
    video=EP/"output/ep01-transformer.mp4"
    edits=b.edits
    panels=[(cues[3].end-.20,"传话队尾"),(cues[8].end-.15,"三张名牌"),
            (cues[12].end-.15,"两种苹果"),(edits[0].select+.12,"选中查询卡"),
            ((edits[0].motion+edits[0].land)/2,"连续拖动"),(edits[1].land+.04,"第二次对齐"),
            (edits[2].end+.70,"释放并记分"),(cues[23].end-.10,"按权重取值"),
            (cues[27].end-.15,"八个视角"),(cues[29].end-.12,"座位编号"),
            (cues[31].end-.12,"残差近路"),(duration-1/FPS,"架构全图")]
    interval=(edits[0].select-1.0,edits[-1].end+1.0)
    report=verify(video,b,cues,edits,duration,EP/"contact-sheet.png",EP/"preview.gif",
                  panels,query_pixels,preview_interval=interval)
    marks=chapters(b,cues)
    require(all(0<=n<report["frames_decoded"] for n,_ in marks),"Chapter outside encode")
    report.update(stroke_schedule=check_ledger(EP/"stroke-ledger.json",EP/"stroke-check.json"),
                  alignment=alignment,mix=json.loads((EP/"output/cache/full-mix.json").read_text()),
                  chapters=[dict(frame=n,time_seconds=n/FPS,title=s) for n,s in marks],
                  preview_interval=interval,automated_checks="pass",automated_blocking_failures=[],
                  normal_speed_audiovisual_review="pending",
                  process_peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  largest_child_peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    report["encoded_mix_evidence"]=audio_evidence(video,duration,report["mix"])
    thumbnail()
    publishing(marks)
    write_json(EP/"qa-report.json",report)
    report["perceptual_completeness_gate"]=review(EP,video,"M2 EP01",report,b,marks)
    write_json(EP/"qa-report.json",report)
    preview_dir=ROOT/"previews/ep01_transformer"
    preview_dir.mkdir(parents=True,exist_ok=True)
    for name in ("thumbnail.png","contact-sheet.png","preview.gif"):
        shutil.copyfile(EP/name,preview_dir/name)
    return report
