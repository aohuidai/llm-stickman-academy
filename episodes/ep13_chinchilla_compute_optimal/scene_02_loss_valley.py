"""One IsoFLOP profile, from the budget constraint to the loss minimum."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Circle, Create, Dot, DOWN, FadeIn, FadeOut, Indicate, LEFT, Line,
    MathTex, MoveAlongPath, ReplacementTransform, RIGHT, Text, Transform,
    TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)
from episodes.ep13_chinchilla_compute_optimal.compute_stage import (
    curve, loss_pt, optimum, point, predicted,
)


BUDGET = 6e19


def formula(tex, x, y, color=INK, size=31):
    return MathTex(tex, color=color, font_size=size).move_to(point(x, y))


def label(word, x, y, color=MUTED):
    return Text(word, font=SANS_FONT, font_size=23, color=color).move_to(point(x, y))


def paper_profile():
    # Fig. 3, left panel, fourth series (6e19 FLOPs). Marker centres in
    # PDF points of isoflop_7.pdf. The fitted line uses the same coordinates.
    samples = [(248.09, 217.88), (275.68, 229.62), (292.89, 235.54),
               (296.81, 238.52), (301.70, 239.32), (318.41, 238.85),
               (332.83, 238.23), (340.42, 235.46), (347.06, 233.50),
               (355.01, 231.50), (362.75, 229.34), (369.86, 226.89),
               (367.51, 227.57), (377.19, 222.60), (385.61, 214.38),
               (395.08, 211.52), (403.02, 203.99)]

    def loc(x, y):
        return point(-4.38 + .018*(x-310), -.92 + .022*(239-y))

    def fit(x):
        return 238.9669 + .0588159*(x-310) - .00470573*(x-310)**2

    xs = np.linspace(216.3, 420, 120)
    line = curve([loc(x, fit(x)) for x in xs], VALUE_GREEN, 2)
    dots = VGroup(*(Dot(loc(x, y), radius=.043, color=VALUE_GREEN) for x, y in samples))
    vertex = 310 + .0588159/(2*.00470573)
    ring = Circle(radius=.13, color=HEAD_PLUM, stroke_width=2).move_to(loc(vertex, fit(vertex)))
    return VGroup(line, dots), ring


class Scene02LossValley(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_loss_valley")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction*(beat["end"]-beat["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 13 / FIG. 3", "损失谷底")
        badge = make_paper_badge("Hoffmann et al., 2022 · Fig. 3").shift(LEFT*.28 + UP*.15)
        mid = -4.38
        origin = loss_pt(.1, 2.15)
        axes = VGroup(Line(origin, loss_pt(10, 2.15)), Line(origin, loss_pt(.1, 3.10)))
        axes.set_stroke(MUTED, 2)
        example = label("示例", 5.85, 2.63)
        ref = formula(r"C_{\rm Gopher}=5.76\times10^{23}", mid, 2.52, MUTED, 26)
        budget = formula(r"C=6\times10^{19}", mid, 1.82, VALUE_GREEN, 37)
        rule = Line(point(-6.25,1.42), point(-2.50,1.42), color=RULE_LINE, stroke_width=1.5)
        xname = formula(r"N/10^9", 2.22, -2.35, QUERY_BLUE)
        yname = formula(r"D/10^9", -1.34, 2.57, KEY_AMBER)

        def slice_point(n):
            return origin + point(4*n, .082*10/n)

        def tick(pos, horizontal, value):
            side = DOWN if horizontal else LEFT
            mark = Line(pos-.055*side, pos+.055*side, color=MUTED, stroke_width=1.5)
            return VGroup(mark, MathTex(value, color=MUTED, font_size=22).next_to(mark,side,buff=.075))

        ns = (.25, .5, 1.)
        slice_ticks = VGroup(*(tick(origin+point(4*n,0), True, str(n)) for n in ns),
                             *(tick(origin+point(0,.082*d), False, str(d)) for d in (10,20,40)))
        profile = curve([slice_point(n) for n in np.linspace(.21,1.80,140)], VALUE_GREEN)
        previous = curve([origin+point(7.34*n/320,4*84000/n/1600)
                          for n in np.linspace(52.5,320,140)], VALUE_GREEN)
        begin(0)
        self.add(axes, previous, ref, example, badge)
        play(0,.75, Transform(previous,profile), FadeIn(slice_ticks), FadeIn(budget),
             FadeIn(rule), FadeIn(xname), FadeIn(yname))

        pairs = VGroup(*(formula(s,mid,.15-i*.56, QUERY_BLUE) for i,s in enumerate(
            (r"(0.25,\ 40)", r"(0.50,\ 20)", r"(1.00,\ 10)"))))
        unit = formula(r"(N,D)/10^9",mid,.85)
        dots = [Dot(slice_point(n), radius=.076, color=QUERY_BLUE) for n in ns]
        begin(1)
        play(1,.20,FadeIn(unit))
        for i,dot in enumerate(dots):
            play(1,.40+.25*i,TransformFromCopy(budget,pairs[i]),FadeIn(dot))

        loss_ticks = VGroup(*(tick(loss_pt(10**x,2.15), True, str(x)) for x in (-1,0,1)),
                            *(tick(loss_pt(.1,y), False, f"{y:.2f}") for y in (2.15,2.45,2.75,3.10)))
        marks = [Line(loss_pt(n,2.15),loss_pt(n,2.15)+UP*.13,color=QUERY_BLUE) for n in ns]
        begin(2)
        play(2,.78, FadeOut(previous), ReplacementTransform(slice_ticks,loss_ticks),
             Transform(xname,formula(r"\log_{10}(N/10^9)",2.22,-2.35)),
             Transform(yname,formula("L",-1.34,2.57)),
             *(ReplacementTransform(dot,mark) for dot,mark in zip(dots,marks)))

        def location(n):
            return loss_pt(n,predicted(BUDGET,n))

        def arc(a,b):
            return curve([location(n) for n in np.geomspace(a,b,100)], QUERY_BLUE, 3.4)

        samples = [Circle(radius=.074,stroke_color=QUERY_BLUE,stroke_width=2.4,
                          fill_color=PAPER_BG,fill_opacity=1).move_to(location(n)).set_z_index(3)
                   for n in ns]
        fig = VGroup(label("平滑损失",0,0),formula(r"\mathrm{Fig.}\,3:\ L",0,0)).arrange(RIGHT,buff=.24)
        fig.move_to(point(mid,-1.86))
        begin(3)
        play(3,.80, FadeIn(fig), Transform(yname,formula(r"\hat L",-1.34,2.57)),
             *(ReplacementTransform(mark,sample) for mark,sample in zip(marks,samples)))

        best = optimum(BUDGET)
        terms = MathTex(r"\hat L=E+",r"\frac{A}{N^\alpha}","+",r"\frac{B}{D^\beta}",
                        color=INK,font_size=34).move_to(point(mid,.50))
        terms[1].set_color(QUERY_BLUE)
        first, second = arc(.1,best), arc(best,1)
        cursor = Dot(location(.1),radius=.065,color=QUERY_BLUE).set_z_index(4)
        data = formula(r"D=20\times10^9",mid,-.85,KEY_AMBER)
        begin(4)
        play(4,.26,FadeOut(VGroup(unit,pairs,fig)),FadeIn(terms),FadeIn(cursor))
        play(4,.91,Create(first),MoveAlongPath(cursor,first))
        begin(5)
        play(5,.25,terms[1].animate.set_color(INK),terms[3].animate.set_color(KEY_AMBER),FadeIn(data))
        play(5,.91,Create(second),MoveAlongPath(cursor,second),
             Transform(data,formula(r"D=10\times10^9",mid,-.85,KEY_AMBER)))

        sliced = formula(r"\hat L=1.69+\frac{406.4}{N^{0.34}}+\frac{410.7}{(C/6N)^{0.28}}",
                         mid,.47,size=30).scale_to_fit_width(3.90)
        rest = arc(1,10)
        valley = location(best)
        tangent = Line(valley+LEFT*.52,valley+RIGHT*.52,color=HEAD_PLUM,stroke_width=2)
        reading = formula(r"N_* = 0.51\times10^9,\quad \hat L_*=2.67",mid,-.88,HEAD_PLUM,27)
        begin(6)
        play(6,.58,Create(rest),FadeOut(cursor),ReplacementTransform(terms,sliced),
             ReplacementTransform(data,reading))
        play(6,.90,Create(tangent))

        inset, fitted_min = paper_profile()
        paper = VGroup(label("论文",0,0),formula(r"\mathrm{Fig.}\,3",0,0)).arrange(RIGHT,buff=.22)
        paper.move_to(point(mid,1.0))
        ring = Circle(radius=.151,color=HEAD_PLUM,stroke_width=2.6).move_to(valley).set_z_index(4)
        begin(7)
        play(7,.31,FadeOut(VGroup(sliced,reading)),FadeIn(paper),Create(ring))
        play(7,.62,Create(inset[0]),FadeIn(inset[1]),Create(fitted_min))
        play(7,.79,Indicate(fitted_min,color=HEAD_PLUM))
        play(7,.97,Indicate(ring,color=HEAD_PLUM))
        self.wait_until(scene_duration)
