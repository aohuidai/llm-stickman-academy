"""Encoded audio evidence and B9 delivery records for full episodes."""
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



def audio_evidence(video, duration, mix):
    """Compare the AAC waveform to each contribution in the synchronized stereo master."""
    cache=video.parent/"cache"
    selection=json.loads((video.parent.parent/"audio/audio-selection.json").read_text())
    lengths={item["id"]:round(item["duration"]*48000) for item in selection["assets"]}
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
                z=min(n,start+lengths[cue["id"]]-first)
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
            "method":"Full-duration AAC versus PCM master. Subtracted leveled voice to check the ducked music outside effect windows. Subtracted both voice and bed to check each planned effect in its licensed recording duration."}


def review(episode, video, version, report, board, marks):
    EP = episode
    template=SKILL/"references/b9-live-sketch-review-template.json"
    record=json.loads(template.read_text())
    record.pop("field_guidance",None)
    baseline=SKILL/"assets/b9/approved-landscape-v29.mp4"
    record.update(template_only=False,version=version,scope_seconds=[0,report["duration_seconds"]],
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
    record["format_layout_review"].update(native_composition_method=f"{len(board.cuts)} native 1280×720 stroke boards",
        caption_semantics_timing_and_safe_area=f"{len(report['caption_checks'])} authored cues matched to measured service sentence boundaries; decoded caption masks compared at every frame.",
        evidence=["qa-report.json","contact-sheet.png"])
    record["continuous_review"]["method"]="All frames decoded for geometry and caption masks. Contact sheet sampled from the encoded MP4."
    record["continuous_review"]["encoded_boundary_and_end_checks"]=[f"Final contact-sheet panel samples encoded frame {max(report['sheet_frame_indices'])} of {report['frames_decoded']} (zero-based index)."]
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


