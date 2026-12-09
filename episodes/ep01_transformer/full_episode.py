"""Rebuild EP01 with the studio venv from any directory."""
import json
import math
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
ROOT = EP.parents[1]
sys.path.insert(0, str(ROOT))

from engine.editor_ops import schedule_drag
from engine.media import FPS
from engine.stickman import actor
from engine.strokes import AMBER, BLUE, GREEN, INK, RED, Board, arc, bezier
from engine.tts_align import synthesize
from episodes.ep01_transformer.pilot_20s import beat

SLATE = "#52616D"
VIOLET = "#795784"
MEDIANS = json.loads((EP/"hanzi-medians.json").read_text())["medians"]


def words(b, gid, text, x, y, size, color=INK, width=None):
    """Chinese labels use editable APL-licensed character stroke medians."""
    weight = width or max(2.1, min(4.4, size*.09))
    for char in text:
        if char in MEDIANS:
            for points in MEDIANS[char]:
                b.path(gid, [(x+a*size/1024, y+(900-v)*size/1024) for a,v in points],
                       color, weight)
            x += size
        else:
            from engine.lettering import glyph
            b.label(gid,char,x,y,size,color=color,width=weight)
            x += glyph(char)[1]*size/10


def link(b, gid, a, z, color=INK):
    mid = tuple((v+w)/2 for v,w in zip(a,z))
    b.arrow(gid,a,mid,mid,z,color=color,width=3)


def apple(b, gid, x, y, k):
    def draw(coords, color):
        b.path(gid, [(x+a*k,y+v*k) for a,v in coords],color,4)
    draw(bezier((0,-18),(-45,-45),(-53,5),(-25,36)) +
         bezier((-25,36),(-13,51),(-6,35),(3,38)) +
         bezier((3,38),(20,55),(41,24),(43,1)) +
         bezier((43,1),(50,-27),(21,-37),(0,-18)), RED)
    draw(bezier((0,-18),(0,-33),(3,-38),(13,-45)),INK)
    draw(bezier((4,-28),(-12,-25),(-23,-35),(-23,-46)) +
         bezier((-23,-46),(-6,-48),(0,-40),(4,-28)),GREEN)


def glasses(b, gid, x, y, scale, color):
    for dx in (0,32):
        b.path(gid,[(x+(dx+a)*scale,y+v*scale) for a,v in
                    [(0,0),(23,0),(22,10),(17,15),(7,15),(2,11),(0,0)]],color,3.6)
    b.path(gid,[(x+23*scale,y+4*scale),(x+28*scale,y+2*scale),(x+32*scale,y+4*scale)],color,3)
    b.path(gid,[(x+55*scale,y),(x+64*scale,y-6*scale)],color,3)


