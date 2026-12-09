"""Build the EP01 pilot using the project venv. Run from any directory."""
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
ROOT = EP.parents[1]
sys.path.insert(0, str(ROOT))

from engine.tts_align import synthesize

LINES = [
    "读到句尾，你还记得小明吗？",
    "循环网络一路传话，开头的名字可能越传越淡。",
    "自注意力让“他”回头找线索。",
    "把“他”的查询和“小明”的键配一配。",
    "匹配得分越高，小明的值在加权求和时就占得越多。",
]

from contextlib import contextmanager
from engine.editor_ops import schedule_drag
from engine.stickman import actor
from engine.strokes import Board, AMBER, BLUE, GREEN, INK, RED, bezier


@contextmanager
def beat(board, start, finish):
    """Fit the relative performance of this beat to measured phrase boundaries."""
    board.hold_until(start)
    first = len(board.strokes)
    yield
    factor = (finish-start)/(board.clock-start)
    for s in board.strokes[first:]:
        s.start = start + (s.start-start)*factor
        s.end = start + (s.end-start)*factor
    board.clock = finish


def storyboard(cues):
    b = Board()
    b.canvas("relay",0)
    with beat(b,0,cues[1].start-.12):
        actor(b,"reader",250,335,2.43,"confused")
        # Open pages meet the upturned right hand.
        b.icon("book","book",329,299,94,width=4)
        b.label("book","小",339,334,23,color=BLUE,width=2.5)
        b.label("book","明",384,327,23,color=BLUE,width=2.5)
        b.label("doubt","?",314,159,49,color=RED,width=4)
    with beat(b,cues[1].start,cues[2].start-.40):
        b.label("model","RNN",506,153,43,width=3.8)
        # Three hidden states pass on progressively less of the name.
        for i,(x,signal) in enumerate([(506,55),(750,31),(995,11)]):
            if i:
                b.arrow("relay", (x-108,330),(x-83,321),(x-45,322),(x-18,330),width=3)
            b.box(f"state-{i}",x,263,124,129,15,width=3.4)
            if i == 0:
                b.label("state-0","小明",x+21,283,35,color=BLUE,width=3)
            elif i == 1:
                b.label("state-1","小",x+46,285,32,color=BLUE,width=3)
            else:
                b.label("state-2","?",x+47,282,35,color=RED,width=3)
            b.path(f"state-{i}",[(x+22,363),(x+22+signal,363)],BLUE,5)
        b.path("underbrace",bezier((512,419),(555,446),(1048,457),(1114,419)),width=2.4)
    cut = cues[2].start
    b.canvas("attention",cut)
    # Q's paper moves in its entirety. Color the target key differently so QA can
    # independently locate the blue owner in decoded frames.
    with beat(b,cut,cues[3].start-.07):
        b.box("query",328,218,153,83,10,color=BLUE,width=4)
        b.label("query","Q",347,234,43,color=BLUE,width=3.8)
        b.label("query","他",414,243,30,width=3)
        b.box("key",642,310,154,87,10,color=AMBER,width=4)
        b.label("key","K",658,333,38,color=AMBER,width=3.8)
        b.label("key","小明",710,337,28,width=2.8)
    qk = cues[3]
    pick = qk.start + .28
    land = qk.end - .55
    edit = schedule_drag(b,"query",(314,2),(pick,pick+.38,land,land+.25,land+.45),
                         "将“他”的查询放到“小明”的键上，表示计算一次匹配分数")
    with beat(b,edit.end,cues[4].start+2.24):
        b.icon("match","spark",802,211,46,color=AMBER,width=3.5)
        b.arrow("weight", (812,307),(859,281),(905,285),(946,304),color=GREEN,width=4)
        b.label("weight","α",858,228,37,color=GREEN,width=3.4)
        b.box("value",966,268,145,89,11,color=GREEN,width=4)
        b.label("value","V",986,290,40,color=GREEN,width=4)
        b.label("value","小明",1034,297,26,width=2.7)
    with beat(b,b.clock,cues[4].end+.30):
        actor(b,"guide",355,378,2.22,"pointing")
        b.arrow("sum", (1042,371),(1051,406),(1024,424),(985,443),color=GREEN,width=3.4)
        b.equation("sum","Σ α V",868,456,39,width=3.7)
        b.path("sum",bezier((858,517),(893,521),(999,520),(1038,509)),color=GREEN,width=2.7)
    return b,edit


def panels(cues, edit, duration):
    from engine.media import FPS
    return [
        (.40,"开场"),(cues[0].end-.25,"读到句尾"),(cues[1].start+1.5,"串行传话"),
        (cues[2].start-.2,"名字淡去"),(cues[2].start+.38,"重新落笔"),
        (edit.select-.14,"查询与键"),(edit.select+.08,"选中"),
        ((edit.motion+edit.land)/2,"拖动"),(edit.land+.06,"对齐"),
        (edit.release+.09,"释放"),(cues[-1].end-2,"取值"),(duration-1/FPS,"加权汇总")]


def query_pixels(rgb):
    red,green,blue = (rgb[:,:,i] for i in range(3))
    return (red<95)&(green>65)&(green<146)&(blue>165)


def build():
    import resource
    import shutil
    from engine.audio_mix import mix
    from engine.media import write_json
    from engine.qa_verify import check_ledger, verify
    from engine.renderer import render

    duration = 20
    out = EP/"output"
    audio,cues,alignment = synthesize(LINES,out/"cache",EP/"pilot.srt")
    if alignment["duration"] > duration:
        raise ValueError("Shorten narration and record again to fit the pilot")
    board,edit = storyboard(cues)
    ledger = EP/"pilot-strokes.json"
    board.export(ledger)
    schedule = check_ledger(ledger,EP/"pilot-stroke-check.json")
    pilot_bundle = EP/"pilot"
    master,mix_info = mix(pilot_bundle,audio,duration,"bgm-easy-lemon",[
        ("kenney-interface-back-001",edit.select,"选中查询卡"),
        ("kenney-rpg-book-place1",edit.land,"查询卡落在键上")],cache=out/"cache/pilot-mix")
    video = out/"ep01-preview-20s.mp4"
    render(board,cues,master,video,duration)
    sheet,gif = EP/"contact-sheet-pilot.png",EP/"preview-pilot.gif"
    report = verify(video,board,cues,edit,duration,sheet,gif,panels(cues,edit,duration),query_pixels)
    report.update(stroke_schedule=schedule,alignment=alignment,mix=mix_info,
                  automated_checks="pass",normal_speed_review="pending",
                  renderer_process_peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  largest_child_peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    write_json(EP/"qa-pilot.json",report)
    from episodes.ep01_transformer.pilot_handoff import handoff
    handoff(pilot_bundle,video,cues,edit,duration)
    (ROOT/"previews").mkdir(exist_ok=True)
    for path in (sheet,gif):
        shutil.copyfile(path,ROOT/"previews"/path.name)
    return report


if __name__ == "__main__":
    build()
