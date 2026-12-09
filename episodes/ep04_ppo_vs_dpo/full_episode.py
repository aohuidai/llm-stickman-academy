"""EP04. Each board beat uses the measured boundary of its Mandarin sentence."""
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

VIDEO = EP / 'output/ep04-ppo-vs-dpo.mp4'
from engine.lettering import SHAPES
SHAPES.update({'*':'42 48/14 76/16 74','β':'0A 21 40 60 72 64 35/35 66 77 69 49 27'})


def prepare():
    lines = [s[2:] for s in (EP/'script.md').read_text().splitlines() if s.startswith('> ')]
    voice, cues, alignment = synthesize(lines, EP/'output/cache/voice', EP/'ep04-ppo-vs-dpo.srt')
    duration = math.ceil((alignment['duration']+1)*FPS)/FPS
    assert 150 <= duration <= 210
    b = Board(2024)

    def scene(name, i):
        b.canvas(name, cues[i].start if i else 0)

    def at(i):
        return beat(b, cues[i].start if i else 0, cues[i].end-.24)

    def label(s,x,y,h=32,color=INK,owner=None):
        b.label(owner or s,s,x,y,h,color=color,width=max(2.8,h*.085))

    def person(i,name,x,pose,color):
        with at(i):
            actor(b,name,x,285,1.25,pose)
            label(name,x-len(name)*12,425,24,color)

    scene('exam',0)
    with at(0):
        actor(b,'pupil',250,295,1.65,'confused')
        label('Q1',475,178,49)
    with at(1): label('Q2   Q3   ?',475,300,44,RED)
    with at(2): label('NEXT TOKEN',445,466,38)
    with at(3): b.path('rule',[(449,532),(902,532)],RED,4)
    scene('pair',4)
    with at(4): label('SFT',115,90,52); actor(b,'teacher',255,318,1.6,'pointing')
    with at(5): label('X',489,279,42)
    with at(6): label('A   ICE',710,191,40,GREEN); label('B   Q1',710,370,40,RED)
    with at(7): b.path('pick',[(1034,214),(1052,233),(1091,176)],GREEN,6)
    with at(8): label('A WINS',726,507,36,GREEN)
    scene('circus',9)
    with at(9): label('RLHF / PPO',105,91,43)
    person(10,'POLICY',206,'pointing',BLUE)
    person(11,'REWARD',491,'thinking',GREEN)
    with at(12): label('SCORE',432,515,25)
    with at(13): label('SAMPLE',139,515,25)
    person(14,'REF',775,'panicked',AMBER)
    with at(15):
        label('KL',750,515,25)
        b.path('leash',[(616,303),(637,321),(656,324),(677,311)],AMBER,4)
    person(16,'CRITIC',1053,'aha',RED)
    with at(17): label('VALUE',993,515,25)
    scene('update',18)
    with at(18): label('PPO',107,90,52); label('SAMPLE   SCORE   UPDATE',123,248,37)
    with at(19): label('TRAIN   POLICY + CRITIC',123,372,32,BLUE)
    with at(20): label('VRAM    KL    STEP SIZE',123,507,32,AMBER)
    scene('substitution',21)
    with at(21): label('DPO',105,83,45); label('RAFAILOV  2023',730,96,24)
    with at(22): label('W',197,205,33,GREEN); label('L',355,205,33,RED)
    with at(23): label('P(W) = SIGMOID(RW - RL)',514,205,27)
    with at(24): label('0',109,502,28); label('0.5',265,502,28)
    with at(25): label('P* / REF',125,299,27)
    with at(26): label('R = β LOG(P*/REF) + C',125,380,28,BLUE,'inverse')
    c=cues[27]
    schedule_drag(b,'inverse',(408,-62),tuple(c.start+(c.end-c.start)*u for u in (.02,.15,.80,.92,.98)),
                  '把最优策略的反解式代入同题两份回答的奖励差')
    with at(28): label('C - C = 0',592,426,32,GREEN)
    with at(29): label('S = LOG(P / REF)',533,524,29)
    scene('loss',30)
    with at(30):
        label('DPO',110,89,51)
        label('M = β (SW - SL)',150,239,43,BLUE)
        label('S = LOG(P / REF)',150,348,32)
    with at(31): label('LOSS = -LOG(SIGMOID(M))',150,487,33,GREEN)
    scene('compare',32)
    with at(32):
        label('PPO',145,92,50,BLUE); label('SAMPLE',145,217,35)
        label('REWARD + CRITIC',145,322,28); label('KL',145,431,35)
    with at(33):
        label('DPO',722,92,50,GREEN); label('W / L PAIRS',722,217,33)
        label('LOG(P / REF)',722,322,30)
    with at(34): label('HUMAN CHOICE',722,431,31,GREEN)
    return voice,cues,alignment,duration,b


if __name__=='__main__':
    voice,cues,alignment,duration,board=prepare()
    board.export(EP/'stroke-ledger.json')
    check_ledger(EP/'stroke-ledger.json',EP/'stroke-check.json')
    master,stats=mix(EP,voice,duration,'bgm-carefree',[
        ('kenney-interface-back-001',board.edits[0].select,'选中奖励反解式'),
        ('kenney-rpg-book-place1',board.edits[-1].land,'反解式落位')])
    write_json(EP/'output/cache/mix.json',stats)
    render(board,cues,master,VIDEO,duration)
