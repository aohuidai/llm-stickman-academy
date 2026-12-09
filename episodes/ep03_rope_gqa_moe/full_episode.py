"""EP03. Each board beat uses the measured boundary of its Mandarin sentence."""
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

VIDEO = EP / 'output/ep03-rope-gqa-moe.mp4'
LANES = [120, 245, 370, 495, 735, 860, 985, 1110]


def prepare():
    lines = [s[2:] for s in (EP/'script.md').read_text().splitlines() if s.startswith('> ')]
    voice, cues, alignment = synthesize(lines, EP/'output/cache/voice', EP/'ep03-rope-gqa-moe.srt')
    duration = math.ceil((alignment['duration']+1)*FPS)/FPS
    assert 150 <= duration <= 210
    b = Board(2024)

    def scene(name, i):
        b.canvas(name, cues[i].start if i else 0)

    def at(i):
        return beat(b, cues[i].start if i else 0, cues[i].end-.24)

    def label(s,x,y,h=32,color=INK,owner=None):
        b.label(owner or s,s,x,y,h,color=color,width=max(2.8,h*.085))

    def clock(x,y,r):
        b.path('dial',arc(x,y,r,r),INK,3)
        for j in range(12):
            a = j*math.pi/6
            b.path('tick',[(x+d*math.sin(a),y-d*math.cos(a)) for d in (r-7,r)],INK,2)

    def progress(t,i):
        u = min(1,max(0,(t-cues[i].start)/(cues[i].end-cues[i].start)))
        return u*u*(3-2*u)

    def hand(x,y,angle,color):
        b.path('hand',[(x,y),(x,y-58),(x-6,y-46),(x,y-58),(x+6,y-46)],color,5)
        s = b.strokes[-1]
        visible = s.visible
        def rotated(t):
            a = math.radians(angle*progress(t,8)+60*progress(t,10))
            return [(x+(px-x)*math.cos(a)-(py-y)*math.sin(a),
                     y+(px-x)*math.sin(a)+(py-y)*math.cos(a)) for px,py in visible(t)]
        s.visible = rotated

    scene('classroom',0)
    with at(0):
        actor(b,'student',255,305,1.8,'confused')
        label('M - N ?',550,180,54)
    with at(1):
        for j,s in enumerate(('1  ROPE','2  GQA','3  MOE')):
            label(s,130+j*385,520,37,(BLUE,GREEN,AMBER)[j])
    with at(2): label('Q',560,352,48,BLUE); label('K',880,352,48,GREEN)
    with at(3): b.path('gap',[(641,380),(828,380)],INK,3)
    scene('rotary',4)
    with at(4):
        label('ROPE',110,92,53)
        for x in (325,845): clock(x,315,94)
    with at(5):
        hand(325,315,90,BLUE); hand(845,315,30,GREEN)
    with at(6): label('Q',136,295,36,BLUE); label('K',1040,295,36,GREEN)
    with at(7): label('SU ET AL. 2021',730,110,24)
    with at(8): label('M = 3',241,450,32); label('N = 1',760,450,32)
    with at(9): label('60',559,302,38,AMBER); b.path('deg',arc(645,300,5,5),AMBER,3)
    with at(10): label('+ 2',433,447,30,BLUE); label('+ 2',953,447,30,GREEN)
    with at(11): label('5 - 3 = 2',744,542,30)
    with at(12): label('3 - 1 = 2',235,542,30)
    scene('study',13)
    with at(13): label('GQA',108,90,50); label('AINSLIE ET AL. 2023',675,107,23)
    with at(14):
        for x in LANES: b.icon('notebooks','book',x,172,52,width=3)
    with at(15):
        for j,x in enumerate(LANES):
            owner = f'Q{j+1}'
            label(owner,x,274,31,BLUE,owner)
    with at(16):
        for x,name in ((103,'KV A'),(716,'KV B')):
            b.path(name,[(x,464),(x,481),(x+463,481),(x+463,464)],GREEN,4)
            label(name,x+159,528,33,GREEN)
    for group,i in enumerate((17,18)):
        step = (cues[i].end-cues[i].start)/4
        for j in range(4):
            start = cues[i].start+j*step
            schedule_drag(b,f'Q{group*4+j+1}',(0,125),
                          tuple(start+u*step for u in (.01,.10,.84,.92,.99)),
                          f'将查询头移入第{group+1}组，共用同一份键值缓存')
    with at(19): label('4 Q',309,285,26)
    with at(20): label('4 Q',920,285,26)
    scene('cache',21)
    with at(21):
        label('KV CACHE',106,92,48)
        for j,(name,n) in enumerate((('MHA',8),('GQA',2))):
            y=208+j*124
            label(name,126,y,37)
            for k in range(n): b.icon(name,'book',388+92*k,y-4,48,color=GREEN)
    with at(22):
        label('MQA',126,456,37); b.icon('one','book',388,452,48,color=GREEN)
    with at(23): label('8 / 2 / 1',742,533,32,AMBER)
    scene('experts',24)
    with at(24):
        label('MIXTRAL',110,90,44)
        for j in range(8):
            x,y=498+(j%4)*180,245+(j//4)*214
            actor(b,f'E{j+1}',x,y,.78,'thinking')
            label(str(j+1),x-7,y+87,23)
    with at(25):
        actor(b,'gate',206,324,1.35,'pointing')
        label('ROUTER',104,476,32)
    with at(26): label('TOP 2 / 8',715,103,33)
    with at(27):
        for y in (221,435): b.icon('wake','spark',715,y-40,30,color=AMBER)
    with at(28):
        label('.7',732,269,23,GREEN); label('.3',732,485,23,GREEN)
    with at(29): label('TOKEN',119,180,28,BLUE)
    with at(30): label('2 FFN',139,552,25,GREEN)
    with at(31): b.path('split',[(386,177),(386,554)],INK,3)
    def offset(scene,gid,t):
        if scene=='experts' and gid in ('E2','E6'):
            return 0,-round(16*progress(t,27))
        return 0,0
    b.motion_offset=offset
    scene('architecture',32)
    with at(32):
        label('TRANSFORMER',109,92,44)
        label('ROPE',125,224,40,BLUE); label('Q K',461,224,34); label('M - N',874,224,34,BLUE)
    with at(33):
        label('GQA',125,340,40,GREEN); label('8 Q',461,340,34); label('2 KV',874,340,34,GREEN)
    with at(34):
        label('MOE',125,457,40,AMBER); label('8 FFN',461,457,34); label('TOP 2',874,457,34,AMBER)
    with at(35): b.path('underline',[(125,551),(1084,551)],INK,3)
    return voice,cues,alignment,duration,b


if __name__=='__main__':
    voice,cues,alignment,duration,board=prepare()
    board.export(EP/'stroke-ledger.json')
    check_ledger(EP/'stroke-ledger.json',EP/'stroke-check.json')
    master,stats=mix(EP,voice,duration,'bgm-carefree',[
        ('kenney-interface-back-001',board.edits[0].select,'选中第一位同学'),
        ('kenney-rpg-book-place1',board.edits[-1].land,'第二组就位')])
    write_json(EP/'output/cache/mix.json',stats)
    render(board,cues,master,VIDEO,duration)
