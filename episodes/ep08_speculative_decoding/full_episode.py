"""Voice-led boards for the four-token rejection example."""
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
from engine.strokes import BLUE, GREEN, RED, INK, AMBER, Board
from engine.tts_align import synthesize
from episodes.ep01_transformer.pilot_20s import beat

VIDEO = EP/'output/ep08-speculative-decoding.mp4'
CHAPTERS = ['一字一趟','助手起草','并行审稿','拒收后的概率账','到底能快多少']
# Centerline strokes on a 10 by 10 grid. The entire strip shares one editor owner.
HAN = {
    '雨':'00 90/12 19/12 82 89 79/50 59/23 34/26 37/63 74/66 77',
    '点':'40 44/41 81/24 74 77 27 24/18 09/38 49/58 69/78 89',
    '落':'01 91/30 32/60 62/03 14/05 16/17 09/53 35/44 74 66 47 28/44 56 87/47 77 79 49 47',
    '下':'01 91/41 49/43 75',
}

def prepare():
    lines = [s[2:] for s in (EP/'script.md').read_text().splitlines() if s.startswith('> ')]
    voice,cues,alignment = synthesize(lines, EP/'output/cache/voice',EP/(VIDEO.stem+'.srt'))
    duration = math.ceil((alignment['duration']+1)*FPS)/FPS
    assert 150 <= duration <= 210
    b = Board(808)
    def at(i):
        return beat(b, cues[i].start if i else 0, cues[i].end-.24)
    def scene(n,i):
        b.canvas(CHAPTERS[n],cues[i].start if i else 0)
    def label(s,x,y,h=32,c=INK):
        b.label(s,s,x,y,h,color=c,width=max(3,h*.08))
    def token(i,x,y):
        b.box('draft',x,y,112,94,color=BLUE)
        for path in HAN['雨点落下'[i]].split('/'):
            b.path('draft',[(x+32+int(p[0])*5,y+24+int(p[1])*5) for p in path.split()],BLUE,3.5)
    scene(0,0)
    with at(0):
        actor(b,'prof',210,320,1.65,'thinking')
        b.icon('weights','book',420,240,110)
    with at(1): label('ONE TOKEN',650,220,41)
    with at(2): label('1   2   3   4',640,340,36,BLUE)
    with at(3): label('MEMORY BANDWIDTH',400,500,36,RED)
    scene(1,4)
    with at(4):
        actor(b,'assistant',170,300,1.25,'pointing')
        label('DRAFT',105,120,30,BLUE)
    with at(5): label('PREFIX',405,120,28)
    with at(6):
        for i in range(4): token(i,360+195*i,225)
    with at(7): label('Q1     Q2     Q3     Q4',370,380,29,BLUE)
    with at(8): label('ONE TARGET PASS',370,480,36,GREEN)
    scene(2,9)
    xs=[210,450,690,930]
    with at(9):
        label('PARALLEL VERIFY',150,78,32)
        b.path('ruler',[(160,190),(1110,190)])
        for i,x in enumerate(xs):
            b.path('tick',[(x+56,190),(x+56,204)])
            token(i,x,423)
    c=cues[10]
    schedule_drag(b,'draft',(0,-175),tuple(c.start+(c.end-c.start)*u for u in (.03,.15,.77,.88,.97)),'四词卡对齐因果验证尺')
    with at(11): label('ACCEPT = MIN(1  P/Q)',145,508,28)
    with at(12): label('OK',230,387,30,GREEN)
    with at(13): label('OK',470,387,30,GREEN)
    with at(14): label('0.5',693,387,30,AMBER)
    with at(15): label('U = 0.7',670,457,24,RED)
    with at(16): label('DROP',934,387,26,RED)
    with at(17): label('4 OK + BONUS',690,514,25,GREEN)
    scene(3,18)
    with at(18): label('AFTER REJECTION',110,78,36)
    with at(19):
        for i,s in enumerate(['LUO','QIAO','TING']): label(s,508+i*220,160,29)
    for idx,name,vals,y,color in [
        (20,'Q / P',['.6 / .3','.3 / .4','.1 / .3'],234,BLUE),
        (23,'ACCEPTED',['.3','.3','.1'],355,GREEN),
        (25,'GAP',['0','.1','.2'],412,AMBER),
        (26,'REDRAW',['0','1/3','2/3'],471,RED)]:
        with at(idx):
            label(name,115,y,28,color)
            for j,val in enumerate(vals): label(val,508+j*220,y,25,color)
        if idx==20:
            with at(21): label('MIN(1  P/Q)',110,295,24)
            with at(22): label('Q × ACCEPT = MIN(P  Q)',500,295,23)
        if idx==23:
            with at(24): label('MAX(0  P-Q)',836,78,24,AMBER)
    with at(27): label('.3 + .1 = .4',540,545,26,GREEN)
    with at(28): label('EXACT',120,545,26,GREEN)
    scene(4,29)
    with at(29):
        actor(b,'assistant',190,312,1.35,'pointing')
        actor(b,'prof',1025,312,1.55,'aha')
        label('DRAFT',110,125,32,BLUE)
        label('VERIFY',934,125,32,GREEN)
    with at(30): label('SAME DISTRIBUTION',375,245,30)
    with at(31): label('ACCEPTED PREFIX',386,342,31,GREEN)
    with at(32): label('DRAFT COST',386,430,31,RED)
    with at(33): label('OUTPUT TOKENS / SECOND',260,535,34)
    return voice,cues,alignment,duration,b

if __name__ == '__main__':
    voice,cues,alignment,duration,board=prepare()
    board.export(EP/'stroke-ledger.json')
    check_ledger(EP/'stroke-ledger.json',EP/'stroke-check.json')
    drag=board.edits[0]
    master,stats=mix(EP,voice,duration,'bgm-carefree',[
        ('kenney-interface-back-001',drag.select,'选中草稿'),
        ('kenney-rpg-book-place1',drag.land,'对齐验证尺')])
    write_json(EP/'output/cache/mix.json',stats)
    render(board,cues,master,VIDEO,duration)
