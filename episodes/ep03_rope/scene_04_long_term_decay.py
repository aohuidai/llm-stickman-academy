"""Signed projections, partial sums, and RoFormer's Figure 2."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Circle, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut,
    LEFT, Line, MathTex, ReplacementTransform, RIGHT, Text, Transform, UP,
    ValueTracker, VGroup, VMobject, always_redraw,
)

from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, SANS_FONT,
)


def formula(tex, size=36, color=INK):
    return MathTex(tex, font_size=size, color=color)


class Scene04LongTermDecay(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_long_term_decay")
        beats = scene["beats"]
        scene_duration = scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 03", "长程衰减")
        badge = make_paper_badge("示例").move_to((6, -2.32, 0))
        origin = np.array([-3.42, .72, 0])
        radius = .84
        t = ValueTracker(1)
        mirror = ValueTracker(-1)
        joined = ValueTracker(0)

        def step(freq):
            angle = t.get_value() * freq
            return radius * (np.cos(angle)*RIGHT + mirror.get_value()*np.sin(angle)*UP)

        def tail():
            return origin + (1-joined.get_value())*2.14*RIGHT + joined.get_value()*step(1)

        def endpoint():
            return tail() + step(.01)

        def arrow(base, vector, color):
            return Arrow(base, base+vector, buff=0, stroke_width=4, color=color,
                         max_tip_length_to_length_ratio=.20)

        fast = always_redraw(lambda: arrow(origin, step(1), QUERY_BLUE))
        slow = always_redraw(lambda: arrow(tail(), step(.01), KEY_AMBER))
        axis = Line((-5.66,.72,0),(-.39,.72,0), color=MUTED, stroke_width=1.7)
        ring = Circle(radius=radius, color=RULE_LINE, stroke_width=1.4).move_to(origin)
        re = formula(r"\mathrm{Re}", 26, MUTED).next_to(axis, DOWN, buff=.10).align_to(axis, RIGHT)
        def foot(p):
            return np.array([p[0], origin[1], 0])
        guide = always_redraw(lambda: Line(origin+step(1), foot(origin+step(1)), color=MUTED, stroke_width=1))
        projection = always_redraw(lambda: VGroup(
            Line(origin, foot(endpoint()), color=HEAD_PLUM, stroke_width=5),
            Line(endpoint(), foot(endpoint()), color=MUTED, stroke_width=1.4),
            Dot(foot(endpoint()), radius=.047, color=HEAD_PLUM)))
        title = formula("t=m-n").move_to((-3.42,2.39,0))
        score = MathTex("s(t)", r"=\cos t+\cos(0.01t)", font_size=41, color=INK).move_to((3.25,.95,0))
        def reading(i):
            return formula(rf"s({i})={np.cos(i)+np.cos(.01*i):.2f}" if i==0 else
                           rf"s({i})\approx {np.cos(i)+np.cos(.01*i):.2f}",34,HEAD_PLUM).next_to(score,DOWN,buff=.42)
        value = reading(1)
        # Two lanes preserve legibility when both words occupy the same position.
        key = make_token_pill("Enhanced", accent=KEY_AMBER, font_size=20).move_to((-4.95,-1.65,0))
        query = make_token_pill("Transformer", accent=QUERY_BLUE, font_size=20).move_to((-4.2,-.92,0))
        rail = Line((-4.95,-1.29,0),(-1.95,-1.29,0),color=MUTED,stroke_width=1)
        ticks = VGroup(*(Line(rail.get_start()+.75*i*RIGHT-.056*UP,
                              rail.get_start()+.75*i*RIGHT+.056*UP,color=MUTED) for i in range(5)))
        words = VGroup(key,query,rail,ticks)
        begin(0)
        self.add(axis,ring,re,guide,fast,slow,badge,words)
        play(0,.20,mirror.animate.set_value(1),FadeIn(title))
        play(0,.37,joined.animate.set_value(1),FadeIn(score), FadeIn(value))
        self.add(projection)
        for obj in (fast, slow):
            obj.set_z_index(2)
        play(0,.49,t.animate.set_value(0),query.animate.set_x(-4.95),Transform(value,reading(0)))
        for i, fraction in enumerate((.64,.81,1),1):
            play(0,fraction,t.animate.set_value(i),query.animate.set_x(-4.95+.75*i),
                 Transform(value,reading(i)))

        def point(x,y):
            return np.array([1.22+x, -.73+y*1.24, 0])
        samples = [point(i,np.cos(i)+np.cos(.01*i)) for i in range(5)]
        axes = VGroup(Line(point(0,0),point(4.35,0),color=MUTED),
                      Line(point(0,0),point(0,2.18),color=MUTED),
                      formula("t",28).next_to(point(4.35,0),RIGHT,buff=.12),
                      formula("s(t)",29).next_to(point(0,2.18),UP,buff=.12))
        for i in range(5):
            axes.add(formula(str(i),25).next_to(point(i,0),DOWN,buff=.12))
        for i in (1,2):
            axes.add(formula(str(i),25).next_to(point(0,i),LEFT,buff=.14))
        curve = VGroup(*(Line(a,b,color=HEAD_PLUM) for a,b in zip(samples[:3],samples[1:4])),
                       *(Dot(p,radius=.05,color=HEAD_PLUM) for p in samples[:4]))
        last = Line(samples[3],samples[4],color=ACCENT_RED)
        rebound = formula(r"0.01\to0.35",33,ACCENT_RED).next_to(last,UP,buff=.27)
        begin(1)
        play(1,.25,ReplacementTransform(score[0],axes[3]),FadeOut(score[1]),FadeOut(value),
             FadeIn(VGroup(*axes[:3],*axes[4:])),Create(curve))
        play(1,.56,Create(last),t.animate.set_value(4),query.animate.set_x(-1.95))
        play(1,.75,FadeIn(rebound))

        # The first radius coincides with the blue arrow. Its dimension line is offset.
        first = origin + step(1)
        tip = endpoint()
        normal = .12*np.array([step(1)[1],-step(1)[0],0])/radius
        measure1 = VGroup(Line(origin+normal,first+normal,color=QUERY_BLUE,stroke_width=2),
                          *(Line(p,p+normal*1.5,color=QUERY_BLUE,stroke_width=1)
                            for p in (origin,first)))
        measure2 = DashedLine(origin,tip,color=HEAD_PLUM,dash_length=.06,stroke_width=3)
        label1 = formula(r"|S_1|",28,QUERY_BLUE).next_to(measure1,LEFT,buff=.13)
        label2 = formula(r"|S_2|",28,HEAD_PLUM).next_to(measure2,RIGHT,buff=.17)
        mean = formula(r"\frac{|S_1|+|S_2|}{2}",43).move_to((3.26,.62,0))
        bound = formula(r"B(t)=\frac{2}{d}\sum_{j=1}^{d/2}|S_j|",43).move_to(mean)
        partial = formula(r"S_j=\sum_{i=0}^{j-1} e^{it\theta_i}",35).move_to((-3.42,-1.19,0))
        begin(2)
        play(2,.23,FadeOut(VGroup(axes,curve,last,rebound,words)),FadeOut(guide),FadeOut(projection),
             FadeIn(partial))
        play(2,.44,Create(measure1),FadeIn(label1))
        play(2,.61,Create(measure2),FadeIn(label2))
        play(2,.77,FadeIn(mean))
        play(2,1,ReplacementTransform(mean,bound))

        # Analytically reproduce Su et al. (2021) Fig. 2 in native warm-paper vectors (d = 64, t = 0..256)
        d_fig = 64
        thetas = 10000.0 ** (-2.0 * np.arange(d_fig // 2) / d_fig)
        ts = np.arange(0, 257, dtype=float)
        # B(t) = (2 / d) * sum_{j=1}^{d/2} |sum_{i=0}^{j-1} exp(i * t * theta_i)|
        phases = np.exp(1j * np.outer(ts, thetas))
        partial_sums = np.cumsum(phases, axis=1)
        bs = (2.0 / d_fig) * np.sum(np.abs(partial_sums), axis=1)

        x0, x1, y0, y1 = 1.05, 6.00, -1.10, 2.25
        y_max = 18.0

        def fig_pt(t_val, b_val):
            px = x0 + (t_val / 256.0) * (x1 - x0)
            py = y0 + (b_val / y_max) * (y1 - y0)
            return np.array([px, py, 0.0])

        fig_axes = VGroup(
            Line((x0, y0, 0), (x1 + 0.12, y0, 0), color=MUTED, stroke_width=1.6),
            Line((x0, y0, 0), (x0, y1 + 0.12, 0), color=MUTED, stroke_width=1.6),
        )
        for tv in (0, 64, 128, 192, 256):
            p = fig_pt(tv, 0)
            fig_axes.add(
                Line(p + DOWN * 0.06, p + UP * 0.06, color=MUTED, stroke_width=1.2),
                formula(str(tv), 20, MUTED).next_to(p, DOWN, buff=0.10),
            )
        for bv in (0, 5, 10, 15):
            p = fig_pt(0, bv)
            fig_axes.add(
                Line(p + LEFT * 0.06, p + RIGHT * 0.06, color=MUTED, stroke_width=1.2),
                formula(str(bv), 20, MUTED).next_to(p, LEFT, buff=0.10),
            )
        fig_axes.add(
            Text("相对距离 t", font=SANS_FONT, font_size=18, color=MUTED).next_to(fig_pt(128, 0), DOWN, buff=0.40),
            formula(r"B(t)\ (d=64)", 24, QUERY_BLUE).next_to((x0, y1 + 0.10, 0), RIGHT, buff=0.12),
        )
        curve_line = VMobject(color=QUERY_BLUE, stroke_width=2.3)
        curve_line.set_points_as_corners([fig_pt(tv, bv) for tv, bv in zip(ts, bs)])
        fig = VGroup(fig_axes, curve_line)

        cite = make_paper_badge("Su et al., 2021 · Fig. 2")
        cite.move_to((6.32, -2.32, 0), aligned_edge=RIGHT)
        eq = formula(r"(37)\quad |q^\top R_{n-m} k|\leq"
                     r"\max_i|h_{i+1}-h_i|\,\frac d2 B(t)", 32).move_to((-2.88, -2.28, 0))
        # Stop cursor on a local rebound peak around t in [150, 180]
        peak_region = np.arange(150, 181)
        stop_t = float(peak_region[np.argmax(bs[peak_region])])
        cursor_t = ValueTracker(0.0)

        def marker():
            tv = cursor_t.get_value()
            bv = float(np.interp(tv, ts, bs))
            p = fig_pt(tv, bv)
            return VGroup(
                Line(p, fig_pt(tv, 0.0), color=KEY_AMBER, stroke_width=1.6),
                Dot(p, radius=0.06, color=KEY_AMBER),
            )

        cursor = always_redraw(marker)
        begin(3)
        play(3, .25, bound.animate.scale(.72).move_to((-3.42, 2.41, 0)), FadeOut(title),
             FadeIn(fig_axes), Create(curve_line), ReplacementTransform(badge, cite))
        self.add(cursor)
        play(3, .85, cursor_t.animate.set_value(stop_t), FadeIn(eq))
        self.wait_until(scene_duration)

