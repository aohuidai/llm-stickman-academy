"""Footnote 4: independent products, score scale and softmax sensitivity."""
import json
from pathlib import Path

import numpy as np
from manim import *
from academy_ui.theme import *
from academy_ui.components import make_formula_card, make_heatmap_matrix, make_paper_badge

WORDS = ("Law", "never", "perfect", "but", "its")
QK_T = np.array([[2, 0, 2, -.5, 2], [0, 1, 2, -1, 1], [-2, 2, 2, -1.5, 0],
                 [2, -2, -2, 1.5, 0], [4, -2, 0, 1, 2]])
S = np.array([2., -1., 0., .5, 1.])


def softmax(z):
    weights = np.exp(z - np.max(z))
    return weights / weights.sum()


def label(value, size=23, color=INK):
    return Text(value, font=SANS_FONT, font_size=size, color=color)


def at(mob, x, y):
    return mob.move_to([x, y, 0])


def math(value, size=34, color=INK):
    return MathTex(value, font_size=size, color=color)


def axis(x_range, y_range, width, height, x, y):
    return at(Axes(x_range=x_range, y_range=y_range, x_length=width, y_length=height,
                   tips=False, axis_config=dict(color=MUTED, stroke_width=1.4,
                                                 tick_size=.045)), x, y)


