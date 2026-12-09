"""Produce the 2022 FlashAttention episode from measured Mandarin speech."""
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

VIDEO = EP / 'output/ep02-flash-attention.mp4'


def prepare():
    lines = [s[2:] for s in (EP/'script.md').read_text().splitlines() if s.startswith('> ')]
    voice,c,a = synthesize(lines, EP/'output/cache/voice', EP/'ep02-flash-attention.srt')
    duration = math.ceil((a['duration']+1)*FPS)/FPS
    assert 150 <= duration <= 210
    b = Board(2022)
    def scene(name,i):
        b.canvas(name,c[i].start if i else 0)
    def at(i):
        return beat(b,c[i].start if i else 0,c[i].end-.20)
    def label(s,x,y,h=32,color=INK,gid=None):
        b.label(gid or s,s,x,y,h,color=color,width=max(2.5,h*.09))
    def arrow(g,x,y,u,v,color=INK):
        b.arrow(g,(x,y),((2*x+u)/3,(2*y+v)/3),((x+2*u)/3,(y+2*v)/3),(u,v),color=color,width=3)
    def matrix(g,x,y,n,w,color):
        b.box(g,x,y,w,w,3,color=color)
        for j in range(1,n):
            q=w*j/n
            b.path(g,[(x+q,y),(x+q,y+w)],color,2)
            b.path(g,[(x,y+q),(x+w,y+q)],color,2)
    def chef(x,y,k,pose):
        actor(b,'chef',x,y,k,pose)
        b.path('toque',[(x-23*k,y-50*k),(x-27*k,y-59*k),(x-19*k,y-64*k),
            (x-12*k,y-60*k),(x-4*k,y-70*k),(x+6*k,y-65*k),(x+14*k,y-67*k),
            (x+24*k,y-60*k),(x+19*k,y-48*k),(x-23*k,y-50*k)],INK,3)
    scene('kitchen',0)
    with at(0):
        chef(240,335,2,'confused')
        label('1 / 10 S',100,94,40)
    with at(1):
        label('90%',550,105,60,RED)
        for j in range(10):
            b.path('clock',[(545+j*45,207),(572+j*45,207)],RED if j<9 else GREEN,10)
    with at(2):
        actor(b,'runner',555,352,1.3,'pointing')
        b.box('crate',633,335,58,46,4,color=AMBER)
        b.box('store',955,285,188,164,7)
        label('HBM',989,343,38)
        arrow('out',725,245,915,245,AMBER)
        arrow('back',915,485,725,485,AMBER)
    with at(3): label('TENSOR CORE',90,530,28)
    with at(4): label('100 M',785,530,32,AMBER)
    with at(5): label('?',430,337,48,RED)
    scene('scores',6)
    with at(6): label('STANDARD ATTENTION',95,91,44)
    with at(7): label('S = Q K',115,231,38); label('T',390,209,19); label('/ √D',449,231,37)
    with at(8): matrix('scores',806,205,4,200,RED); label('4 × 4',827,452)
    with at(9): label('SRAM',126,365); arrow('write',325,383,668,383,RED)
    with at(10): arrow('read',668,448,325,448,AMBER); label('HBM',695,376,24)
    with at(11): label('P V = O',112,482,32,GREEN)
    with at(12): label('10N',354,548,29); arrow('scale',474,563,548,563); label('100 ×',584,548,29,RED)
    with at(13): b.path('line',[(802,512),(1004,512)],RED,4)
    scene('tiles',14)
    with at(14): label('FLASHATTENTION',96,88,48); label('DAO ET AL. 2022',805,115,24)
    with at(15):
        b.box('warehouse',110,224,355,230,12)
        label('HBM',146,250,32)
        b.path('counter',[(745,427),(1145,427),(1145,460),(745,460),(745,427)],GREEN,4)
        label('SRAM',837,505,40,GREEN)
    with at(16):
        b.box('tile',150,318,265,79,8,color=BLUE)
        for dx,ch,sub in [(25,'Q','I'),(108,'K','J'),(190,'V','J')]:
            label(ch,150+dx,338,30,BLUE,'tile')
            label(sub,183+dx,365,15,BLUE,'tile')
    start=c[17].start
    length=c[17].end-start
    edit=schedule_drag(b,'tile',(658,0),tuple(start+length*u for u in (.03,.18,.78,.88,.98)),
                       '搬入 SRAM 后直接计算分块注意力')
    with at(18): label('Q K',499,472,31); label('T',597,452,18); label('× V',523,539,28,GREEN)
    with at(19): label('?',592,270,49,RED)
    scene('online',20)
    with at(20): label('ONLINE SOFTMAX',102,86,47); label('M = 2',108,209,39,BLUE)
    with at(21): label('L = Σ EXP(S - M)',110,317,30)
    with at(22): label('U = Σ EXP(S - M) V',110,411,30)
    with at(23): arrow('max',367,234,498,234); label('M = 5',542,209,39,RED)
    with at(24): label('α = EXP(2 - 5)',678,317,29,AMBER)
    with at(25): label('= EXP(-3)',745,386,30,AMBER)
    with at(26): label('α L',120,528,34); label('α U',427,528,34)
    with at(27): label('+ L2',245,528,29,GREEN); label('+ U2',555,528,29,GREEN)
    with at(28): label('O = U / L',803,522,35,GREEN)
    scene('summary',29)
    with at(29): label('FLASHATTENTION',100,88,46); chef(242,342,1.9,'aha')
    with at(30): label('EXACT',510,205,42,GREEN); label('Q K',929,215,28); label('T',1032,196,16)
    with at(31):
        label('MEM',511,304,31); label('O(N',667,300,32); label('2',770,280,18); label(')',793,300,32)
        arrow('memory',850,318,915,318); label('O(N)',952,300,32,GREEN)
    with at(32): label('MATH',511,392,31); label('O(N',710,390,32); label('2',811,370,18); label(')',834,390,32)
    with at(33): label('2 - 4 ×',512,492,38,AMBER)
    with at(34): label('SPEEDUP',873,495,29)
    with at(35): label('LESS IO',131,535,32,GREEN)
    def motion_offset(scene,gid,t):
        if scene != 'kitchen' or gid not in ('runner','crate') or not c[3].start <= t <= c[4].end:
            return 0,0
        phase=(t-c[3].start)/(c[4].end-c[3].start)
        return round(220*math.sin(math.pi*phase)**2), -round(6*math.sin(10*math.pi*phase)**2)
    b.motion_offset=motion_offset
    return voice,c,a,duration,b


if __name__ == '__main__':
    voice,cues,alignment,duration,board=prepare()
    board.export(EP/'stroke-ledger.json')
    check_ledger(EP/'stroke-ledger.json',EP/'stroke-check.json')
    edit=board.edits[0]
    master,stats=mix(EP,voice,duration,'bgm-carefree',[
        ('kenney-interface-back-001',edit.select,'选中小块'),
        ('kenney-rpg-book-place1',edit.land,'落在灶台')])
    write_json(EP/'output/cache/mix.json',stats)
    render(board,cues,master,VIDEO,duration)