def storyboard(cues):
    b = Board(2017)
    def time(i):
        return cues[i].start
    def scene(name,i):
        b.canvas(name,time(i) if i else 0)
    def phrase(i, hold=.32):
        return beat(b, time(i) if i else 0, cues[i].end-hold)
    def title(text):
        words(b,"heading",text,100,92,46)
    def label(text,x,y,size=35,color=INK):
        words(b,text,text,x,y,size,color)
    def paper(gid,x,y,w,h,color=INK):
        b.box(gid,x,y,w,h,9,color=color,width=3)
    scene("relay",0)
    with phrase(0):
        actor(b,"reader",227,330,2.6,"panicked")
        label("?",330,155,69,RED)
        title("谁丢了名字")
    with phrase(1):
        b.icon("note","book",330,260,105,width=4)
        label("他",353,294,40,BLUE)
        label("第50字",345,405,34,SLATE)
        label("小明",565,231,49,BLUE)
    with phrase(2):
        label("RNN",560,136,40)
        for i,x in enumerate((590,820,1050)):
            actor(b,f"courier-{i}",x,362,1.5,("carrying","carrying","confused")[i])
            if i:
                link(b,"pass",(x-141,315),(x-65,313),SLATE)
    with phrase(3):
        for x,n in [(565,80),(796,43),(1024,13)]:
            b.path("signal",[(x,492),(x+n,492)],BLUE,7)
        label("?",1052,237,51,RED)
        label("记忆逐站传递",691,533,37)

    scene("library",4)
    with phrase(4):
        title("词语图书馆")
        for x,pose in [(263,"thinking"),(633,"carrying"),(1000,"pointing")]:
            actor(b,pose,x,395,1.8,pose)
        b.path("counter",[(120,536),(1165,536)],SLATE,3)
    with phrase(5):
        label("词向量",590,195,36)
        for x in (263,633,1000):
            link(b,"projection",(639,250),(x,304),SLATE)
    for i,(x,key,role,color) in enumerate([(140,"Q","索书单",BLUE),(507,"K","书脊标签",AMBER),(876,"V","书页内容",GREEN)],6):
        with phrase(i):
            paper(key,x,549,264,48,color)
            label(key,x+17,556,29,color)
            label(role,x+76,554,33)
            if key=="Q":
                paper("slip",304,343,80,59,BLUE)
                label("?",330,352,34,BLUE)
            if key=="K":
                b.path("tag",[(614,383),(643,383)],AMBER,4)
            if key=="V":
                b.icon("pages","book",1085,360,72,color=GREEN)
    scene("two-apples",9)
    with phrase(9):
        title("苹果是哪一个")
        actor(b,"reader",232,358,2.2,"thinking")
        apple(b,"fruit",439,340,1.08)
        label("苹果",375,445,48)
    with phrase(10):
        b.arrow("food-link",(495,310),(544,228),(603,224),(672,226),color=GREEN,width=6)
        label("吃苹果",701,190,56)
        label("水果",978,206,42,GREEN)
    with phrase(11):
        b.arrow("event-link",(500,374),(556,435),(598,437),(672,435),color=BLUE,width=6)
        label("苹果发布会",697,393,50)
        label("公司",1006,405,42,BLUE)
    with phrase(12):
        b.path("same",bezier((378,510),(412,520),(447,522),(480,511)),RED,4)
        label("同一个词",420,540,35)
        link(b,"context",(586,562),(661,562))
        label("两种上下文",690,540,35)

    scene("lookup",13)
    xs = (420,680,940)
    qx,qy = 120,217
    # One completed blue card visits each amber key. Each new score remains visible.
    with beat(b,time(13),time(13)+3.35):
        paper("query",qx,qy,132,63,BLUE)
        words(b,"query","Q",qx+12,qy+15,32,BLUE)
        words(b,"query","苹果",qx+53,qy+13,31)
        for j,x in enumerate(xs,1):
            paper(f"key{j}",x,285,132,59,AMBER)
            label("K"+str(j),x+36,300,30,AMBER)
    targets = [(time(13)+3.45,time(14)+.30),(time(14)+1.78,time(14)+4.72),
               (time(15)+.57,time(15)+3.05)]
    origin = qx
    for j,(x,(a,z)) in enumerate(zip(xs,targets)):
        e=schedule_drag(b,"query",(x-origin,0),(a,a+.30,z-.48,z-.20,z),
                        f"苹果的同一张查询卡与 K{j+1} 配对并记录点积")
        origin=x
        with beat(b,e.end,e.end+.64):
            label(str(2*j),x+52,367,40,RED)
    with beat(b,b.clock,cues[15].end-.20):
        label("点积",137,368,40,RED)
    with phrase(16):
        title("缩放点积")
        label("/ √4",150,439,30)
        for j,x in enumerate(xs):
            link(b,"scale",(x+64,417),(x+64,442),SLATE)
    with phrase(17):
        for j,x in enumerate(xs):
            label(str(j),x+53,464,40)
        label("维度",137,524,34)
        label("4",227,523,33,BLUE)
    with phrase(18):
        label("分数缩放",492,540,35)
        link(b,"soften",(658,557),(740,557),GREEN)
        label("缓和饱和",766,540,35,GREEN)

    scene("readout",19)
    with phrase(19):
        title("分数变成权重")
        label("SOFTMAX",126,209,35)
        for j,y in enumerate((300,385,470)):
            label(str(j),164,y,38)
            link(b,"map",(218,y+19),(318,y+19),SLATE)
            b.path("probability",[(345,y+18),(345+[28,78,214][j],y+18)],GREEN,14)
    with phrase(20):
        for n,y in zip(("9%","24%","67%"),(300,385,470)):
            label(n,590,y,32,GREEN)
        label("合计",330,540,32)
        label("100%",418,542,30,GREEN)
    with phrase(21):
        for j,y in enumerate((300,385,470),1):
            label("× V"+str(j),701,y,30)
        b.path("brace",bezier((892,290),(935,305),(895,380),(938,401))+
               bezier((938,401),(898,423),(937,494),(892,512)),SLATE,3)
        label("Σ",975,380,56,BLUE)
    with phrase(22):
        for j,y in enumerate((300,385,470)):
            label("("+str(int(j==2))+")",833,y+1,22,BLUE)
        label("0.67",1010,464,34,BLUE)
        link(b,"out",(989,447),(1015,458),BLUE)
    with phrase(23):
        label("带回上下文",760,541,38,BLUE)
        label("加权求和",770,183,39)
        # Compact formula with true raised transpose and lowered key dimension.
        label("SOFTMAX(",501,106,24)
        label("QK",692,106,24,BLUE)
        label("T",742,94,15,BLUE)
        label("/ √",766,106,24)
        label("D",827,106,24)
        label("K",851,123,15)
        label(") V",879,106,24,GREEN)

    scene("heads",24)
    colors=[BLUE,RED,GREEN,AMBER,VIOLET,"#317784","#AE546D","#68773A"]
    with phrase(24):
        title("八副眼镜")
        actor(b,"observer",281,389,2.6,"aha")
        glasses(b,"lens1",225,307,1.65,colors[0])
        # Seven more transparent frames fan upward from a common temple.
        for j in range(1,8):
            x,y=223+j*8,307-j*17
            glasses(b,f"lens{j+1}",x,y,1.65,colors[j])
            b.path("temple",[(x+103,y-9),(362,315)],colors[j],2.2)
    with phrase(25):
        label("每头各学一组",500,210,39)
        for j,(letter,c) in enumerate(zip("QKV",(BLUE,AMBER,GREEN))):
            paper(letter,496+112*j,286,88,77,c)
            label(letter,522+112*j,304,40,c)
    with phrase(26):
        label("指代",523,408,38,VIOLET)
        label("动作",699,408,38,GREEN)
        label("?",626,403,35,SLATE)
    with phrase(27):
        for j,c in enumerate(colors):
            b.path("lanes",[(878,200+j*29),(951,200+j*29),(1024,300+j*6)],c,3)
        paper("combine",1024,286,130,76)
        label("拼接",1041,304,39)
        link(b,"project",(1090,379),(1090,450))
        label("线性变换",988,470,39,BLUE)

    scene("positions",28)
    with phrase(28):
        title("座位也有信息")
        for x,a,z in zip((225,575,925),"狗追人","人追狗"):
            label(a,x,212,71)
            label(z,x,411,71)
            b.path("seat",[(x-30,302),(x+106,302),(x+106,315)],SLATE,4)
            b.path("seat",[(x-30,501),(x+106,501),(x+106,514)],SLATE,4)
    with phrase(29):
        for j,x in enumerate((225,575,925),1):
            label(str(j),x+100,247,33,BLUE)
            label(str(j),x+100,446,33,BLUE)
        label("词向量 + 位置编码",368,543,36,BLUE)
        for j in (1,2):
            b.path("frequencies",[(x,155+9*math.sin((x-752)*.034*j)) for x in range(752,1083,4)],
                   (GREEN,AMBER)[j-1],2.5)
    scene("highway",30)
    with phrase(30):
        title("给梯度修条近路")
        label("输入",108,365,43)
        link(b,"in",(216,389),(366,389))
        paper("layer",379,339,198,99)
        label("子层",426,365,45)
        link(b,"out",(595,389),(732,389))
        b.path("skip",[(274,386),(274,241),(760,241),(760,347)],GREEN,5)
        link(b,"add-skip",(760,309),(760,351),GREEN)
        label("残差",430,181,37,GREEN)
        b.path("sum",arc(760,389,31,31))
        label("+",747,375,29)
    with phrase(31):
        link(b,"normalized",(803,389),(906,389))
        paper("norm",922,338,232,100,BLUE)
        label("层归一化",944,366,45,BLUE)
        label("每个位置单独归一化",486,511,36)

    scene("transformer",32)
    with phrase(32):
        title("原版 TRANSFORMER")
        label("编码器",187,191,38,BLUE)
        label("输入 + 位置",129,277,30)
        link(b,"encoder-in",(225,323),(225,356))
        paper("encoder",106,369,265,130,BLUE)
        label("自注意力",151,380,35)
        label("前馈",190,446,34)
        link(b,"enc-ff",(228,419),(228,439),SLATE)
    with phrase(33):
        label("解码器",741,190,38,GREEN)
        label("已生成词 + 位置",681,270,29)
        link(b,"decoder-in",(803,313),(803,344))
        paper("decoder",648,352,313,166,GREEN)
        label("遮罩自注意力",695,365,32)
    with phrase(34):
        link(b,"memory",(379,429),(636,429),BLUE)
        label("K V",448,375,33,BLUE)
        label("交叉注意力",710,416,34)
        link(b,"decoder-q",(804,399),(804,412),SLATE)
    with phrase(35):
        label("前馈",770,469,32)
        link(b,"decoder-ff",(804,451),(804,465),SLATE)
        for x in (317,893):
            label("×6",x,535,32)
        label("各子层均带残差和层归一化",174,567,25,SLATE)
    with phrase(36):
        link(b,"vocab",(968,436),(1018,436))
        label("投影",1033,361,32)
        label("SOFTMAX",1022,422,22,GREEN)
        label("下一词",1028,477,32)
    with phrase(37,1.0):
        label("他",506,177,30)
        b.arrow("callback",(511,218),(480,249),(430,251),(398,232),color=BLUE,width=3)
        label("小明",356,177,30,BLUE)
    return b


