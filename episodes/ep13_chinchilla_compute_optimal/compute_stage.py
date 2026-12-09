"""Native geometry for the five Chinchilla budget views. Counts in plots use billions."""
import json
from math import log10
from pathlib import Path

import numpy as np
from manim import (
    DashedLine, Dot, FadeIn, FadeOut, Line, MathTex, Polygon, Text,
    Transform, UpdateFromAlphaFunc, VGroup, VMobject, DOWN,
)
from academy_ui.theme import (
    AcademicScene, INK, MUTED, QUERY_BLUE as BLUE, KEY_AMBER as AMBER,
    VALUE_GREEN as GREEN, HEAD_PLUM as PLUM, ACCENT_RED as RED, SANS_FONT,
)

ROOT = Path(__file__).parent
BUDGETS = (6e19, 6e20, 3e21)
PAPER = "#F8F5EE"


def math(tex, x, y, color=INK, width=3.85):
    obj = MathTex(tex, color=color, font_size=33)
    if obj.width > width:
        obj.scale_to_fit_width(width)
    return obj.move_to((x, y, 0))


def curve(points, color, width=3):
    return VMobject().set_points_as_corners(points).set_stroke(color, width)


def point(x, y):
    return np.array([x, y, 0.])


def axes(out, xlabel, ylabel):
    out['axes'] = VGroup(Line(point(-1.45,-1.85),point(6,-1.85),color=MUTED),
                         Line(point(-1.45,-1.85),point(-1.45,2.25),color=MUTED),
                         math(xlabel,2.28,-2.46,width=2.6).scale(.88),math(ylabel,-.48,2.58,width=2.6))


def ticks(out, horizontal, vertical):
    marks = VGroup()
    for x, label in horizontal:
        marks.add(Line(point(x,-1.91), point(x,-1.79), color=MUTED),
                  math(label,x,-2.08).scale(.58))
    for y, label in vertical:
        marks.add(Line(point(-1.51,y), point(-1.39,y), color=MUTED),
                  math(label,-1.79,y).scale(.58))
    out['ticks'] = marks


def panel(out, rows):
    group = VGroup(*(math(s,0,0,c) for s,c in rows))
    group.arrange(DOWN,buff=.33).move_to((-4.3,.18,0))
    out['panel'] = group


def line(p,q,color=MUTED):
    return DashedLine(p,q,color=color,stroke_width=1.6,dash_length=.09)


def budget_point(n,d):
    return point(-1.45+7.35*n/320,-1.85+3.98*d/1600)


def area_rectangle(n):
    d = 84000/n
    return Polygon(*(budget_point(a,b) for a,b in [(0,0),(n,0),(n,d),(0,d)]),
                   fill_color=GREEN,fill_opacity=.13,stroke_color=GREEN,stroke_width=2)


