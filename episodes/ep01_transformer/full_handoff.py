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


def audio_evidence(video, duration, mix):
    """Compare the AAC waveform to each contribution in the synchronized stereo master."""
    cache=EP/"output/cache"
    bed_gain=10**((mix["ducked_music_lufs"]-loudness(cache/"ducked.wav")["integrated_lufs"])/20)
    names=["master","music",*(f"sfx_{i+1}" for i in range(len(mix["effects"])))]
    products={name:np.zeros(3) for name in names}
    def measure(name,actual,reference):
        products[name] += [np.sum(actual*reference),np.sum(actual*actual),np.sum(reference*reference)]
    def pcm(raw):
        return np.frombuffer(raw,dtype="<i2").reshape(-1,2).astype(np.float64)/32768
    cmd=FFMPEG+["-v","error","-i",str(video),"-map","0:a","-vn","-ac","2","-ar","48000",
                "-threads","1","-f","s16le","pipe:1"]
    with ExitStack() as stack:
        stems=[stack.enter_context(wave.open(str(cache/name),"rb"))
               for name in ("master.wav","leveled.wav","ducked.wav")]
        dec=stack.enter_context(subprocess.Popen(cmd,stdout=subprocess.PIPE))
        first=0
        while first < round(duration*48000):
            n=min(48000,round(duration*48000)-first)
            master,voice,bed=[pcm(s.readframes(n)) for s in stems]
            encoded=pcm(dec.stdout.read(n*4))
            require(len(encoded)==n and len(master)==n,"Unexpected PCM duration")
            measure("master",encoded,master)
            music=bed*bed_gain
            isolated=np.ones(n,dtype=bool)
            for i,cue in enumerate(mix["effects"]):
                start=round(cue["time"]*48000)
                a=max(0,start-first)
                z=min(n,start+24000-first)
                if a<z:
                    isolated[a:z]=False
                    expected=(master-voice-music)[a:z]
                    measured=(encoded-voice-music)[a:z]
                    measure(f"sfx_{i+1}",measured,expected)
            measure("music",(encoded-voice)[isolated],music[isolated])
            first+=n
        dec.stdout.read()
        require(dec.wait()==0,"AAC decode failed")
    correlations={k:round(float(dot/(xx*yy)**.5),5) for k,(dot,xx,yy) in products.items()}
    for k,corr in correlations.items():
        minimum={"master":.98,"music":.75}.get(k,.60)
        require(corr>minimum,f"Encoded stem correlation for {k}: {corr}")
    return {"sample_rate":48000,"stereo_frames_compared":first,"correlations":correlations,
            "method":"Full-duration AAC versus PCM master. Subtracted leveled voice to check the ducked music outside effect windows. Subtracted both voice and bed to check each planned effect in its 500 ms onset window."}


