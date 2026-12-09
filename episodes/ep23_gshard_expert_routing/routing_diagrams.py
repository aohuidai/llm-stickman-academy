"""Vector diagrams for the group-local routing example."""
import json
from pathlib import Path

from manim import Arrow, Circle, DOWN, FadeIn, FadeTransform, LEFT, Line, MathTex, Rectangle, RIGHT, UP, VGroup
from academy_ui.components import make_paper_badge
from academy_ui.theme import AcademicScene, ACCENT_RED, HEAD_PLUM, INK, KEY_AMBER, QUERY_BLUE, RULE_LINE, VALUE_GREEN

ROOT = Path(__file__).resolve().parent
EXAMPLE = json.loads((ROOT / "paper_brief.json").read_text("utf8"))["example"]
BASE = EXAMPLE["baseline"]
LETTERS = "ABCD"


def math(tex, color=INK):
    return MathTex(tex, color=color, font_size=32)


def block(rows, colors=None):
    table = VGroup()
    for i, row in enumerate(rows):
        cells = VGroup()
        for j, val in enumerate(row):
            color = (colors or {}).get((i, j), RULE_LINE)
            box = Rectangle(width=.92, height=.51, color=color, stroke_width=2,
                            fill_color=color, fill_opacity=.09)
            cell = VGroup(box)
            if val != "":
                cell.add(math(str(val)).scale(.78))
            cells.add(cell)
        table.add(cells.arrange(RIGHT, buff=.025))
    return table.arrange(DOWN, buff=.035)


def group(*items):
    return VGroup(*items).arrange(DOWN, buff=.20)


def arrow(x1, y1, x2, y2, color):
    return Arrow((x1,y1,0), (x2,y2,0), buff=.05, stroke_width=3,
                 max_tip_length_to_length_ratio=.12, color=color)


def panels(left, right, tex):
    for obj, x in ((left,-3.3),(right,3.3)):
        obj.scale(min(1,5.8/max(obj.width,.01),3.85/max(obj.height,.01))).move_to((x,.38,0))
    caption = math(tex).move_to((0,-2.12,0))
    return VGroup(left,right,caption)


def gate_table(rows, step):
    colors = {}
    for i,row in enumerate(rows):
        order = sorted(range(4), key=row.__getitem__, reverse=True)
        if i == 0 or step >= 7:
            for j,c in zip(order,[QUERY_BLUE,KEY_AMBER]):
                if step >= 4:
                    colors[i+1,j+1] = c
    return block([["",*LETTERS]]+[[f"x_{i+1}",*[f"{a/100:.2f}" for a in r]] for i,r in enumerate(rows)],colors)


def strips(values):
    pieces=VGroup()
    for v,c in zip(values,[QUERY_BLUE,KEY_AMBER,VALUE_GREEN,HEAD_PLUM]):
        rect=Rectangle(width=4*v,height=.72,color=c,fill_color=c,fill_opacity=.22)
        pieces.add(VGroup(rect,math(f"{v:.2f}").scale(min(.74,4*v))))
    return pieces.arrange(RIGHT,buff=0)


def gates(i):
    rows=BASE["gates"]
    left=block([[f"x_{j}"] for j in range(1,5)]) if i<2 else gate_table(rows,i)
    if i<2:
        right=block([list(LETTERS)])
    elif i<5:
        right=strips([.48,.32,.12,.08])
    elif i<7:
        right=strips([.6,.4])
    else:
        right=block([["1","A","B"],["2","B","A"],["3","C","D"],["4","A","C"]])
    return panels(left,right,[r"G=2",r"S=4",r"g=\mathrm{softmax}(Xw_g)",r"\sum_e g_{1,e}=1",r"\mathrm{top}_2(g_1)=(A,B)",r"0.48/0.80,\quad0.32/0.80",r"(0.60,0.40)",r"S\times E=4\times4"][i])


def slot_table(slots):
    return block([["",0,1]]+[[e,*[f"x_{v}" if v else "" for v in row]] for e,row in zip(LETTERS,slots)],
                 {(i+1,j+1):VALUE_GREEN for i,row in enumerate(slots) for j,v in enumerate(row) if v})


def slots(i):
    state=[[None,None] for _ in LETTERS] if i==0 else [[1,4],[2,None],[3,None],[None,None]]
    if i>=4: state[1][1]=1
    if i==7: state[2][1]=4
    left=gate_table(BASE["gates"],7)
    captions=[r"C=2S/E=2",r"(A,B,C,A)",r"(2,1,1,0)",r"u<2g_2",r"0.20<0.80",r"c_A=2\ge C",r"0.80>0.50",r"0.40<0.80\qquad6/8"]
    right=slot_table(state)
    if i in (3,4,6,7):
        threshold=.5 if i==6 else .8
        u=.8 if i==6 else (.4 if i==7 else .2)
        axis=Line(LEFT*1.8,RIGHT*1.8,color=RULE_LINE)
        band=Line(LEFT*1.8,RIGHT*(-1.8+3.6*threshold),color=KEY_AMBER,stroke_width=7)
        point=Circle(radius=.075,color=ACCENT_RED if i==6 else HEAD_PLUM,fill_opacity=1).shift(RIGHT*(-1.8+3.6*u))
        right=group(right,VGroup(axis,band,point))
    return panels(left,right,captions[i])


def exchange(back=False):
    result=VGroup()
    for x, labels in [(-1.9,['G_0','G_1']),(1.9,['A,C','B,D'])]:
        for y,label in zip([.85,-.85],labels):
            result.add(VGroup(Rectangle(width=1.25,height=.65,color=RULE_LINE),math(label)).move_to((x,y,0)))
    for y in [.85,-.85]:
        for z in [.85,-.85]:
            pts=(-1.25,y,1.25,z) if not back else (1.25,z,-1.25,y)
            result.add(arrow(*pts,HEAD_PLUM if y!=z else RULE_LINE))
    return result


