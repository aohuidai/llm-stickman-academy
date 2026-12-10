"""Vector plates for the five stages of the same Figure 8 prompt."""
import json
from pathlib import Path
import numpy as np
from manim import (Axes, Arrow, Dot, FadeTransform, LEFT, Line, MathTex, Rectangle,
                   SurroundingRectangle, Text, UP, VGroup, FadeIn, ORIGIN, RIGHT)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (AcademicScene, INK, MUTED, QUERY_BLUE as BLUE,
    KEY_AMBER as AMBER, VALUE_GREEN as GREEN, HEAD_PLUM as PLUM, ACCENT_RED as RED,
    RULE_LINE, SANS_FONT)

ROOT = Path(__file__).parent
BRIEF = json.loads((ROOT / "paper_brief.json").read_text("utf8"))
E = BRIEF["example"]


def place(obj, x, y, width):
    if obj.width > width:
        obj.scale_to_fit_width(width)
    return obj.move_to((x, y, 0))


def label(s, x, y, width=5.6, color=INK):
    return place(Text(s, font=SANS_FONT, font_size=25, color=color), x, y, width)


def math(s, x, y, width=5.6, color=INK):
    return place(MathTex(s, font_size=34, color=color), x, y, width)


def line(x, y, u, v, color=RULE_LINE):
    return Line((x,y,0), (u,v,0), color=color, stroke_width=2)


def bar(x, y, value, scale, color, width=.45):
    h = value * scale
    return Rectangle(width=width, height=max(abs(h),.018), color=color,
                     fill_opacity=.65, stroke_width=1).move_to((x,y+h/2,0))


def box(obj, color):
    return VGroup(SurroundingRectangle(obj, buff=.09, color=color, stroke_width=1.5), obj)


def token_box(word, x, y, width, color):
    obj = label(word.strip(), x, y, width)
    w = max(obj.width + .22, .62)
    h = max(obj.height + .18, .48)
    frame = Rectangle(width=w, height=h, color=color, stroke_width=1.5).move_to((x, y, 0))
    return VGroup(frame, obj.move_to(frame))


def code_panel(with_question=True):
    g = VGroup()
    if with_question:
        g.add(label("What is the purpose of the list C\nin the code below?",-3.4,1.72,color=BLUE))
    for i,s in enumerate(["C[0] = 1;", "C[j] += C[j - 1];", "return C[r]"]):
        g.add(label(s,-3.4,.75-.65*i))
    return g


def targets(k):
    g = code_panel(k>0)
    if k<2:
        for i, row in enumerate([[1],[1,1],[1,2,1]]):
            for j,v in enumerate(row):
                x,y=3.25+(j-i/2)*1.1,1.6-i*.95
                if i<2:
                    for dx in [-.55,.55]:
                        g.add(line(x,y-.2,x+dx,y-.72))
                g.add(math(str(v),x,y,color=PLUM))
    elif k==2:
        g.add(box(label(E["candidates"]["A"],3.3,.5),GREEN))
    else:
        for i,word in enumerate(E["tokens"]):
            x=1.05+2.08*i
            g.add(token_box(word,x,1.55,1.78,BLUE if i<=k-4 else MUTED))
            if i<=k-4:
                p=E["p_SFT"][i]
                g.add(bar(x,-.98,p,2.1,BLUE),math(f"{p:.2f}",x,-1.30))
        if k>=6:
            f=r"-\frac13\sum_t\log\pi(y_t\mid x,y_{<t})"
            g.add(math(f+(r"\approx0.54" if k==7 else ""),3.15,-2.09))
    return g


def triangle(k, losses=False):
    g=VGroup()
    for i,a in enumerate("ABCD"):
        g.add(math(a,.56,1.36-.67*i),math(a,1.5+i*1.23,2.02))
        for j,b in enumerate("ABCD"):
            x,y=1.5+1.23*j,1.36-.67*i
            g.add(Rectangle(width=1.22,height=.66,color=RULE_LINE,stroke_width=1).move_to((x,y,0)))
            if j>i and (k!=5 or i==0):
                pair=next(p for p in E["pairs"] if p["pair"]==a+b)
                g.add(math(pair["loss"] if losses else a+r"\to "+b,x,y,1,color=GREEN))
    return g


