"""A single bias-free ReLU channel on an equal-scale input slice."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Circle, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, LEFT, Line,
    MathTex, Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle,
    TransformFromCopy, UP, ValueTracker, VGroup, VMobject, always_redraw,
)

from academy_ui.components import make_formula_card, make_paper_badge, make_token_pill
from academy_ui.theme import AcademicScene, INK, MUTED, PAPER_BG, QUERY_BLUE, RULE_LINE


class Scene01ReluPlane(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_relu_plane")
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

        self.add_section_header("EP 14 / EQ. 2", "一条通道的分界线")
        badge = make_paper_badge("Shazeer, 2020").shift(LEFT * .23 + UP * .10)
        example = make_token_pill("示例", accent=MUTED, font_size=19).move_to((-5.8, 2.75, 0))
        blue = QUERY_BLUE

        def tex(value, size=30, color=INK):
            return MathTex(value, font_size=size, color=color)

        def p(x, y):
            return np.array([-3.5 + .82*x, .02 + .82*y, 0])

        def q(x, y):
            return np.array([3.45 + .94*x, -1.30 + .94*y, 0])

        def stroke(a, b, color=MUTED, width=1.5):
            return Line(a, b, color=color, stroke_width=width)

        frame = Rectangle(width=4.10, height=4.10, color=RULE_LINE, stroke_width=1.4,
                          fill_color=PAPER_BG, fill_opacity=1).move_to(p(0, 0)).set_z_index(-3)
        lattice = VGroup()
        for k in (-2, -1, 1, 2):
            lattice.add(stroke(p(k, -2.5), p(k, 2.5), RULE_LINE, .8),
                        stroke(p(-2.5, k), p(2.5, k), RULE_LINE, .8))
        axes = VGroup(stroke(p(-2.5, 0), p(2.5, 0)), stroke(p(0, -2.5), p(0, 2.5)),
                      tex("x_1").next_to(p(2.5, 0), RIGHT, buff=.09),
                      tex("x_2").next_to(p(0, 2.5), UP, buff=.08))
        for k in (-2, 0, 2):
            axes.add(tex(str(k), 20, MUTED).next_to(p(k, -2.5), DOWN, buff=.06))
        x, y = ValueTracker(2), ValueTracker(1)
        point = VGroup(Circle(radius=.13, color=INK, stroke_width=2),
                       Dot(radius=.065, color=INK)).set_z_index(5)
        point.add_updater(lambda m: m.move_to(p(x.get_value(), y.get_value())), call_updater=True)
        initial = tex("(2,1)", 25).next_to(point, UP+LEFT, buff=.06)
        begin(0)
        play(0, .38, FadeIn(frame), Create(lattice), FadeIn(axes), FadeIn(example), FadeIn(badge))
        play(0, .82, FadeIn(point), FadeIn(initial))

        formula = make_formula_card([r"\mathrm{FFN}_{\mathrm{ReLU}}(x,W_1,W_2)",
                                     "=", r"\max(xW_1,0)", "W_2"], {2: blue}, font_size=31)
        formula.scale_to_fit_width(5.75).move_to((3.35, 1.84, 0))
        column = tex(r"(W_1)_{:,1}=\begin{pmatrix}1\\0\end{pmatrix}", 32, blue)
        column.move_to((2.12, .65, 0))
        box = SurroundingRectangle(column, color=blue, stroke_width=1.4, buff=.12)
        projection = tex("z=x_1", 34, blue).next_to(box, RIGHT, buff=.48)
        normal = Arrow(p(0, 0), p(1, 0), buff=0, color=blue, stroke_width=4)
        begin(1)
        play(1, .52, FadeIn(formula), FadeIn(column), Create(box))
        play(1, .92, TransformFromCopy(column, normal), FadeIn(projection))

        scan = DashedLine(p(-2.5, 1), p(2.5, 1), color=MUTED, dash_length=.09)
        foot = always_redraw(lambda: Dot(p(x.get_value(), 0), radius=.047, color=blue))
        drop = always_redraw(lambda: stroke(p(x.get_value(), 0), p(x.get_value(), y.get_value()), blue))
        axis = stroke(q(-2.5, 0), q(2.5, 0))
        ticks = VGroup(*(tex(str(k), 23).next_to(q(k, 0), DOWN, buff=.12) for k in (-2, 0, 2)))
        axis_name = tex("z", 28).next_to(axis, RIGHT, buff=.09)

        def signed_arrow():
            v = x.get_value()
            if abs(v) < .015:
                return Dot(q(0, 0), radius=.025, color=blue)
            return Arrow(q(0, 0), q(v, 0), buff=0, color=blue, stroke_width=4)

        segment = always_redraw(signed_arrow)
        begin(2)
        play(2, .20, FadeOut(initial), Create(scan), FadeIn(foot), FadeIn(drop),
             Create(axis), FadeIn(ticks), FadeIn(axis_name), FadeIn(segment))
        play(2, .52, x.animate.set_value(0))
        origin = foot.copy().clear_updaters()
        play(2, 1, x.animate.set_value(-2))

        boundary = VGroup(*(stroke(p(0, 0), p(0, k), INK, 2.3) for k in (-2.5, 2.5)))
        crossing = Circle(radius=.08, color=INK, stroke_width=2, fill_color=PAPER_BG,
                          fill_opacity=1).move_to(p(0, 1))
        zero = tex("x_1=0", 24).next_to(p(0, -1.7), LEFT, buff=.11)
        begin(3)
        play(3, .75, TransformFromCopy(origin, boundary), FadeIn(crossing), FadeIn(zero))

        strips = VGroup()
        for left in np.linspace(0, 2.5, 50, endpoint=False):
            strips.add(Rectangle(width=.82*.05+.002, height=4.10, stroke_width=0,
                                 fill_color=blue, fill_opacity=.42*(left+.025)/2.5)
                       .move_to(p(left+.025, 0)))
        strips.set_z_index(-2)
        response = tex(r"h_1=\max(z,0)", 38, blue).move_to((3.45, 1.74, 0))
        curve_dot = Dot(q(-2, 0), radius=.075, color=blue).set_z_index(3)
        begin(4)
        segment.clear_updaters()
        play(4, .45, FadeOut(formula), FadeOut(box), FadeOut(column), FadeOut(projection))
        play(4, .92, ReplacementTransform(segment, curve_dot), FadeIn(strips), FadeIn(response))

        def trace():
            v = x.get_value()
            points = [q(-2, 0), q(min(0, v), 0), q(v, max(v, 0))]
            return VMobject(color=blue, stroke_width=4).set_points_as_corners(points)

        curve = always_redraw(trace)
        height = always_redraw(lambda: stroke(q(x.get_value(), 0),
                                               q(x.get_value(), max(x.get_value(), 0)), MUTED))
        curve_dot.add_updater(lambda m: m.move_to(q(x.get_value(), max(0, x.get_value()))))
        vertical = stroke(q(0, 0), q(0, 2.65))
        begin(5)
        self.add(curve, height)
        play(5, .16, Create(vertical))
        play(5, 1, x.animate.set_value(2))

        readout = tex("2.00", 29, blue).next_to(curve_dot, UP, buff=.12)
        begin(6)
        play(6, .45, y.animate.set_value(0), FadeIn(readout))
        play(6, .92, y.animate.set_value(1))

        other = crossing.copy().move_to(p(2, 0)).set_z_index(4)
        source = tex("x", 32).move_to((1.35, 2.1, 0))
        branch = Arrow(source.get_right(), response.get_left(), buff=.09, color=blue, stroke_width=2)
        empty = Arrow(source.get_right(), (2.72, 2.65, 0), buff=.09, color=MUTED, stroke_width=2)
        empty.tip.set_fill(PAPER_BG, opacity=1).set_stroke(MUTED, width=1.5)
        begin(7)
        play(7, .45, FadeIn(other), FadeIn(source), Create(branch))
        play(7, .85, TransformFromCopy(branch, empty))
        self.wait_until(scene_duration)
