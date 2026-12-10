"""Vector figures for the GPTQ calibration example."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Circle, DashedLine, Dot, FadeIn, FadeTransform, Line, MathTex, ParametricFunction,
    Rectangle, SurroundingRectangle, Text, VGroup, DOWN, LEFT, RIGHT, UP,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, INK, QUERY_BLUE as BLUE, KEY_AMBER as GOLD,
    VALUE_GREEN as GREEN, ACCENT_RED as RED, HEAD_PLUM as PLUM, RULE_LINE,
    SANS_FONT,
)

ROOT = Path(__file__).parent
EX = json.loads((ROOT / "paper_brief.json").read_text("utf8"))["running_example"]


def math(tex, point, color=INK, width=5.8):
    obj = MathTex(tex, font_size=33, color=color)
    obj.scale(min(1, width / obj.width)).move_to((*point, 0))
    return obj


def matrix(values, x, y, color=INK, mark=None):
    cells = VGroup()
    rows, cols = np.shape(values)
    for i, row in enumerate(values):
        for j, value in enumerate(row):
            pos = x + (j-(cols-1)/2)*1.02, y + ((rows-1)/2-i)*.55
            cell = Rectangle(width=1.02, height=.55, stroke_width=1, color=RULE_LINE)
            cell.move_to((*pos, 0))
            if mark and mark(i, j):
                cell.set_fill(color, opacity=.16).set_stroke(color, width=2)
            label = f"{value:.2f}" if value != int(value) else str(int(value))
            cells.add(cell, math(label, pos, color, .93))
    return cells


def xy(a, b):
    return np.array([-4.15+2*a, -.65+2*b, 0])


def plane(scene, beat, point):
    g = VGroup()
    grid = scene > 0
    for v in ([-1, 0, 1] if grid else [0]):
        g.add(Line(xy(v, -.75), xy(v, 1.55), color=GOLD if grid else INK, stroke_width=1))
    for v in ([-0., 1] if grid else [0]):
        g.add(Line(xy(-1, v), xy(1.55, v), color=GOLD if grid else INK, stroke_width=1))
    g.add(math("a", (-.85,-.7)), math("b",(-4.15,2.65)))
    if grid:
        for a in [-1,0,1]:
            for b in [0,1]:
                g.add(Dot(xy(a,b), radius=.035, color=GOLD))
    if grid or beat >= 6:
        for level in [.08,.16,.32]:
            r = np.sqrt(level)
            g.add(ParametricFunction(
                lambda t: xy(.4+r*np.cos(t), .4+r*(np.sin(t)-np.cos(t))),
                t_range=[0,2*np.pi], color=PLUM, stroke_width=2))
    g.add(Dot(xy(.4,.4), color=BLUE))
    if scene == 2 or (scene == 1 and beat >= 7):
        g.add(Line(xy(0,-.75),xy(0,1.55),color=GOLD,stroke_width=3))
    if point != (.4,.4):
        g.add(DashedLine(xy(.4,.4),xy(point[0],.4),color=GOLD))
        if point[1] != .4:
            g.add(Line(xy(point[0],.4),xy(*point),color=GREEN))
        g.add(Dot(xy(*point),color=GREEN if scene==2 else GOLD))
    return g


def needles(values, x, y, color, scale=1):
    nodes = VGroup()
    for j,v in enumerate(values):
        p=np.array([x+j*.85,y,0])
        end=p+[0,scale*v,0]
        nodes.add(Line(p+[-.25,0,0],p+[.25,0,0],color=RULE_LINE))
        if abs(v)>1e-8:
            nodes.add(Line(p,end,color=color,stroke_width=4))
        nodes.add(Dot(end,radius=.055,color=color))
    return nodes


NOTES = [
    [r"w=(0.40,0.40,0.40)",r"(a,b)=(0.40,0.40)",r"X\in\mathbb R^{3\times3}",
     r"y=wX",r"\hat y=(0.60,0.60,0.40)",r"L=0.04+0.04=0.08",
     r"L=\Delta a^2+(\Delta a+\Delta b)^2",r"L(w)=0"],
    [r"\mathcal G=\{-1,0,1,2\}",r"(a,b)\in\mathcal G^2",r"0.40<0.60",
     r"(0.40,0.40)\to(0,0.40)",r"\hat y=(0.40,0.40,0.40)",
     r"\hat y-y=(-0.40,-0.40,0)",r"L=0.16+0.16=0.32",r"a=0"],
    [r"b=0.60",r"X_{21}=0",r"\hat y_2=y_2=0.80",r"L(0,1)=0.20",
     r"L(0,0.80)=0.16",r"H_F=2X_F X_F^\top",r"H_F^{-1}[:,1]/[H_F^{-1}]_{11}=(1,-1)^\top",
     r"\delta=(-0.40,+0.40)"],
    [r"W\in\mathbb R^{2\times3}",r"H=2XX^\top",r"U^\top U=H^{-1}",r"B=128\quad (B_{\rm ex}=2)",
     r"e_j=(w_j-q_j)/U_{jj}",r"w_{:,2}\gets w_{:,2}-e_1 U_{12}",
     r"W_{:,3}\gets W_{:,3}-E U_{1:2,3}",r"Q\in\mathcal G^{2\times3}"],
    [r"Q_{\rm RTN}\quad Q_{\rm GPTQ}",r"R=(Q-W)X",r"R_{ij}=\hat y_{ij}-y_{ij}",
     r"R_{13}:\ -0.40,\ +0.60",r"\Vert R\Vert_F^2:\ 1.64,\ 0.64",
     r"\mathrm{PPL}=\exp(-\overline{\log p})",r"\mathrm{OPT\!-\!175B}\quad\mathrm{WikiText2}",
     r"8.37-8.34=0.03\quad 10.54-8.34=2.20"],
]


def frame(s,k):
    w,x=np.array(EX["W"]),np.array(EX["X"])
    g=VGroup()
    if s<3:
        point=(.4,.4)
        if s==0 and 4<=k<=6:
            point=(.2,.4)
        if s==1 and k>=3:
            point=(0,.4)
        if s==2:
            point=(0,[.6,.6,.8,1,.8,.8,.8,.8][k])
        if s==0 and k==0:
            g.add(matrix(w,-3.4,.4,BLUE,lambda i,j:i==0 and j<2))
        else:
            g.add(plane(s,k,point))
        if s==2 and k>=5:
            h=2*x[:2]@x[:2].T
            g.add(matrix(h if k==5 else np.linalg.inv(h),3,.5,PLUM,lambda i,j:j==0))
        elif (s==0 and k<=2) or (s==2 and k in (1,2)):
            g.add(matrix(x,3,.5,BLUE,lambda i,j:s==2 and i==1 and j==k-1))
        else:
            y=w[0]@x
            current=np.array([*point,.4])@x
            g.add(needles(y,1.7,.0,BLUE,1.8),needles(current,1.94,.0,GREEN,1.8))
            g.add(math(r"y,\ \hat y",(3,2.24)))
    elif s==3:
        work=w.copy()
        if k>=4: work[:,0]=0
        if k>=5: work[:,1]=[1,0]
        if k>=6: work[:,2]=[.6,-.3]
        if k==7: work=np.array(EX["Q"])
        g.add(matrix(work,-3.4,.5,BLUE,lambda i,j:j<2 if k<=5 else j==2))
        right=[x,EX["H"],EX["U"],EX["U"],[[.4],[-.2]],[[.8],[0]],
               EX["blocks"][0]["E"],EX["Q"]][k]
        g.add(matrix(right,3,.5,PLUM,lambda i,j: k in [2,3] and j>=i))
        g.add(math(["X","H","U","U","e_1",r"w_{:,2}", "E","Q"][k],(3,1.85)))
    elif k<5:
        for i,(key,col,mid) in enumerate([("RTN",RED,-3.4),("GPTQ",GREEN,3.1)]):
            g.add(math(r"\mathrm{"+key+"}",(mid,2.0),col))
            if k<2:
                g.add(matrix(EX["RTN" if i==0 else "Q"],mid,.55,col))
            else:
                for r,values in enumerate(EX[key+"_residual"]):
                    g.add(needles(values,mid-.85,1.05-1.6*r,col,1.15))
                if k==3:
                    g.add(Circle(radius=.15,color=GOLD).move_to(
                        [mid+.85,1.05+1.15*EX[key+"_residual"][0][2],0]))
    else:
        for i,(label,v,col) in enumerate([("FP16",8.34,BLUE),("GPTQ",8.37,GREEN),("RTN",10.54,RED)]):
            y=1.65-i*1.05
            g.add(math(r"\mathrm{"+label+"}",(-5.5,y),col))
            g.add(Line((-4,y,0),(5.5,y,0),color=RULE_LINE))
            px=-4+3.4*(v-8)
            g.add(Dot((px,y,0),color=col),math(str(v),(px+.65,y+.22),col))
    if s == 1 and k == 2:
        for left, right, label in [(0,.4,"0.40"),(.4,1,"0.60")]:
            g.add(Line(xy(left,-.40),xy(right,-.40),color=GOLD,stroke_width=4),
                  math(label,(xy((left+right)/2,0)[0],-1.76),GOLD,.73))
    if s in (0,1,2) and ((s==0 and 4<=k<=6) or (s==1 and 3<=k<=6) or (s==2 and k in (0,3,4))):
        delta=(np.array([*point,.4])-w[0])@x
        for j,diff in enumerate(delta):
            xpos=1.94+j*.85
            if abs(diff)>1e-8:
                g.add(Line((xpos,1.8*current[j],0),(xpos,1.8*y[j],0),
                           color=RED,stroke_width=2))
            g.add(math(f"{diff:+.2f}" if abs(diff)>1e-8 else "0",
                       (xpos,-.53),RED,.76))
    if s==3 and k==6:
        g.add(math(r"\binom{0.40}{-0.20}-E\binom{-0.50}{0}=\binom{0.60}{-0.30}",
                   (0,-.91),PLUM,9))
    if s==4 and k==1:
        g.add(math(r"X\longrightarrow QX-WX", (0,-.85),BLUE))
    if s==4 and k==7:
        p= -4+3.4*(8.34-8)
        g.add(DashedLine((p,1.65,0),(p,-.70,0),color=BLUE))
        for value, ypos in [(8.37,.60),(10.54,-.45)]:
            g.add(Line((p,ypos,0),(-4+3.4*(value-8),ypos,0),color=GOLD,stroke_width=4))
    return VGroup(g,math(NOTES[s][k],(2.9,-1.85) if s<4 else (0,-1.95),
                         width=6 if s<4 else 11))


class QuantizationScene(AcademicScene):
    def construct(self):
        s=self.chapter
        config=json.loads((ROOT/"episode_config.json").read_text("utf8"))
        scene_id=config["scenes"][s]["scene_id"]
        folder=ROOT/"output"/"audio"
        timings=json.loads((folder/"narration_timings.json").read_text("utf-8-sig"))
        timing=next(sc for sc in timings["scenes"] if sc["scene_id"]==scene_id)
        grid=self.add_paper_backdrop(show_grid=True)
        for ln in grid:
            if ln.get_top()[1]<-2.90:
                ln.set_stroke(opacity=0)
            elif ln.get_bottom()[1]<-2.90:
                start=ln.get_start()
                start[1]=-2.90
                ln.put_start_and_end_on(start,ln.get_end())
        self.add_section_header("EP 24",["层输出","锁列","切点","列块","残差"][s])
        badge=make_paper_badge("Frantar et al. · GPTQ").shift(LEFT*.25+UP*.10)
        tag=Text("示例",font=SANS_FONT,font_size=19,color=GOLD).move_to((-5.95,2.78,0))
        self.add(badge,tag)
        previous=None
        for k,beat in enumerate(timing["beats"]):
            self.add_sound(str(folder/beat["audio_path"]),time_offset=max(0,beat["start"]-self.time))
            if self.time<beat["start"]:
                self.wait_until(beat["start"])
            if s==4 and k==5:
                self.remove(tag)
                self.add(math(r"\mathrm{Table\ 3}",(-5.65,2.72)))
            target=frame(s,k)
            if previous is None:
                animation=FadeIn(target)
            else:
                animation=FadeTransform(previous,target)
            self.play(animation,run_time=min(.65,.42*(beat["end"]-beat["start"])))
            previous=target
        self.wait_until(timing["scene_duration"])