def ranking(k):
    g=code_panel() if k<5 else VGroup(math(r"x\longrightarrow\binom42=6",-3.3,.4,color=BLUE))
    if k>=5:
        return g.add(triangle(k),math(r"\{(y_w,y_l)\}_x" if k==7 else r"w\to l",3.25,-1.64))
    for i,a in enumerate("ABCD" if k>=4 else "DBAC"):
        y=1.77-i*.9
        obj=label(a+"   "+E["candidates"][a],3.5,y,4.6,
                  RED if k==3 and a=="C" else GREEN if k>=2 and a in "AB" else MUTED)
        g.add(box(obj if k else math(r"\phantom{ABC}"+a,3.5,y),RULE_LINE))
    g.add(math(r"\pi^{\rm SFT}\to",-.45,.45,1.2,color=BLUE))
    return g


def reward(k):
    base_y = .05
    scale = .84
    g=VGroup(line(-6,base_y,-.65,base_y))
    for i,a in enumerate("ABCD"):
        v=(1 if k<4 else 2) if i==0 else E["scores"][i]
        x=-5.45+i*1.37
        g.add(bar(x,base_y,v,scale,GREEN if i<2 else MUTED),
              math(a,x,-1.60),math(str(v),x,base_y+scale*v+(.24 if v>=0 else -.24)))
    if k==7:
        return g.add(triangle(k,True),math(r"\overline{\ell}\approx0.21",3.3,-1.78))
    if k<3:
        return g.add(math([r"r_\theta(x,y)\in\mathbb R",r"r_A,\ r_B",r"\Delta=r_A-r_B=0"][k],3.2,.45))
    ax=Axes(x_range=[-3,3,1],y_range=[0,1,.5],x_length=5,y_length=2.4,
            tips=False,axis_config={"color":MUTED}).move_to((3.23,.55,0))
    f=lambda x:1/(1+np.exp(-x))
    delta=int(k>=4)
    g.add(ax,ax.plot(f,color=PLUM),Dot(ax.c2p(delta,f(delta)),color=GREEN),
          Line(ax.c2p(delta,0),ax.c2p(delta,f(delta)),color=AMBER),
          math(r"P=\sigma(\Delta)"+(r"\approx0.73" if k>=4 else "=0.50"),3.2,2.18))
    if k==6:
        g.add(math(r"-\log P:\quad0.69\to0.31",3.2,-1.60))
    if k>=4:
        g.add(Dot(ax.c2p(0,.5),radius=.055,color=MUTED),
              Line(ax.c2p(0,f(delta)),ax.c2p(delta,f(delta)),color=AMBER,stroke_width=1))
    return g


def rollout(k):
    g=VGroup(math(r"x\to\pi_{\rm old}\to y_A",-3.35,1.3,color=BLUE))
    if k:
        g.add(math(r"r_A=2",-3.35,.18,color=GREEN))
    for i,word in enumerate(E["tokens"]):
        x=1.1+2.05*i
        g.add(token_box(word,x,1.75,1.75,BLUE))
        if 2<=k<=3:
            for j,values in enumerate([E["p_SFT"],E["p_old"]][:k-1]):
                y=-.8+j*1.12
                g.add(bar(x-.38,y,values[i],.85,[AMBER,BLUE][j]),
                      math(f"{values[i]:.2f}",x+.34,y+.28,.95))
        if k>=4:
            v=float(E["sampled_log_ratios"][i] if k<6 else E["step_rewards"][i])
            g.add(line(x-.58,0,x+.58,0),bar(x,0,v,2.7 if k<6 else .57,PLUM if k<6 else GREEN),
                  math(f"{v:.2f}",x,-1.1))
    f=[r"\pi_{\rm old}",r"y_A",r"\pi_{\rm ref}=\pi^{\rm SFT}",
       r"q_t=\pi_{\rm old}/\pi_{\rm ref}",r"d_t=\log q_t",
       r"\mathbb E_{\pi_{\rm old}}[\sum_t d_t]=D_{\rm KL}(\pi_{\rm old}\Vert\pi_{\rm ref})",
       r"R_t=-0.20d_t+\mathbf1_{t=3}r_A",r"G=\sum_t R_t\approx2.01"][k]
    return g.add(math(f,1,-2.04,9))