def prepare():
    lines = [s[2:] for s in (EP/"script.md").read_text().splitlines() if s.startswith("> ")]
    voice,cues,alignment = synthesize(lines,EP/"output/cache/full-voice",EP/"ep01-transformer.srt")
    duration = math.ceil((alignment["duration"]+1)*FPS)/FPS
    if not 150 <= duration <= 210:
        raise ValueError(f"Voice outside episode length: {duration}")
    return voice,cues,alignment,duration,storyboard(cues)


def build():
    from engine.audio_mix import mix
    from engine.media import write_json
    from engine.qa_verify import check_ledger
    from engine.renderer import render
    voice,cues,alignment,duration,b=prepare()
    ledger=EP/"stroke-ledger.json"
    b.export(ledger)
    check_ledger(ledger,EP/"stroke-check.json")
    effects=[("kenney-interface-back-001",b.edits[0].select,"选中查询卡")]
    effects.extend(("kenney-rpg-book-place1",e.land,f"查询卡对齐第 {j} 个键") for j,e in enumerate(b.edits,1))
    audio,info=mix(EP,voice,duration,"bgm-carefree",effects)
    write_json(EP/"output/cache/full-mix.json",info)
    render(b,cues,audio,EP/"output/ep01-transformer.mp4",duration)
    from episodes.ep01_transformer.full_handoff import finish
    return finish()


if __name__=="__main__":
    build()
