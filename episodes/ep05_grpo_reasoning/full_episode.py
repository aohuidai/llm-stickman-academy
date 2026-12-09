"""EP05. Each board beat uses the measured boundary of its Mandarin sentence."""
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

VIDEO = EP / 'output/ep05-grpo-reasoning.mp4'


def prepare():
    lines = [s[2:] for s in (EP/'script.md').read_text().splitlines() if s.startswith('> ')]
    voice, cues, alignment = synthesize(lines, EP/'output/cache/voice', EP/'ep05-grpo-reasoning.srt')
    duration = math.ceil((alignment['duration']+1)*FPS)/FPS
    assert 150 <= duration <= 210
    b = Board(2024)

    def scene(name, i):
        b.canvas(name, cues[i].start if i else 0)

    def at(i):
        return beat(b, cues[i].start if i else 0, cues[i].end-.24)

    def label(s,x,y,h=32,color=INK,owner=None):
        b.label(owner or s,s,x,y,h,color=color,width=max(2.8,h*.085))

    scene('cost',0)
    with at(0):
        actor(b,'solver',235,290,1.45,'panicked')
        label('LONG COT',460,120,48)
        b.icon('draft','book',465,240,100)
    with at(1): label('POLICY',645,232,32,BLUE); label('CRITIC',645,365,32,RED)
    with at(2): b.box('p',925,219,175,62,color=BLUE); b.box('v',925,353,175,62,color=RED)
    with at(3): label('2 X MODEL STATE',410,502,32)
    with at(4): label('?',1140,363,38,RED)
    scene('sample',5)
    with at(5): label('GRPO',112,84,56,BLUE); actor(b,'guide',224,347,1.4,'pointing')
    with at(6): label('1 + ... + 10 = ?',460,106,40)
    def card(owner,x,y,name):
        b.box(owner,x,y,152,90)
        label(name,x+35,y+31,28,INK,owner)
    with at(7):
        card('first',472,238,'O1'); card('second',824,238,'O2')
    with at(8):
        card('third',472,414,'O3'); card('fourth',824,414,'O4')
    scene('score',9)
    with at(9): label('55   +2',118,100,40,GREEN)
    with at(10): b.box('format',600,85,116,74); label('55',632,107,28); label('+1',760,103,36,AMBER)
    for cue, start, score, color in [(11,0,'0',RED),(12,2,'2',GREEN)]:
        with at(cue):
            for j in range(start,start+2):
                x=118+j*270
                card('answer'+str(j),x,252,'O'+str(j+1))
                label(score,x+58,405,42,color)
    with at(13): label('REWARD',125,520,31)
    scene('ruler',14)
    with at(14):
        label('MEAN = 1',112,74,32)
        for x,s in zip([214,427,775,988],'0022'):
            b.box('scores',x,161,82,80,color=BLUE)
            label(s,x+28,188,26,BLUE,'scores')
    with at(15):
        label('STD = 1',790,74,32)
        b.path('scale',[(155,410),(1125,410)])
        for x,s in [(362,'-1'),(640,'0'),(921,'+1')]:
            b.path('tick',[(x,410),(x,423)])
            label(s,x-20,452,28)
    c=cues[16]
    schedule_drag(b,'scores',(0,139),tuple(c.start+(c.end-c.start)*u for u in (.02,.15,.8,.92,.98)),
                  '四张卡片成对落在负一与正一刻度上方')
    with at(17): label('A',181,546,32,GREEN); label('I',211,567,14,GREEN); label('= (R',244,546,32); label('I',367,567,14); label('- MEAN) / STD',410,546,32)
    with at(18): b.path('minus',[(238,265),(485,265)],RED); b.path('plus',[(796,265),(1045,265)],GREEN)
    with at(19): label('STD = 0 ?',480,76,23,AMBER)
    scene('update',20)
    with at(20): label('GRPO',114,79,47); label('CRITIC',865,94,32,RED); b.path('cancel',[(854,139),(1080,81)],RED)
    with at(21): label('A',133,201,35,GREEN); label('TOKEN 1 ... TOKEN N',260,205,30)
    with at(22): label('RATIO = NEW / OLD',130,297,33,BLUE)
    with at(23): label('+A',861,290,32,GREEN); label('-A',1010,290,32,RED)
    with at(24): label('MIN(RATIO × A   CLIP(RATIO) × A)',130,404,28); b.path('comma',[(487,430),(483,439)])
    with at(25): label('- KL',131,511,36,AMBER); label('POLICY / REF',425,518,27)
    scene('aha',26)
    with at(26): label('R1-ZERO',117,84,48); actor(b,'student',247,340,1.5,'thinking')
    with at(27): label('WAIT...',510,189,43,AMBER)
    with at(28): label('1 + 10 = 11',510,297,37); label('5 × 11 = 55',510,404,37,GREEN)
    with at(29): b.path('checked',[(1001,427),(1021,448),(1070,384)],GREEN,6)
    with at(30): label('VERIFY',510,522,32)
    scene('season',31)
    with at(31): label('SEASON 1',110,75,45); label('TRANSFORMER',115,230,29)
    with at(32):
        b.arrow('link',(465,246),(480,246),(505,246),(525,246))
        label('FLASHATTENTION',570,230,30,BLUE)
        b.arrow('turn',(1052,287),(1115,312),(1122,359),(1068,378))
        label('ROPE/GQA/MOE',691,413,32)
    with at(33):
        b.arrow('back',(650,431),(625,431),(590,431),(561,431))
        label('PPO/DPO',345,416,26,AMBER)
        b.arrow('back',(311,431),(285,431),(260,431),(235,431))
        label('GRPO',85,411,30,GREEN)
    with at(34): b.path('finish',[(88,473),(202,473)],GREEN,4)
    return voice,cues,alignment,duration,b

if __name__=='__main__':
    voice,cues,alignment,duration,board=prepare()
    board.export(EP/'stroke-ledger.json')
    check_ledger(EP/'stroke-ledger.json',EP/'stroke-check.json')
    master,stats=mix(EP,voice,duration,'bgm-carefree',[
        ('kenney-interface-back-001',board.edits[0].select,'选中四张分数卡'),
        ('kenney-rpg-book-place1',board.edits[-1].land,'组内标尺落位')])
    write_json(EP/'output/cache/mix.json',stats)
    render(board,cues,master,VIDEO,duration)