def budget_view(out,k,comparison=False):
    axes(out,r"N/10^9",r"D/10^9")
    ticks(out, [(budget_point(n,0)[0],str(n)) for n in (70,140,280)],
          [(budget_point(0,d)[1],str(d)) for d in (300,600,1400)])
    ctag=(r"C_{\rm Gopher}=5.76\times10^{23}",GREEN)
    if comparison:
        rows=[ctag]
        if k>=1:
            rows.append((r"N_{\rm opt}\sim(40\!-\!70)\times10^9",PLUM))
            out['range']=Polygon(*(budget_point(n,d) for n,d in [(40,0),(70,0),(70,1580),(40,1580)]),
                                 stroke_width=0,fill_color=PLUM,fill_opacity=.12)
        if k>=2:
            d=1400 if k>=3 else 0
            p=budget_point(70,d)
            out['selected']=Polygon(*(p+point(x,y) for x,y in [(0,.12),(.12,0),(0,-.12),(-.12,0)]),
                                    color=GREEN,fill_opacity=1)
            rows.append((r"\mathrm{Chinchilla}:\ 70\,\mathrm B"+(r",\ 1.4\,\mathrm T" if k>=3 else ""),GREEN))
            if k>=3:
                out['guide']=line(budget_point(0,d),p,AMBER)
        if k>=4:
            rows.append((r"\mathrm{Gopher}:\ 280\,\mathrm B,\ 300\,\mathrm B",BLUE))
            out['gopher']=Dot(budget_point(280,300),color=BLUE)
            from manim import DashedVMobject
            out['iso']=DashedVMobject(curve([budget_point(n,96000/n) for n in np.linspace(61,317,90)],MUTED,2),num_dashes=44)
        panel(out,rows)
        return
    n=[280,280,280,280,200,140,140,140][k]
    d=84000/n
    rows=[ctag]
    if k>=1:
        rows.append((rf"(N,D)=({n:.0f},{d:.0f})\times10^9",BLUE))
        p=budget_point(n,d)
        out['guide']=VGroup(line(budget_point(n,0),p),line(budget_point(0,d),p))
        out['marker']=Dot(p,color=GREEN)
    if 2<=k<=5:
        out['area']=area_rectangle(n)
        out['area'].set_z_index(-1)
    if k>=2:
        rows.append((r"ND" if k==2 else r"C\approx6ND",INK))
    if k>=3:
        rows.insert(1,(r"6N_{\rm G}D_{\rm G}=5.04\times10^{23}",MUTED))
        out['example']=Text("示例",font=SANS_FONT,font_size=22,color=MUTED).move_to((5.88,2.63,0))
    if k>=4:
        out['iso']=curve([budget_point(a,84000/a) for a in np.linspace(54,317,96)],GREEN)
    if k>=6:
        out['choices']=VGroup(*(Dot(budget_point(a,84000/a),radius=.075,color=PLUM,fill_color=PAPER,stroke_width=2) for a in [70,140,280]))
    if k==7:
        rows[-1]=(r"\arg\min_{\mathrm{FLOPs}(N,D)=C} L(N,D)",PLUM)
    panel(out,rows)


def predicted(c,n):
    d=c/(6*n*1e9)
    return 1.69+406.4/(n*1e9)**.34+410.7/d**.28


def optimum(c):
    return (.34*406.4/(.28*410.7))**(1/.62)*(c/6)**(.28/.62)/1e9


def loss_pt(n,l):
    return point(-1.45+(1+log10(n))*3.67,-1.85+(l-2.15)*4/.95)


