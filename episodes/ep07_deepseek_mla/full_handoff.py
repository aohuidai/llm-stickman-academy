"""Audit the absorbed key projection against the encoded frames."""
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
        (4,'整柜键值'),(10,'共用底稿'),(15,'拖动前'),(19,'吸收后'),
        (25,'独立位置键'),(30,'缓存账单'),(32,'旅客出发'),(35,'最后核对')]]
    panels += [(drag.motion-.04,'选中'),((drag.motion+drag.land)/2,'移动'),
               (drag.land+.02,'对齐'),(drag.end+.02,'释放')]
    masks = query_pixels
    report = verify(VIDEO,board,cues,board.edits,duration,EP/'contact-sheet.png',
                    EP/'preview.gif',panels,masks,(drag.select-.5,board.edits[-1].end+.8))
    marks = [(round(t*FPS),title) for (t,_),title in zip(board.cuts,[
        '整柜出差','真空袋与低秩压缩','矩阵吸收','解耦旋转位置编码','每词缓存账单','出发前核对'])]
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
    cover.paste(frame(board,[],cues[35].end-.1).crop((95,205,335,500)),(110,246))
    draw=ImageDraw.Draw(cover)
    for x,y,title,size,color in [(100,85,'出差要带一整柜衣服吗？',78,'#1C1E21'),
          (478,257,'DeepSeek MLA',51,'#2563EB'),
          (480,390,'内容底稿　512 维',53,'#1C1E21'),
          (480,505,'位置行李签　64 维',51,'#059669')]:
        draw.text((x,y),title,font=ImageFont.truetype(str(FONT),size),fill=color)
    cover.save(EP/'thumbnail.png')
    chapters='\n'.join(f'- {int(n/FPS)//60:02}:{int(n/FPS)%60:02} {title}' for n,title in marks)
    (EP/'publishing-kit.md').write_text("""# EP07 · DeepSeek MLA

## 备选标题

1. 出差要带一整柜衣服吗？用真空袋看懂 MLA
2. 为什么只带 576 个数就能回看一个词？
3. 把键上投影拖到查询旁边，注意力怎么算？
4. 压缩袋之外，为什么还需要位置行李签？
5. 读 DeepSeek-V2，算一笔每层每词的缓存账

## Bilibili / YouTube 简介

跟着旅客把满柜键值收进真空袋。在白板上把键上投影转置并拖进查询矩阵，看它如何直接读取历史底稿。最后拆开内容与位置两路，算出每层每词 1152 字节的来历。

[DeepSeek-AI，DeepSeek-V2，2024](https://arxiv.org/abs/2405.04434)

## 章节

"""+chapters+"""

## 置顶评论

如果底稿维度减半，位置键维度不变，每层每词还能省多少字节？

#DeepSeekV2 #MLA #KVCache #低秩压缩 #RoPE

"""+(EP/'music-credits.md').read_text())
    write_json(EP/'qa-report.json', report)
    report['perceptual_completeness_gate']=review(EP,VIDEO,'S2 EP07',report,board,marks)
    write_json(EP/'qa-report.json', report)
    dest=ROOT/'previews'/EP.name
    dest.mkdir(exist_ok=True,parents=True)
    for name in ('contact-sheet.png','thumbnail.png','preview.gif'):
        shutil.copyfile(EP/name,dest/name)


if __name__=='__main__':
    finish()