def update(k):
    if k==7:
        g=VGroup()
        for i,(name,v,err) in enumerate([("GPT-3",.85,.03),("GPT-3 (prompted)",.71,.04)]):
            y=1-i*1.45
            g.add(label(name,-3.3,y),line(.45,y,6.10,y))
            loc=lambda z:.45+5.65*z
            g.add(line(loc(v-err),y,loc(v+err),y,GREEN),Dot((loc(v),y,0),color=GREEN),
                  math(rf"({round(100*v)}\pm{round(100*err)})\%",3.25,y+.43))
            for sign in [-1,1]:
                x=loc(v+sign*err)
                g.add(line(x,y-.12,x,y+.12,GREEN))
        return g.add(math(r"\mathrm{InstructGPT}\quad175\mathrm B",0,-1.85))
    if k==5:
        return VGroup(math(r"x\to\pi_{\rm new}\to",-.9,.45,color=BLUE),
                      *[Rectangle(width=.65,height=.48,color=RULE_LINE).move_to(
                          (1.35+.85*i,.45,0)) for i in range(3)])
    if k==6:
        g=VGroup(box(math(r"x_{\rm test}",-4.6,.45),BLUE),
                 box(math(r"y_w",4.6,.45),GREEN))
        for y,tag in [(1.48,"a"),(-.58,"b")]:
            g.add(line(-3.8,.45,-.75,y,BLUE),box(math("y_"+tag,0,y),MUTED),
                  line(.75,y,3.9,.45,GREEN))
        return g
    row=E["slider"][max(0,k-2)]
    g=VGroup(label("Stores",-3.35,1.72,color=BLUE),
             math(r"G-V=1.00",-3.35,.93,color=PLUM))
    if k:
        g.add(math(rf"\rho=\frac{{{row['new']:.2f}}}{{0.60}}={row['ratio']}",-3.35,-.48))
    if k>=2:
        ax=Axes(x_range=[.5,1.5,.1],y_range=[.5,1.5,.1],x_length=4.8,y_length=2.8,
                tips=False,axis_config={"color":MUTED}).move_to((3.3,.31,0))
        rho=float(row["ratio"])
        g.add(ax,Line(ax.c2p(.5,.5),ax.c2p(1.5,1.5),color=RULE_LINE),
              Line(ax.c2p(.5,.5),ax.c2p(1.2,1.2),color=PLUM),
              Line(ax.c2p(1.2,1.2),ax.c2p(1.5,1.2),color=PLUM),
              Dot(ax.c2p(rho,min(rho,1.2)),color=GREEN))
        for bound in [.8,1.2]:
            g.add(Line(ax.c2p(bound,.5),ax.c2p(bound,1.45),color=AMBER,stroke_width=1))
        g.add(math(r"L=\min(\rho A,\operatorname{clip}(\rho,0.80,1.20)A)",2,-2.02,8))
    return g


class PreferenceScene(AcademicScene):
    def construct(self):
        config=json.loads((ROOT/"episode_config.json").read_text("utf8"))
        sid=config["scenes"][self.chapter]["scene_id"]
        audio=ROOT/"output"/"audio"
        path=audio/"narration_timings.json"
        timing=next(s for s in json.loads(path.read_text("utf-8-sig"))["scenes"]
                    if s["scene_id"]==sid) if path.exists() else None
        grid=self.add_paper_backdrop(show_grid=True)
        for ln in grid:
            if ln.get_top()[1]<-2.90:
                ln.set_stroke(opacity=0)
            elif ln.get_bottom()[1]<-2.90:
                start=ln.get_start()
                start[1]=-2.90
                ln.put_start_and_end_on(start,ln.get_end())
        self.add_section_header("EP 25",["示范词元","偏好排序","奖励分差","采样回报","裁剪更新"][self.chapter])
        badge=make_paper_badge("Ouyang et al., 2022 · InstructGPT").shift(LEFT*.25+UP*.10)
        tag=label("示例",-5.95,2.78,color=AMBER)
        self.add(badge,tag)
        prev=None
        for k in range(8):
            beat=timing["beats"][k] if timing else None
            start=beat["start"] if beat else k*5
            if start>self.time:
                self.wait_until(start)
            if beat:
                self.add_sound(str(audio/beat["audio_path"]))
            if self.chapter==4 and k>=6:
                self.remove(tag)
            frame=[targets,ranking,reward,rollout,update][self.chapter](k)
            anim=FadeTransform(prev,frame) if prev is not None else FadeIn(frame)
            self.play(anim,run_time=min(.65,.40*(beat["end"]-start)) if beat else .65)
            prev=frame
        self.wait_until(timing["scene_duration"] if timing else 40)