def review(report,b,marks):
    template=SKILL/"references/b9-live-sketch-review-template.json"
    record=json.loads(template.read_text())
    record.pop("field_guidance",None)
    baseline=SKILL/"assets/b9/approved-landscape-v29.mp4"
    video=EP/"output/ep01-transformer.mp4"
    record.update(template_only=False,version="M2 EP01",scope_seconds=[0,report["duration_seconds"]],
                  baseline_video=str(baseline),output_video=str(video),output_sha256=report["sha256"])
    record["format"].update(aspect_ratio="16:9",output_size_pixels=[1280,720],
                            logical_canvas_size=[1280,720],production_scope="Full Mandarin episode",
                            approved_format_baseline="V29 landscape")
    record["reference_anchors"]=[dict(file=baseline.name,sha256=sha256(baseline),time_seconds=[7,8],
        detail="Serial contour, supported object and a static gray semantic caption.")]
    record["semantic_beats"]=[dict(first_frame=n,time_seconds=n/FPS,goal=name) for n,name in marks]
    record["single_pen_review"].update(schedule_source="stroke-ledger.json",schedule_report="stroke-check.json",
                                     peak_simultaneous_writing=report["stroke_schedule"]["peak_simultaneous_writing"])
    record["editor_drag_review"].update(production_scope="full film",operations=[
        {k:v for k,v in op.items() if k!="encoded_frame_bounds"} for op in report["editor_drag_evidence"]])
    record["declared_semantic_edits"]=record["editor_drag_review"]["operations"]
    record["format_layout_review"].update(native_composition_method="Nine native 1280×720 stroke boards",
        caption_semantics_timing_and_safe_area="38 authored cues matched to measured service sentence boundaries; decoded caption masks compared at every frame.",
        evidence=["qa-report.json","contact-sheet.png"])
    record["continuous_review"]["method"]="All frames decoded for geometry and caption masks. Contact sheet sampled from the encoded MP4."
    record["continuous_review"]["encoded_boundary_and_end_checks"]=["Final contact-sheet panel is the last encoded frame."]
    record["music_rights_review"].update(verdict="pass",music_delivery_mode="project_spec_b_library_CC_BY",
        explicit_user_override="AGENTS.md and SPEC.md specify a ducked CC-BY B-mode library track.",
        music_provenance_path="audio/audio-selection.json",music_credits_path="music-credits.md",
        tracks_actually_used=["Carefree — Kevin MacLeod"],declared_use_and_distribution={
            "platforms":["Bilibili","YouTube","GitHub"],"edits_and_commercial_use":"Permitted with attribution under CC BY 4.0"},
        default_track="",publication_permission_status="CC BY 4.0, attribution required; SFX CC0",
        required_attribution_delivery=["publishing-kit.md","music-credits.md"],
        written_notice_path="music-credits.md")
    for check in record["checks"]:
        check["evidence"]=["qa-report.json","contact-sheet.png"]
    record["unresolved_limitations"]=["Normal-speed whole-film viewing with encoded sound has not been observed in the session."]
    write_json(EP/"b9-review.json",record)

    cli=[str(NODE),str((SKILL/"scripts/b-delivery-completeness.mjs").resolve())]
    temp=EP/"output/cache/full-completeness-initial.json"
    temp.unlink(missing_ok=True)
    subprocess.run(cli+["init","--style","B9","--ratio","16:9","--media",str(video),
                        "--output",str(temp)],check=True)
    gate=json.loads(temp.read_text())
    def bound(path):
        return dict(file=str(path),sha256=sha256(path))
    gate["delivery_classification"]="final_delivery"
    gate["approved_script"]=bound(EP/"script.md")
    gate["reference"]={**bound(baseline),"study_observations":record["reference_anchors"][0]["detail"]}
    gate["reviewer"].update(id="Codex, automated encoded-media QA",inspected_at=datetime.now(timezone.utc).isoformat())
    gate["style_specific_acceptance"].update(style="B9",ratio="16:9",output_sha256=report["sha256"],evidence=bound(EP/"b9-review.json"))
    assets={a["id"]:a for a in json.loads((EP/"audio/audio-selection.json").read_text())["assets"]}
    def used(asset_id):
        a=assets[asset_id]
        license_file="CC-BY-4.0.txt" if a["license"]["id"]=="CC-BY-4.0" else "CC0-1.0-legalcode.html.txt"
        return dict(source=bound(EP/"audio"/a["path"]),license_evidence=bound(EP/"audio/licenses"/license_file),
                    rights_status="cleared_for_declared_use",declared_use="Synchronization, public distribution on Bilibili and YouTube with music attribution.")
    plans={"captions":[dict(id=f"caption-{i}",start=c["start"],end=c["end"],text=c["text"],
                            purpose="Spoken Mandarin semantic line") for i,c in enumerate(report["caption_checks"],1)],
           "sfx":[dict(id=f"effect-{i}",start=c["time"],end=c["time"]+assets[c["id"]]["duration"],
                       purpose=c["reason"],**used(c["id"])) for i,c in enumerate(report["mix"]["effects"],1)],
           "music":[dict(id="bed",start=0,end=report["duration_seconds"],purpose="Light ducked music under narration",
                         **used(report["mix"]["music_id"]))]}
    for name,items in plans.items():
        plan=EP/"audio"/f"full-{name}-plan.json"
        write_json(plan,dict(component=name,style="B9",ratio="16:9",output_sha256=report["sha256"],items=items))
        gate["components"][name].update(plan=bound(plan),rendered_in_candidate=True,
            items=[dict(id=item["id"],verdict="not_checked") for item in items])
    gate["unresolved_issues"]=record["unresolved_limitations"]
    gate_path=EP/"delivery-completeness.json"
    write_json(gate_path,gate)
    result=subprocess.run(cli+["check",str(gate_path)],capture_output=True,text=True)
    return dict(exit_code=result.returncode,detail=result.stderr.strip() or result.stdout.strip())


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
    report["perceptual_completeness_gate"]=review(report,b,marks)
    write_json(EP/"qa-report.json",report)
    preview_dir=ROOT/"previews/ep01_transformer"
    preview_dir.mkdir(parents=True,exist_ok=True)
    for name in ("thumbnail.png","contact-sheet.png","preview.gif"):
        shutil.copyfile(EP/name,preview_dir/name)
    return report