def loss_view(out,k,multi):
    out['example']=Text("示例",font=SANS_FONT,font_size=22,color=MUTED).move_to((5.88,2.63,0))
    count=(1 if k==0 else 2 if k<=2 else 3) if multi else 1
    rows=[(r"C= "+s,GREEN) for s in [r"6\times10^{19}",r"6\times10^{20}",r"3\times10^{21}"][:count]]
    if multi and k>=5:
        axes(out,r"\log_{10}(N/10^9)",r"\log_{10}(D/10^9)")
        pts=[]
        ticks(out, [(-.65+6*log10(v/.5),f"{log10(v):.2f}") for v in (.5,1,3)],
              [(-1.48+3.5*log10(v/19),f"{log10(v):.2f}") for v in (20,50,150)])
        for i,c in enumerate(BUDGETS):
            n=optimum(c)
            p=point(-.65+6*log10(n/.5),-1.48+3.5*log10((c/(6*n*1e18))/19))
            pts.append(p)
            out[f'valley{i}']=Dot(p,color=PLUM)
            out[f'iso{i}']=line(p+point(-.5,.292),p+point(.5,-.292))
        if k>=6:
            out['path']=curve(pts,PLUM)
        if k==7:
            out['beyond']=line(pts[-1],point(5.75,2.25),PLUM)
            rows=[(r"\mathrm{Fig.}\ 3",INK),(r"6\times10^{18}\le C\le3\times10^{21}",GREEN),(r"9\ \mathrm{IsoFLOP\ profiles}",PLUM)]
        panel(out,rows)
        return
    if not multi and k<=1:
        axes(out,r"N/10^9",r"D/10^9")
        def loc(n):
            return point(-1.45+4*n,-1.85+.08*10/n)
        out['slice']=curve([loc(n) for n in np.linspace(.21,1.75,80)],GREEN)
        if k==1:
            for i,n in enumerate([.25,.5,1]):
                out[f'case{i}']=Dot(loc(n),color=BLUE)
                rows.append((rf"({n:g},{10/n:g})",BLUE))
        panel(out,rows)
        return
    axes(out,r"\log_{10}(N/10^9)",r"\hat L")
    ticks(out, [(loss_pt(n,2.15)[0],str(int(log10(n)))) for n in (.1,1,10)],
          [(loss_pt(1,l)[1],str(l)) for l in (2.3,2.6,2.9)])
    for i,c in enumerate(BUDGETS[:count]):
        n=optimum(c)
        p=loss_pt(n,predicted(c,n))
        if multi or k>=4:
            bounds=(.1,10) if multi or k>=6 else ((.25,n) if k==4 else (.25,1.))
            ns=np.geomspace(*bounds,90)
            out[f'profile{i}']=curve([loss_pt(v,predicted(c,v)) for v in ns],[BLUE,AMBER,GREEN][i])
        if multi or k>=6:
            out[f'valley{i}']=Dot(p,color=PLUM)
            out[f'foot{i}']=line(loss_pt(n,2.15),p,PLUM)
            if not multi:
                out['tangent']=Line(p+point(-.43,0),p+point(.43,0),color=PLUM)
        if multi and k==4:
            rows[i]=(rf"({n:.2f}, {c/(6*n*1e18):.2f})",PLUM)
    if not multi:
        for i,n in enumerate([.25,.5,1]):
            p=loss_pt(n,predicted(BUDGETS[0],n) if k>=3 else 2.15)
            out[f'case{i}']=Dot(p,color=BLUE,fill_color=PAPER,stroke_width=2)
        rows.append(([
            "", "", r"N/10^9",r"\mathrm{Fig.}\ 3:\ L",r"A/N^\alpha",r"B/D^\beta",
            r"\hat L=E+A/N^\alpha+B/D^\beta",r"\arg\min_N \hat L(N,C/6N)"][k],INK))
    panel(out,rows)


def slopes(out,k):
    rows=[(r"N_{\rm opt}\propto C^a",BLUE),(r"D_{\rm opt}\propto C^b",AMBER)]
    if k>=3:
        rows.append((r"\mathrm{IsoFLOP}:\quad 0.49,\ "+("0.51" if k>=4 else r"\cdot"),PLUM))
    if k>=5:
        rows.append((r"\mathrm{Envelope}:\quad 0.50,\ 0.50",MUTED))
    if k>=6:
        rows.append((r"\mathrm{Parametric}:\quad 0.46,\ 0.54",MUTED))
    if k==7:
        rows=[(r"C/C_0=4",GREEN),(r"4^{0.49}\approx1.97",BLUE),(r"4^{0.51}\approx2.03",AMBER)]
    panel(out,rows)
    for i,(y,a,color,sym) in enumerate([(0.55,.49,BLUE,"N"),(-1.76,.51,AMBER,"D")]):
        p=point(-.95,y)
        q=p+point(5.65,2.72*a)
        end=point(q[0],y)
        out[f'axis{i}']=VGroup(Line(p,end,color=MUTED),Line(p,p+point(0,1.55),color=MUTED),
                                math(rf"\log({sym}/{sym}_0)",.13,y+1.63,color))
        if k>=1:
            out[f'slope{i}']=Line(p,q,color=color)
        if k>=2:
            out[f'rise{i}']=line(end,q,color)
        if k>=5:
            out[f'ref{i}']=line(p,p+point(5.65,1.36))
        if k==6:
            out[f'param{i}']=Line(p,p+point(2.8,2.72*(.46 if i==0 else .54)*2.8/5.65),color=PLUM)
        if k==7:
            out[f'tip{i}']=Dot(q,color=color)
    out['xlabel']=math(r"\log(C/C_0)",4.18,-2.19)


