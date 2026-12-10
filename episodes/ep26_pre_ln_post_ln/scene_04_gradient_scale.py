"""Initialization gradients of the decoder FFN's second projection (Fig. 3b)."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Brace, Create, DashedLine, DOWN, FadeIn, FadeOut, GrowFromEdge,
    LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT,
    SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT,
)
from episodes.ep26_pre_ln_post_ln.scene_03_identity_path import layer


def point(x, y):
    return np.array([x, y, 0.])


def formula(tex, x, y, size=30, color=INK):
    return MathTex(tex, color=color, font_size=size).move_to(point(x, y))


def label(value, x, y, size=22, color=INK):
    return Text(value, font=SANS_FONT, font_size=size, color=color).move_to(point(x, y))


def matrix(values):
    cells = VGroup()
    for (i, j), value in np.ndenumerate(values):
        cells.add(Rectangle(width=.22, height=.22, stroke_color=PAPER_BG,
                            stroke_width=1.4, fill_color=QUERY_BLUE,
                            fill_opacity=value).move_to(point(.22*j, -.22*i)))
    return cells


class Scene04GradientScale(AcademicScene):
    def construct(self):
        episode = Path(__file__).parent
        audio_dir = episode / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_gradient_scale")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])
        brief = json.loads((episode / "paper_brief.json").read_text("utf-8-sig"))
        data = brief["figure_3b"]

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *anims):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction*(beat["end"]-beat["start"]), *anims)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 26 / FIG. 3b", "初始化时的梯度尺度")
        badge = make_paper_badge("Xiong et al., ICML 2020").shift(LEFT*.19 + DOWN*.06)
        self.add(badge)
        xs = np.linspace(-4.65, 4.35, 6)
        zero = -1.88
        amber, blue = KEY_AMBER, QUERY_BLUE
        rows = [VGroup(*(layer(x, y, pre) for x in xs))
                for pre, y in ((False, 1.5), (True, -.6))]
        guides = VGroup(*(DashedLine(point(x, 1.82), point(x, zero),
                                     color=RULE_LINE, stroke_width=1, dash_length=.10)
                          for x in xs))
        weights = VGroup(*(formula(r"W^{2,%d}" % n, x, 2.85, 24)
                           for n, x in ((1, xs[0]), (6, xs[-1]))))
        begin(0)
        self.add(*rows)
        play(0, .56, *(block.animate.scale(.46).move_to(point(x, y))
                       for row, y in zip(rows, (2.46, 1.96)) for x, block in zip(xs, row)))
        play(0, .94, Create(guides), FadeIn(weights))

        samples = np.array([[[.2,.5,.8],[.8,.3,.5]], [[.9,.6,.2],[.2,.8,.4]],
                            [[.4,.7,.6],[.5,.2,.8]]])
        stack = VGroup(*(matrix(a).move_to(point(xs[2]+i*.18, .36-i*.22))
                         for i, a in enumerate(samples)))
        batch = label("小批次", xs[2]+1.45, .14)
        mean = matrix(samples.mean(axis=0)).scale(1.55).move_to(stack)
        average = label("均值", xs[2]+1.45, .14)
        axis_x = -5.52
        metric = formula(r"\Vert\mathbb{E}_{\rm batch}G\Vert_F", -4.53, 1.45, 28)
        axis = VGroup(Line(point(axis_x,zero), point(5.57,zero), color=MUTED),
                      Line(point(axis_x,zero), point(axis_x,1.15), color=MUTED))
        for v in (0,.5,1,1.5):
            y = zero+1.78*v
            axis.add(Line(point(axis_x-.08,y), point(axis_x,y), color=MUTED),
                     formula(f"{v:g}", axis_x-.36, y, 22, MUTED))
        axis.add(*(formula(str(i), x, -2.14, 25) for i,x in enumerate(xs,1)))
        begin(1)
        play(1,.32,TransformFromCopy(rows[1][2], stack), FadeIn(batch))
        play(1,.64,ReplacementTransform(stack,mean), ReplacementTransform(batch,average))
        play(1,.96,ReplacementTransform(mean,metric), FadeOut(average), Create(axis))

        bars, names, readings, projections = [], [], [], []
        for key, color, dx, word, lx in (("post_init", amber,-.22,"Post-LN",.5),
                                         ("pre_init", blue,.22,"Pre-LN",2.5)):
            values = data[key]
            series = VGroup(*(Rectangle(width=.40,height=1.78*v,fill_color=color,
                                      fill_opacity=.82,stroke_width=0)
                              .move_to(point(x+dx,zero+1.78*v/2)) for x,v in zip(xs,values)))
            name = label(word,lx,1.45,21,color)
            x, y = xs[-1]+dx, zero+1.78*values[-1]
            # Keep the Post leader clear of the neighbouring (lower) Pre bar.
            reading = VGroup(Line(point(x+.20,y), point(5.09,y), color=color,stroke_width=1.4),
                             formula(r"\approx %.2f"%values[-1],5.71,y,23,color))
            bars.append(series)
            names.append(name)
            readings.append(reading)
            projections.append(DashedLine(point(axis_x,y), point(x-.20,y), color=color,
                                           stroke_width=1, dash_length=.09).set_z_index(-1))
        cap = Rectangle(width=.48,height=.13,color=ACCENT_RED,stroke_width=2).move_to(bars[0][-1].get_top())
        for k in range(2):
            begin(k+2)
            play(k+2,.70, FadeIn(names[k]), LaggedStart(*(GrowFromEdge(b,DOWN) for b in bars[k]),
                                                         lag_ratio=.22))
            details = [Create(cap)] if k == 0 else [Create(p) for p in projections]
            play(k+2,.94, FadeIn(readings[k]), *details)

        chart = VGroup(*rows, guides, weights, axis, metric, *bars, *names, *readings,
                       *projections, cap)
        begin(4)
        play(4,.30,chart.animate.scale(.50).move_to(point(-3.28,.45)))
        title = label("定理 1",1.05,2.55,28)
        assumption = label("单头初始",3.12,2.55,22,MUTED)
        square = formula(r"W\in\mathbb R^{d\times d}",5.27,2.55,24,MUTED)
        prob = formula(r"p\ge 0.99-\delta-\epsilon/(0.9+\epsilon)",3.33,1.92,24,MUTED)
        bounds = VGroup()
        for k,(color,y) in enumerate(((amber,.93),(blue,-.39))):
            lhs = r"\left\|\frac{\partial\widetilde{\mathcal L}}{\partial W^{2,L}}\right\|_F"
            terms = [lhs,r"\leq",r"\mathcal O\big(",r"d\sqrt{\ln d}"]
            if k:
                terms.append(r"\frac{1}{\sqrt L}")
            terms.append(r"\big)")
            eq = MathTex(*terms,font_size=33,color=INK)
            eq[0].set_color(color)
            bounds.add(eq.move_to(point(3.35,y)))
        theorem = VGroup(title,assumption,square,prob,bounds)
        play(4,.56,FadeIn(VGroup(title,assumption,square,prob)))
        play(4,.94,*(TransformFromCopy(bars[k][-1],bounds[k]) for k in range(2)))
        begin(5)
        brace = Brace(rows[0],UP,buff=.33,color=HEAD_PLUM)
        depth = formula("L",0,0,24,HEAD_PLUM).next_to(brace,UP,buff=.04)
        box = SurroundingRectangle(bounds[1][-2],color=HEAD_PLUM,buff=.06,stroke_width=2)
        # Route the leader below both panels, away from the equations.
        leader = VGroup(*(DashedLine(a,b,color=HEAD_PLUM,stroke_width=1.4)
                          for a,b in [(brace.get_right(),point(-.29,brace.get_right()[1])),
                                      (point(-.29,brace.get_right()[1]),point(-.29,-1.55)),
                                      (point(-.29,-1.55),point(box.get_x(),-1.55)),
                                      (point(box.get_x(),-1.55),box.get_bottom())]))
        play(5,.36,Create(brace),FadeIn(depth),Create(box))
        play(5,.65,Create(leader))
        play(5,.98,FadeOut(VGroup(theorem,box,leader,brace,depth)))

        begin(6)
        example = label("SGD 示例",1.63,2.48,27)
        eta = brief["update_example"]["eta"]
        rate = formula(r"\eta_{\max}=%.4f"%eta,4.65,2.48,30)
        norm = formula(r"\|\mathbb E\,\Delta W\|_F=\eta\,\|\mathbb E\,G\|_F",3.32,1.60,30)
        x0 = .85
        arrows, numbers = [], []
        for key,color,y in (("post_init",amber,.56),("pre_init",blue,-.73)):
            delta = eta * data[key][-1]
            arrows.append(Arrow(point(x0,y),point(x0+delta*5300,y),buff=0,
                                tip_length=.16,color=color,stroke_width=5))
            numbers.append(formula(f"{delta:.5f}",0,0,28,color)
                           .next_to(arrows[-1],UP,buff=.11))
        play(6,.31,FadeIn(example),FadeIn(rate),FadeIn(norm))
        play(6,.88,*(TransformFromCopy(series[-1],arr) for series,arr in zip(bars,arrows)),
             *(FadeIn(num) for num in numbers))

        begin(7)
        first = formula(r"\eta_1=\eta_{\max}/4000",4.58,2.48,30)
        zoom = formula(r"\times 4000",4.81,-1.68,27,HEAD_PLUM)
        lens = label("首步放大",3.04,-1.68,20,HEAD_PLUM)
        originals = [a.copy() for a in arrows]
        play(7,.41,Transform(rate,first),*(FadeOut(num) for num in numbers),
             *(arr.animate.scale(1/4000,about_point=arr.get_start()) for arr in arrows))
        first_values = [formula(tex,0,0,27,c).next_to(a,UP,buff=.11)
                        for tex,c,a in zip((r"2.075\times10^{-7}",r"3.75\times10^{-8}"),
                                           (amber,blue),originals)]
        play(7,.84,FadeIn(lens),FadeIn(zoom),
             *(Transform(arr,orig) for arr,orig in zip(arrows,originals)),
             *(FadeIn(num) for num in first_values))
        self.wait_until(scene_duration)