def dispatch(i):
    slots=slot_table(BASE["slots"])
    left=group(math("G_0"),block([[int(j==k) for k in range(4)] for j in range(4)])) if i<4 else group(math("G_0, G_1"),slots.copy())
    right=slots if i<2 else group(*[math(e+r":\quad"+r",\;".join(f"x_{s}" if s else r"\mathbf{0}" for s in row)) for e,row in zip(LETTERS,BASE["slots"])])
    if i>=5:right=exchange()
    return panels(left,right,[r"X\in\mathbb R^{G\times S\times M}",r"x_1=(1,0,0,0)",r"X_B=[x_2;x_1]",r"C\times M=2\times4",r"X_0=X_1=I_4",r"D_0:(A,C)\qquad D_1:(B,D)",r"\mathrm{AllToAll}_{G\to E}",r"E\times G\times C\times M=4\times2\times2\times4"][i])


def combine(i):
    left=exchange(back=True) if i>=4 else group(math(r"A:\quad I\to I"),math(r"B:\quad I\to 2I"))
    right=group(math(r"wi_e\,x"),math(r"\downarrow\ \mathrm{ReLU}"),math(r"wo_e\,h"))
    if i==1:
        right=VGroup(Line((-2,0,0),(2,0,0),color=RULE_LINE),Line((0,-1,0),(0,2,0),color=RULE_LINE),Line((-2,0,0),(0,0,0),color=VALUE_GREEN),Line((0,0,0),(1.7,1.7,0),color=VALUE_GREEN))
    if i>=2:
        right=block([["A_0",1,0,0,0],["B_1",1 if i==2 else 2,0,0,0]])
    if 5<=i<=6:right=group(right,math(r"\searrow\quad\swarrow",HEAD_PLUM),math(r"y_1"))
    if i==7:right=group(block([["B_0",0,2,0,0]]),math(r"\downarrow\ 5/8",HEAD_PLUM),block([["y_2",0,"1.25",0,0]]))
    return panels(left,right,[r"wo_e\,\mathrm{ReLU}(wi_e x)",r"h=\max(0,wi_e x)",r"x_{0,1}=(1,0,0,0)",r"A(x_1)=x_1,\quad B(x_1)=2x_1",r"\mathrm{AllToAll}_{E\to G}",r"(A,0),(B,1)\to y_1",r"0.60\cdot1+0.40\cdot2=1.40",r"(5/8)\cdot2=1.25"][i])


def bars(vals,color,tag):
    columns=VGroup()
    for e,v in zip(LETTERS,vals):
        h=max(.018,v*2.1)
        bar=Rectangle(width=.52,height=h,color=color,fill_color=color,fill_opacity=.35).move_to((0,h/2,0))
        columns.add(VGroup(bar,math(e).scale(.7).move_to((0,-.24,0))))
    columns.arrange(RIGHT,buff=.24,aligned_edge=DOWN)
    return group(math(tag),columns)


def balance(i):
    bias=EXAMPLE["biased"]
    left=gate_table((BASE if i==0 else bias)["gates"],7)
    right=slot_table((BASE if i==0 else bias)["slots"])
    if 3<=i<=6:
        left=bars([1,0,0,0],QUERY_BLUE,r"c_e/S")
        right=bars([.6,.2,.12,.08],KEY_AMBER,r"m_e")
        if i>=4:left=bars([.6,0,0,0],VALUE_GREEN,r"(c_e/S)m_e")
    if i==7:left=slot_table(BASE["slots"])
    return panels(left,right,[r"\ell_{aux}=49/640",r"g_{s,A}=0.60",r"c_A=4,\quad C=2",r"m_e=S^{-1}\sum_s g_{s,e}",r"\ell_{aux}=E^{-1}\sum_e(c_e/S)m_e",r"49/640\ \longrightarrow\ 0.60/4=0.15",r"\partial\ell_{aux}/\partial m_A=1/4",r"6/8\ \longrightarrow\ 4/8"][i])


SCENE_TITLES = ("候选分布", "容量与次选抽样", "从组到专家", "带权返回", "负载均衡损失")


class RoutingScene(AcademicScene):
    def construct(self):
        config=json.loads((ROOT/"episode_config.json").read_text("utf8"))
        idx=next(i for i,s in enumerate(config["scenes"]) if s["class_name"]==type(self).__name__)
        sid=config["scenes"][idx]["scene_id"]
        audio_dir=ROOT/"output"/"audio"
        timings=json.loads((audio_dir/"narration_timings.json").read_text("utf-8-sig"))
        timing=next(s for s in timings["scenes"] if s["scene_id"]==sid)
        for beat in timing["beats"]:
            self.add_sound(str(audio_dir/beat["audio_path"]), time_offset=beat["start"])
        grid=self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1]<-2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1]<-2.90:
                start=line.get_start()
                start[1]=-2.90
                line.put_start_and_end_on(start,line.get_end())
        self.add_section_header("EP 23 / GShard", SCENE_TITLES[idx])
        badge=make_paper_badge("Lepikhin et al., 2020 · Alg. 1").shift(LEFT*.25+UP*.13)
        self.add(badge)
        draw=(gates,slots,dispatch,combine,balance)[idx]
        figure=None
        for i,beat in enumerate(timing["beats"]):
            if self.time<beat["start"]: self.wait_until(beat["start"])
            target=draw(i)
            self.play(FadeIn(target) if figure is None else FadeTransform(figure,target),
                      run_time=min(.65,(beat["end"]-beat["start"])*.38))
            figure=target
        self.wait_until(timing["scene_duration"])