def scores(out,k):
    rows=[(r"\mathrm{MMLU}",INK),(r"57\ \mathrm{tasks}",MUTED),(r"5\mathrm{-shot}",MUTED)]
    if k==7:
        rows=[(r"C_{\rm Gopher}\approx C_{\rm Chinchilla}",GREEN),
              (r"(280\,\mathrm B,300\,\mathrm B)",BLUE),(r"(70\,\mathrm B,1.4\,\mathrm T)",GREEN)]
    panel(out,rows)
    for i,(name,v,c) in enumerate([("Gopher",60,BLUE),("Chinchilla",67.6,GREEN)]):
        y=1.23-i*1.66
        out[f'name{i}']=math(r"\mathrm{"+name+"}",.05,y+.37,c)
        p=point(-.96,y)
        out[f'rail{i}']=Line(p,p+point(6.7,0),color=MUTED,stroke_width=1)
        if k>=6:
            q=p+point(6.7*v/100,0)
            out[f'bar{i}']=Line(p,q,color=c,stroke_width=14)
            out[f'value{i}']=math(rf"{v:.1f}\%",q[0]+.75,y,c)
    if k>=6:
        out['diff']=math(r"+7.6\ \mathrm{pp}",3.5,-1.61,RED)


class BudgetScene(AcademicScene):
    def construct(self):
        cfg=json.loads((ROOT/'episode_config.json').read_text('utf-8'))
        sid=cfg['scenes'][self.chapter-1]['scene_id']
        timing=ROOT/'output/audio/narration_timings.json'
        if timing.exists():
            data=json.loads(timing.read_text('utf-8-sig'))
            scene=next(s for s in data['scenes'] if s['scene_id']==sid)
            beats=scene['beats']
            for beat in beats:
                self.add_sound(str(timing.parent/beat['audio_path']),time_offset=beat['start'])
            duration=scene['scene_duration']
        else:
            beats=[{'start':5*i,'end':5*i+5} for i in range(8)]
            duration=40
        self.add_paper_backdrop()
        self.add_section_header("EP 13",["固定预算","损失谷底","最优轨迹","扩张斜率","预算检验"][self.chapter-1])
        current={}
        for k,b in enumerate(beats):
            self.wait_until(b['start'])
            out={}
            if self.chapter==1:
                budget_view(out,k)
            elif self.chapter in (2,3):
                loss_view(out,k,self.chapter==3)
            elif self.chapter==4:
                slopes(out,k)
            elif k<5:
                budget_view(out,k,True)
            else:
                scores(out,k)
            animations=[]
            for key in list(current):
                if key not in out:
                    animations.append(FadeOut(current.pop(key)))
            for key,obj in out.items():
                if self.chapter==1 and k in (4,5) and key in ('area','guide','marker'):
                    left,right = (280,200) if k==4 else (200,140)
                    def follow(mob,alpha,key=key,left=left,right=right):
                        n=left+(right-left)*alpha
                        d=84000/n
                        p=budget_point(n,d)
                        if key=='area':
                            mob.become(area_rectangle(n)).set_z_index(-1)
                        elif key=='marker':
                            mob.move_to(p)
                        else:
                            mob.become(VGroup(line(budget_point(n,0),p),line(budget_point(0,d),p)))
                    animations.append(UpdateFromAlphaFunc(current[key],follow))
                elif key in current:
                    animations.append(Transform(current[key],obj))
                else:
                    animations.append(FadeIn(obj))
                    current[key]=obj
            self.play(*animations,run_time=max(.06,min(1.2,(b['end']-b['start'])*.6)))
        self.wait_until(duration)
