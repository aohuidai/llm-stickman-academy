"""The two-dimensional RMS-normalized locus (unit gain)."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arc, Arrow, Circle, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut,
    LEFT, Line, MathTex, RIGHT, RoundedRectangle, Text, Transform,
    TransformMatchingTex, UP, ValueTracker, VGroup, always_redraw, linear,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene03RmsCircle(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_rms_circle")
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
        self.add_section_header("EP 11 / RMSNorm", "均方根决定圆的半径")
        badge = make_paper_badge("Zhang & Sennrich, 2019").shift(.42 * LEFT + .38 * UP)

        def panel(left, right):
            return RoundedRectangle(width=right-left, height=4.9, corner_radius=.09,
                                    color=RULE_LINE, stroke_width=1.2).move_to(((left+right)/2, 0, 0))

        def tag(label, x):
            return Text(label, font=SANS_FONT, font_size=21, color=MUTED).move_to(
                (x, 2.74, 0), aligned_edge=LEFT)

        self.add(panel(-6.35, .65), panel(1, 6.35), tag("示例", -6.35), tag("RMSNorm", 1), badge)
        origin = np.array([-3.30, .05, 0])
        unit = .55
        a = np.array([3., 1., 0])
        u = a / np.sqrt(5)

        def point(v):
            return origin + unit*v

        def arrow(v, color, width=3.5):
            return Arrow(origin, point(v), buff=0, color=color, stroke_width=width,
                         tip_length=.13, max_tip_length_to_length_ratio=.22)

        def formula(*parts, y, color=INK, size=38):
            obj = MathTex(*parts, color=color, font_size=size)
            if obj.width > 4.85:
                obj.scale_to_fit_width(4.85)
            return obj.move_to((1.25, y, 0), aligned_edge=LEFT)

        def label(tex, location, color=MUTED):
            return MathTex(tex, font_size=26, color=color).move_to(location)

        axes = VGroup(Line((-6.1, .05, 0), (.35, .05, 0)), Line((-3.3, -2.18, 0), (-3.3, 2.16, 0)))
        for j in range(-5, 7):
            p = point(j*RIGHT)
            axes.add(Line(p-.047*UP, p+.047*UP))
        for j in range(-3, 4):
            p = point(j*UP)
            axes.add(Line(p-.047*RIGHT, p+.047*RIGHT))
        self.add(axes.set_stroke(MUTED, 1.3), label("a_1", (.28, -.18, 0)),
                 label("a_2", (-3.58, 2.12, 0)), label("O", origin+.18*(LEFT+DOWN)))
        legacy = Line(origin+1.95*(LEFT+UP), origin+1.95*(RIGHT+DOWN), color=MUTED, stroke_width=2)
        vector = arrow(RIGHT+DOWN, VALUE_GREEN)
        self.add(legacy, vector)

        def projections(v):
            tip = point(v)
            return VGroup(*(DashedLine(tip, foot, dash_length=.065, color=QUERY_BLUE,
                                       stroke_width=1.4) for foot in
                            (point(v[0]*RIGHT), point(v[1]*UP))))

        guides = projections(a)
        angle = np.arctan2(a[1], a[0])
        arc = Arc(radius=.44, angle=angle, arc_center=origin, color=KEY_AMBER, stroke_width=2)
        a_tag = label("A", point(a)+.19*UP, QUERY_BLUE)
        rule = formula(r"\bar a_i=\frac{a_i}{\mathrm{RMS}(\mathbf a)}\,g_i", r"\quad(4)", y=1.76)
        rms = formula(r"\mathrm{RMS}(\mathbf a)=\sqrt{(a_1^2+a_2^2)/2}", y=.76, size=32)
        gain = formula(r"\mathbf g=(1,1)", y=-.22, color=HEAD_PLUM, size=33)
        begin(0)
        play(0, .53, Transform(vector, arrow(a, QUERY_BLUE)), FadeOut(legacy), FadeIn(rule))
        play(0, 1, FadeIn(rms), FadeIn(gain), Create(guides), Create(arc), FadeIn(a_tag))
        begin(1)
        ring = Circle(radius=.055, stroke_width=1.6, color=MUTED, fill_color=PAPER_BG,
                      fill_opacity=1).move_to(origin).set_z_index(4)
        condition = formula(r"\epsilon=0,\quad\mathbf a\ne\mathbf 0", y=-1.22, size=32)
        play(1, .8, FadeIn(condition), FadeIn(ring))

        begin(2)
        divisor = formula(r"\mathrm{RMS}(A)=\sqrt{(9+1)/2}=\sqrt5", y=.76, color=KEY_AMBER, size=32)
        play(2, .32, TransformMatchingTex(rms, divisor))
        u_tag = label("U", point(u)+.22*UP, VALUE_GREEN)
        play(2, 1, Transform(vector, arrow(u, VALUE_GREEN)), Transform(guides, projections(u)),
             Transform(a_tag, u_tag))
        begin(3)
        squares = formula(r"\left(\frac3{\sqrt5}\right)^2", "+", r"\left(\frac1{\sqrt5}\right)^2", y=.68)
        total = formula(r"\frac{9+1}{5}", "=", "2", y=.68, color=VALUE_GREEN)
        play(3, .47, TransformMatchingTex(divisor, squares), FadeOut(gain), FadeOut(condition))
        play(3, 1, TransformMatchingTex(squares, total))
        begin(4)
        coords = formula(r"U=(3,1)/\sqrt5\approx(1.34,0.45)", y=-.36, size=31)
        radius = formula(r"\|U\|_2=\sqrt2\approx1.41", y=-1.44, color=VALUE_GREEN, size=35)
        leader = Line(point(.55*u)+.06*UP, origin+np.array([-.7,1.,0]), color=VALUE_GREEN, stroke_width=1.3)
        length = label(r"\sqrt2", leader.get_end()+.24*LEFT, VALUE_GREEN)
        dot = Dot(point(u), radius=.065, color=VALUE_GREEN).set_z_index(3)
        play(4, .55, FadeIn(coords), FadeIn(dot), Create(leader), FadeIn(length))
        play(4, 1, FadeIn(radius))

        begin(5)
        play(5, .18, FadeOut(guides), FadeOut(arc), FadeOut(a_tag), FadeOut(leader), FadeOut(length),
             Transform(vector, arrow(a, QUERY_BLUE)))
        turn = ValueTracker(0)

        def rotating_input():
            theta = angle + turn.get_value()
            return np.linalg.norm(a)*np.array([np.cos(theta), np.sin(theta), 0])

        vector.add_updater(lambda obj: obj.become(arrow(rotating_input(), QUERY_BLUE)))

        def normalized_tip(obj):
            v = rotating_input()
            obj.move_to(point(v / np.sqrt(np.mean(v[:2]**2))))

        dot.add_updater(normalized_tip)
        trace = always_redraw(lambda: Arc(radius=unit*np.sqrt(2), start_angle=angle,
                                          angle=max(1e-6, turn.get_value()), arc_center=origin,
                                          color=VALUE_GREEN, stroke_width=3))
        self.add(trace)
        play(5, 1, turn.animate(rate_func=linear).set_value(2*np.pi))
        vector.clear_updaters()
        dot.clear_updaters()
        trace.clear_updaters()
        begin(6)
        circle_eq = formula(r"u_1^2+u_2^2", "=", "2", y=.68, color=VALUE_GREEN)
        a_tag = label("A", point(a)+.21*UP, QUERY_BLUE)
        u_tag.move_to(point(u)+.18*RIGHT+.21*DOWN)
        play(6, .82, TransformMatchingTex(total, circle_eq), FadeIn(a_tag), FadeIn(u_tag))
        begin(7)
        b = 2*a
        at_b = Circle(radius=.085, color=QUERY_BLUE, stroke_width=2.2).move_to(point(b))
        b_tag = label("B=2A", point(b)+.28*LEFT+.23*UP, QUERY_BLUE)
        second = arrow(b, QUERY_BLUE, 1.8)
        play(7, .35, FadeIn(at_b), FadeIn(b_tag), Create(second), vector.animate.set_stroke(width=2))
        # Offset the departure times so both collinear contractions stay visible.
        play(7, .62, Transform(vector, arrow(u, VALUE_GREEN, 2)))
        play(7, .96, Transform(second, arrow(u, VALUE_GREEN, 2)),
             Transform(at_b.copy(), dot.copy()))
        self.wait_until(scene_duration)
