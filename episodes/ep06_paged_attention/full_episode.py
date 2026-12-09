"""EP06. Each board beat uses the measured boundary of its Mandarin sentence."""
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

VIDEO = EP / 'output/ep06-paged-attention.mp4'


def prepare():
    lines = [s[2:] for s in (EP/'script.md').read_text().splitlines() if s.startswith('> ')]
    voice, cues, alignment = synthesize(lines, EP/'output/cache/voice', EP/'ep06-paged-attention.srt')
    duration = math.ceil((alignment['duration']+1)*FPS)/FPS
    assert 150 <= duration <= 210
    b = Board(2024)

    def scene(name, i):
        b.canvas(name, cues[i].start if i else 0)

    def at(i):
        return beat(b, cues[i].start if i else 0, cues[i].end-.24)

    def label(s,x,y,h=32,color=INK,owner=None):
        b.label(owner or s,s,x,y,h,color=color,width=max(2.8,h*.085))

    def arrow(name, x, y, tx, ty, color=INK):
        b.arrow(name,(x,y),(x+(tx-x)/3,y),(tx-(tx-x)/3,ty),(tx,ty),color=color)

    def seat(i):
        x = 445 + (i % 5)*145
        y = 220 + (i // 5)*145
        color = GREEN if i < 4 else AMBER
        b.path(f'chair{i}',[(x,y),(x,y+40),(x+58,y+40),(x+58,y+70)],color,5)
        b.path(f'leg{i}',[(x+5,y+40),(x+5,y+70)],color,5)
        if i < 4:
            b.path('diner',arc(x+33,y+8,11,12,0,360),GREEN)
            b.path('diner',[(x+33,y+21),(x+33,y+35)],GREEN)

    scene('reservation',0)
    with at(0):
        actor(b,'host',225,317,1.75,'confused')
        label('WAIT?',425,90,45,RED)
    with at(1):
        for i in range(4): seat(i)
    with at(2):
        for i in range(4,10): seat(i)
    with at(3): label('6 / 10 = 60%',442,513,40,AMBER)

    scene('cache',4)
    with at(4): label('KV CACHE',115,84,52)
    with at(5): label('TOKEN',118,225,33); arrow('kv',328,243,430,243); label('K + V',480,225,33,GREEN)
    with at(6): label('QUERY',117,351,32); arrow('read',327,369,433,369); label('READ HISTORY',480,351,32)
    with at(7): actor(b,'planner',1030,252,1.5,'thinking')
    with at(8): label('RESERVE',118,510,31,AMBER)
    with at(9):
        for i in range(8): b.box('memory',430+i*85,498,52,52,color=RED if i in (1,2,5) else GREEN)
    with at(10): label('?',1143,510,31)

    scene('page-table',11)
    with at(11): label('BLOCK TABLE',100,76,40)
    with at(12): label('A',115,220,34); label('L0',225,220,30); label('L1',225,360,30)
    with at(13):
        for y,page in [(175,'P5'),(320,'P2')]:
            b.box(page,855,y,310,112)
            label(page,885,y+40,28)
    with at(14):
        label('KV',1021,218,28,GREEN)
        arrow('first',320,235,820,235)
    with at(15):
        b.box('new',418,466,116,60,color=BLUE)
        label('KV',449,483,26,BLUE,'new')
    c=cues[16]
    schedule_drag(b,'new',(578,-120),tuple(c.start+(c.end-c.start)*u for u in (.02,.16,.78,.91,.98)),
                  '把甲的第五个词元所在的新逻辑块放进物理二号槽')
    with at(17): arrow('second',320,375,820,375,GREEN)
    with at(18): label('READ  P5  P2',402,523,30)

    scene('fork',19)
    with at(19): label('FORK',110,82,44); label('A',170,238,38); label('B',170,403,38)
    with at(20):
        label('P5  P2',332,240,34,GREEN)
        label('P5  P2',332,405,34,GREEN)
    with at(21): label('WRITE?',670,405,32,RED)
    scene('copy-on-write',22)
    with at(22):
        label('COPY ON WRITE',108,78,42)
        label('A',130,215,38); label('P5  P2',312,217,36,GREEN)
        label('B',130,383,38); label('P5  P8',312,385,36,GREEN)
        label('P2',738,245,32); arrow('copy',792,302,937,383); label('P8',984,372,32)
    with at(23): label('+ KV',977,465,29,BLUE)
    with at(24): label('P5  SHARED',111,533,32)

    scene('accounting',25)
    with at(25):
        label('9 TOKENS',119,82,44)
        for i in range(12):
            x=133+(i//4)*352+(i%4)*58
            b.box('token',x,220,32,43,color=GREEN if i<9 else AMBER)
    with at(26): label('BLOCKS = CEIL(N / B)',120,340,32)
    with at(27): label('TAIL = 0 ... B - 1',120,431,31,AMBER)
    with at(28): label('BLOCK SIZE',120,530,30)
    with at(29): label('ATTENTION',765,530,30,GREEN)
    scene('summary',30)
    with at(30):
        actor(b,'host',205,325,1.75,'aha')
        label('PAGED ATTENTION',378,83,44)
    with at(31): label('A',395,222,38); arrow('lookup',485,242,610,242); label('P5  P2',690,222,38,GREEN)
    with at(32): label('B',395,365,38); arrow('lookup',485,385,610,385); label('P5  P8',690,365,38,GREEN)
    with at(33): label('ALLOCATE ON DEMAND',379,515,34)
    return voice,cues,alignment,duration,b
if __name__=='__main__':
    voice,cues,alignment,duration,board=prepare()
    board.export(EP/'stroke-ledger.json')
    check_ledger(EP/'stroke-ledger.json',EP/'stroke-check.json')
    master,stats=mix(EP,voice,duration,'bgm-carefree',[
        ('kenney-interface-back-001',board.edits[0].select,'选中新键值块'),
        ('kenney-rpg-book-place1',board.edits[-1].land,'物理二号槽落位')])
    write_json(EP/'output/cache/mix.json',stats)
    render(board,cues,master,VIDEO,duration)
