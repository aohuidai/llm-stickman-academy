"""EP07. Each board beat uses the measured boundary of its Mandarin sentence."""
import math
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
ROOT = EP.parents[1]
sys.path.insert(0, str(ROOT))

from engine.audio_mix import mix
from engine.editor_ops import schedule_drag
from engine.media import FPS, write_json
from engine.qa_verify import check_ledger
from engine.renderer import render
from engine.stickman import actor
from engine.strokes import AMBER, BLUE, GREEN, INK, RED, Board, arc
from engine.tts_align import synthesize
from episodes.ep01_transformer.pilot_20s import beat

VIDEO = EP / 'output/ep07-deepseek-mla.mp4'


def prepare():
    lines = [s[2:] for s in (EP/'script.md').read_text().splitlines() if s.startswith('> ')]
    voice, cues, alignment = synthesize(lines, EP/'output/cache/voice', EP/'ep07-deepseek-mla.srt')
    duration = math.ceil((alignment['duration']+1)*FPS)/FPS
    assert 150 <= duration <= 210
    b = Board(2024)

    def scene(name, i):
        b.canvas(name, cues[i].start if i else 0)

    def at(i):
        return beat(b, cues[i].start if i else 0, cues[i].end-.24)

    def label(s,x,y,h=32,color=INK,owner=None):
        b.label(owner or s,s,x,y,h,color=color,width=max(2.8,h*.085))

    def bag(x,y):
        b.path('bag',[(x,y),(x+122,y),(x+137,y+58),(x+125,y+72),
                      (x+4,y+72),(x-8,y+57),(x,y)],GREEN)
        b.path('zip',[(x+6,y+12),(x+116,y+12)],GREEN)

    scene('wardrobe',0)
    with at(0):
        actor(b,'traveller',211,336,1.65,'panicked')
        b.box('wardrobe',420,154,315,312)
        b.path('rail',[(446,188),(709,188)])
        for x in (492,580,668):
            b.path('hanger',[(x,188),(x,208),(x-27,226),(x+27,226),(x,208)])
            b.path('coat',[(x-27,232),(x-33,270),(x-18,274),(x-17,348),
                           (x+17,348),(x+18,274),(x+33,270),(x+27,232)])
    with at(1): label('MHA',820,150,48)
    with at(2): label('K + V',820,252,37,BLUE)
    with at(3): label('PER HEAD',820,342,29)
    with at(4): label('TOKEN 1 ... N',422,526,32,AMBER)
    scene('bag',5)
    with at(5):
        actor(b,'packer',214,328,1.55,'pointing')
        bag(512,274)
    with at(6): label('MULTI-HEAD LATENT ATTENTION',110,80,31)
    with at(7): label('H',396,292,36)
    with at(8): label('C',559,305,24,GREEN); label('KV',585,325,14,GREEN)
    with at(9): label('ONE LATENT PER TOKEN',395,488,31,GREEN)
    with at(10):
        for y,k in ((226,'K'),(394,'V')):
            b.arrow(k,(695,310),(750,310),(795,y),(850,y))
            label(k,894,y-18,38)
    with at(11): label('LOW RANK',825,510,24,AMBER)
    scene('absorption',12)
    with at(12): label('CONTENT SCORE',116,80,41)
    with at(13): label('Q = WQ X',118,182,31)
    with at(14): label('K = WUK C',704,180,31)
    with at(15):
        b.box('query projection',566,281,487,122,color=GREEN)
        label('WQ',875,323,35,GREEN)
        b.box('W_UK',120,305,176,74,color=BLUE)
        label('W',147,326,31,BLUE,'W_UK')
        label('UK',185,344,18,BLUE,'W_UK')
        label('T',230,318,17,BLUE,'W_UK')
    c=cues[16]
    schedule_drag(b,'W_UK',(494,0),tuple(c.start+(c.end-c.start)*u
                  for u in (.02,.15,.8,.92,.98)), '转置的键上投影吸收进查询投影')
    with at(17): label('×',819,328,26)
    with at(18): label('SCORE =',118,490,28)
    with at(19): label('(WUK',392,487,30); label('T',517,477,16); label('Q)',553,487,30); label('T',625,477,16); label('C',675,487,30)
    with at(20): label('V',933,486,31,AMBER)
    scene('position',21)
    with at(21): label('DECOUPLED ROPE',114,79,41)
    with at(22):
        for x,dx,dy in ((252,36,-36),(490,-15,-47)):
            b.path('clock',arc(x,274,65,65,0,360))
            b.path('hand',[(x,274),(x+dx,274+dy)],AMBER)
    with at(23): label('M - N',295,424,31)
    with at(24): bag(728,220); b.path('ticket',[(947,208),(1080,208),(1080,279),(947,279),(927,245),(947,208)],AMBER)
    with at(25): label('C',778,252,24,GREEN); label('KR',966,230,26,AMBER)
    with at(26): label('CONTENT + POSITION',660,400,28)
    with at(27): label('SOFTMAX',795,500,29,BLUE)
    scene('bill',28)
    with at(28): label('CACHE / TOKEN / LAYER',112,77,36); label('MHA',119,215,36); label('HEADS × (DK + DV)',405,218,32)
    with at(29): label('MLA',119,337,36,GREEN); label('512 + 64 = 576',405,338,36,GREEN)
    with at(30): label('FP16',119,470,32); label('1152 BYTES',405,466,37,BLUE)
    with at(31): label('× N',910,465,35,AMBER)
    scene('departure',32)
    with at(32):
        actor(b,'ready',214,330,1.6,'aha')
        label('DEEPSEEK MLA',115,79,43)
        bag(444,256); label('C',490,287,23,GREEN)
        label('+',630,274,32); label('ROPE KEY',722,272,34,AMBER)
    with at(33): label('QUERY',430,390,32,BLUE); b.arrow('to',(615,411),(655,411),(692,411),(726,411)); label('SCORE',778,390,32)
    with at(34): label('BATCH / GPU / KERNEL',432,492,27)
    with at(35): b.path('underline',[(434,558),(1000,558)],GREEN)
    return voice,cues,alignment,duration,b

if __name__ == '__main__':
    voice,cues,alignment,duration,board=prepare()
    board.export(EP/'stroke-ledger.json')
    check_ledger(EP/'stroke-ledger.json',EP/'stroke-check.json')
    master,stats=mix(EP,voice,duration,'bgm-carefree',[
        ('kenney-interface-back-001',board.edits[0].select,'选中键上投影'),
        ('kenney-rpg-book-place1',board.edits[0].land,'查询矩阵吸收落位')])
    write_json(EP/'output/cache/mix.json',stats)
    render(board,cues,master,VIDEO,duration)