class Scene03SqrtDk(AcademicScene):
    def construct(self):
        audio = Path(__file__).parent / "output/audio"
        timings = json.loads((audio / "narration_timings.json").read_text(encoding="utf8"))
        timing = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_sqrt_dk")
        beats = {b["beat_id"]: b for b in timing["beats"]}
        scene_duration = timing["scene_duration"]

        def beat(number):
            start = beats[f"3.{number:02}"]["start"]
            if start - self.time >= 1 / config.frame_rate:
                self.wait_until(start)

        self.add_paper_backdrop(show_grid=True)
        header = self.add_section_header("EP 01 / FOOTNOTE 4", "缩放因子 √dₖ 的统计本质")
        # Pango's Chinese serif face lacks the Unicode subscript k on this host.
        heading = header[0][1]
        title_runs = VGroup(Text("缩放因子", font=SERIF_FONT, font_size=24, color=INK),
                            math(r"\sqrt{d_k}", 29),
                            Text("的统计本质", font=SERIF_FONT, font_size=24, color=INK))
        title_runs.arrange(RIGHT, buff=.09).move_to(heading, aligned_edge=LEFT)
        header[0].remove(heading).add(title_runs)
        self.add(make_paper_badge("Vaswani et al., 2017 · § 3.2.1 Footnote 4").shift(LEFT*.17+UP*.03))
        self.add_sound(str(audio / timing["audio_path"]))
        self.add(at(label("示例", 18, MUTED), -6.03, 2.65))
        raw = at(make_formula_card(r"QK^\top", font_size=34), 0, 2.47)
        matrix = make_heatmap_matrix(QK_T, WORDS, WORDS, KEY_AMBER, .75)
        at(matrix, 0, -.12)
        rows = [VGroup(matrix[25+i].set_color(QUERY_BLUE), *matrix[5*i:5*i+5]) for i in range(5)]
        cols = matrix[30:35].set_color(KEY_AMBER)
        frame = SurroundingRectangle(rows[-1], buff=.045, color=ACCENT_RED, stroke_width=2.4)
        beat(1)
        self.add(raw, rows[-1], cols)
        self.play(LaggedStart(*(FadeIn(r, shift=RIGHT*.55) for r in rows[:4]), lag_ratio=.28), run_time=3)
        beat(2)
        self.play(LaggedStart(*(Indicate(VGroup(rows[i][0], cols[i], rows[i][i+1]),
                                               color=ACCENT_RED, scale_factor=1.08)
                                for i in range(5)), lag_ratio=.45), run_time=2.55)
        self.play(Create(frame), run_time=.55)

        beat(3)
        # The framed data row stays as a small reference while the experiment opens.
        memo = VGroup(rows[-1], frame)
        self.play(FadeOut(VGroup(*rows[:4], cols)), memo.animate.scale(.56).move_to([-3.95,2.5,0]),
                  raw.animate.move_to([4.96,2.5,0]), run_time=1)
        den = axis([-18,18,6], [0,.42,.1], 5.0, 1.64, -3.2,-.55)
        prob = axis([0,5,1], [0,1,.25], 5.1, 1.64, 3.18,-.55)
        den_labels = VGroup(*(label(str(x),17,MUTED).next_to(den.c2p(x,0),DOWN,buff=.09)
                              for x in (-18,0,18)),
                            label("0.4",17,MUTED).next_to(den.c2p(0,.4),LEFT,buff=.09))
        names = VGroup(*(label(w,18).next_to(prob.c2p(i+.5,0),DOWN,buff=.12)
                         for i,w in enumerate(WORDS)))
        unit = label("1",17,MUTED).next_to(prob.c2p(0,1),LEFT,buff=.1)
        density_title = at(label("点积分数密度",25,QUERY_BLUE),-3.2,.83)
        bars_title = at(math(r"p=\mathrm{softmax}(\sigma s)"),3.2,.83)
        scores = at(math(r"s=(2,-1,0,0.5,1)",25,MUTED),3.18,-2.06)
        density_note = at(math(r"q_i\sim\mathrm{Unif}\{-1,1\},\quad k_i\sim N(0,1)",24,MUTED),-3.2,-2.06)
        density_axes = VGroup(den, den_labels, density_title, density_note)
        bar_axes = VGroup(prob, names, unit, bars_title, scores)
        self.play(FadeIn(density_axes), FadeIn(bar_axes), run_time=1.2)

        beat(4)
        self.play(FadeOut(density_axes), FadeOut(bar_axes), FadeOut(memo), run_time=.55)
        summation = at(math(r"q\cdot k=\sum_{i=1}^{d_k}q_i k_i",42),-3.1,1.42)
        assumption = at(label("独立分量",23,MUTED),3.05,1.48)
        means = at(make_formula_card(r"E[q_i]=E[k_i]=0",font_size=32),3.05,.52)
        pairs = VGroup(*(VGroup(math("q_"+str(i),36,QUERY_BLUE), math("k_"+str(i),36,KEY_AMBER))
                         .arrange(DOWN,buff=.27) for i in range(1,5))).arrange(RIGHT,buff=.5)
        at(pairs,-3.1,-.24)
        self.play(FadeIn(summation), FadeIn(assumption), FadeIn(means),
                  LaggedStart(*(FadeIn(pair) for pair in pairs),lag_ratio=.3), run_time=1.45)
        self.play(LaggedStart(*(Indicate(pair) for pair in pairs),lag_ratio=.25), run_time=1.6)
        beat(5)
        blocks = VGroup(*(VGroup(Square(.55,color=QUERY_BLUE,fill_color=CARD_BG,fill_opacity=1),
                                 math("1",28,QUERY_BLUE)).move_to(pair) for pair in pairs))
        variance = at(make_formula_card(r"\mathrm{Var}(q_i k_i)=E[q_i^2]E[k_i^2]=1",font_size=30),3.05,-1.15)
        zero = at(math(r"E[q_i k_i]=0",30),3.05,-.38)
        self.play(LaggedStart(*(ReplacementTransform(a,b) for a,b in zip(pairs,blocks)),
                              lag_ratio=.25), FadeIn(zero), FadeIn(variance), run_time=1.5)
        varsum = at(math(r"\sum_i\mathrm{Var}(q_i k_i)=d_k",31,QUERY_BLUE),-3.1,-1.36)
        self.play(blocks.animate.arrange(RIGHT,buff=.025).move_to([-3.1,-.25,0]), FadeIn(varsum),run_time=1.05)

        sigma = ValueTracker(1)
        def probs():
            return softmax(sigma.get_value()*S)

        xs = np.linspace(-18,18,217)
        def density():
            sd = sigma.get_value()
            ys = np.exp(-.5*(xs/sd)**2)/(sd*np.sqrt(2*np.pi))
            return VMobject(color=QUERY_BLUE,stroke_width=3).set_points_as_corners(
                [den.c2p(x,y) for x,y in zip(xs,ys)])

        def columns(values):
            group = VGroup()
            for i,p in enumerate(values):
                bottom = prob.c2p(i+.5,0)
                height = max(.00001,(prob.c2p(0,p)-prob.c2p(0,0))[1])
                color = ACCENT_RED if i==0 else KEY_AMBER
                group.add(Rectangle(width=.54,height=height,stroke_width=0,fill_color=color,
                                    fill_opacity=.9).move_to(bottom+UP*height/2))
            return group

        curve = always_redraw(density)
        bars = always_redraw(lambda: columns(probs()))

        def meter(tex, fn, digits, x, y, color):
            name = math(tex,31,color)
            number = DecimalNumber(fn(),num_decimal_places=digits,font_size=33,color=color)
            group = at(VGroup(name,number).arrange(RIGHT,buff=.12),x,y)
            left = number.get_left().copy()
            number.add_updater(lambda m: m.set_value(fn()).move_to(left,aligned_edge=LEFT))
            return group

        dk = meter("d_k=",lambda: sigma.get_value()**2,0,-3.85,2.48,INK)
        sd_meter = meter(r"\sigma=",sigma.get_value,1,-1.9,2.48,QUERY_BLUE)
        p_meter = meter("p_1=",lambda: probs()[0],3,1.1,2.48,ACCENT_RED)
        def sweep():
            self.play(sigma.animate.set_value(4),run_time=1.04)
            self.wait(.26)
            self.play(sigma.animate.set_value(8),run_time=1.05)

        beat(6)
        self.play(FadeOut(VGroup(summation,assumption,means,blocks,zero,variance,varsum)),
                  FadeIn(density_axes),FadeIn(bar_axes),run_time=.65)
        self.add(curve,bars,dk,sd_meter,p_meter)
        sweep()
        beat(7)
        self.play(sigma.animate.set_value(1),run_time=.55)
        sweep()

        beat(8)
        # In log-odds coordinates all five-score response curves share one sigmoid.
        # Holding z_2,...,z_5 fixed gives dx/dz_1 = 1.
        response = axis([-4,10,2],[0,1,.25],6.5,2.12,-2.43,-.18)
        def logistic(x):
            return 1/(1+np.exp(-x))
        sigmoid = response.plot(logistic,x_range=[-4,10,.12],color=QUERY_BLUE,stroke_width=3)
        xcap = at(math(r"x=z_1-\log\sum_{j>1}e^{z_j}",29),-2.4,-1.85)
        ycap = math("p_1",25,QUERY_BLUE).next_to(response.c2p(0,1),UP,buff=.08)
        partial = at(make_formula_card(r"\frac{\partial p_1}{\partial z_1}=p_1(1-p_1)",font_size=34),3.35,.74)
        slope = lambda: probs()[0]*(1-probs()[0])
        readout = meter(r"\approx",slope,3,3.35,-.53,ACCENT_RED)
        delta = ValueTracker(0)
        def tangent():
            p = probs()[0]
            x = np.log(p/(1-p))
            dx = delta.get_value()
            return VGroup(Line(response.c2p(x-1.35,p-1.35*slope()),response.c2p(x+1.35,p+1.35*slope()),
                               color=ACCENT_RED,stroke_width=4),
                          Dot(response.c2p(x+dx,logistic(x+dx)),radius=.073,color=ACCENT_RED))
        self.play(FadeOut(VGroup(density_axes,bar_axes,curve,bars)),FadeIn(response),
                  FadeIn(sigmoid),FadeIn(xcap),FadeIn(ycap),FadeIn(partial),run_time=.48)
        sigma.set_value(1)
        marker = always_redraw(tangent)
        self.add(marker,readout)
        sweep()
        warning = at(label("梯度趋零",25,ACCENT_RED),3.35,-1.4)
        self.play(delta.animate.set_value(.65),FadeIn(warning),run_time=.48)

        beat(9)
        scaled = at(make_formula_card(r"\frac{QK^\top}{\sqrt{d_k}}",font_size=31),4.96,2.47)
        self.play(FadeOut(VGroup(response,sigmoid,xcap,ycap,partial,marker,warning,readout,dk)),
                  ReplacementTransform(raw,scaled),FadeIn(density_axes),FadeIn(bar_axes),run_time=.82)
        fixed_d = at(math("d_k=64",31),-3.85,2.48)
        self.add(curve,bars,fixed_d)
        self.play(sigma.animate.set_value(1),run_time=2.2)
        beat(10)
        healthy = at(math(r"p_1(1-p_1)\approx0.246",32,VALUE_GREEN),0,1.65)
        self.play(FadeIn(healthy),run_time=.45)
        self.wait(.45)
        actual = softmax(QK_T[-1]/np.sqrt(2))
        row_formula = at(make_formula_card(r"\mathrm{softmax}\!\left(\frac{[4,-2,0,1,2]}{\sqrt{2}}\right)",
                                            font_size=32),-3.05,.52)
        values = at(math(r"V=\begin{bmatrix}2&0\\0&1\\0&1\\0&1\\0&0\end{bmatrix}",29,VALUE_GREEN),-3.05,-1.26)
        title = at(label("its 行权重",26),3.18,1.26)
        rounded = VGroup(*(label(f"{p:.3f}",19).next_to(prob.c2p(i+.5,p),UP,buff=.10)
                           for i,p in enumerate(actual)))
        bars.clear_updaters()
        self.play(FadeOut(VGroup(healthy,density_axes,curve,fixed_d,sd_meter,p_meter,scaled,scores,bars_title)),
                  FadeIn(memo),FadeIn(row_formula),FadeIn(title),run_time=.78)
        self.play(Transform(bars,columns(actual)),FadeIn(rounded),FadeIn(values),run_time=1.1)
        self.wait_until(scene_duration)

