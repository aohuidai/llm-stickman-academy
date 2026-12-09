"""Create the pilot cover and timestamped publishing copy from the checked encode."""
import subprocess

from PIL import Image, ImageDraw, ImageFont

from engine.media import FFMPEG, FONT, HEIGHT, WIDTH
from engine.strokes import BLUE, INK
from engine.tts_align import timestamp


def handoff(episode, video, cues, edit, duration):
    raw = subprocess.check_output(FFMPEG+["-v","error","-ss",str(duration-.1),"-i",str(video),
                                 "-frames:v","1","-threads","1","-f","rawvideo","-pix_fmt","rgb24","-"])
    final = Image.frombytes("RGB",(WIDTH,HEIGHT),raw)
    cover = Image.new("RGB",(WIDTH,HEIGHT),final.getpixel((0,0)))
    # Keep the final Q/K relationship intact at its original aspect ratio.
    crop = final.crop((577,153,1165,570)).resize((646,458),Image.Resampling.LANCZOS)
    cover.paste(crop,(603,163))
    person = final.crop((270,246,489,552)).resize((180,252),Image.Resampling.LANCZOS)
    cover.paste(person,(355,397))
    draw = ImageDraw.Draw(cover)
    def title(x,y,text,size,color):
        draw.text((x,y),text,font=ImageFont.truetype(str(FONT),size),fill=color,anchor="lt")
    title(82,86,"Transformer   /   自注意力",32,BLUE)
    title(73,194,"“他”在找谁？",85,INK)
    title(83,332,"从一个代词看懂 Q、K、V",32,INK)
    cover.save(episode/"thumbnail.png")
    times = [0,cues[1].start,cues[2].start,edit.select,edit.land,cues[-1].start]
    beats = ["句尾的“他”是谁","名字在传话中淡去","自注意力回头找线索","选中查询卡",
             "查询与键对齐","按权重汇总值"]
    markers = "\n".join(f"- {timestamp(t)[3:12].replace(',', '.')}　{beat}" for t,beat in zip(times,beats))
    (episode/"publishing-kit.md").write_text("""# EP01 · Transformer 自注意力先导片

## 备选标题

1. 读到句尾，“他”还记得小明吗？
2. 自注意力的第一问：“他”在找谁？
3. 20 秒看懂 Q、K、V 怎么配合
4. 从传话到回看：Transformer 怎样找线索
5. 拖一张查询卡，看懂一次注意力匹配

## 哔哩哔哩简介

读长句读到“他”，开头的小明还在吗？一条越来越短的蓝线表示循环状态里逐渐减弱的线索。把“他”的查询卡拖到“小明”的键上，再跟着箭头看对应的值怎样参与加权求和。

## YouTube 简介

20 秒白板动画，用“小明”和“他”解释 Transformer 自注意力中的查询、键和值。图中展示多个候选词中的一组匹配。每个查询会比较所有可见的键，匹配分数经过归一化，得到汇总各个值时使用的权重。

## 画面时间点

""" +markers+"""

## 置顶评论

“小明把书借给小刚，因为他明天要考试。”你会用哪些词来判断“他”指谁？

## 标签

Transformer、自注意力、QKV、大语言模型、机器学习、白板动画

## 发布署名

音乐《Easy Lemon》，Kevin MacLeod（incompetech.com），采用 CC BY 4.0，取前 20 秒，调整增益、淡入淡出、旁白侧链压缩并与动画同步。[原曲](https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1200076) · [许可证](https://creativecommons.org/licenses/by/4.0/)

选中与落位音效来自 Kenney 的 Interface Sounds 和 RPG Audio，采用 CC0 1.0，已调整音量并与动作同步。[完整署名](music-credits.md)
""")
