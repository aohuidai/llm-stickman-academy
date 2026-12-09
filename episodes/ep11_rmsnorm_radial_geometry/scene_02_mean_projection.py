"""Orthogonal mean removal on a single two-feature row."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arc, Arrow, Circle, Create, DashedLine, Dot, FadeIn, FadeOut, Line,
    MathTex, Rectangle, Transform, TransformFromCopy, VGroup, ValueTracker,
    VMobject, always_redraw, there_and_back, UP, LEFT, RIGHT, DOWN,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED, QUERY_BLUE, RULE_LINE,
    VALUE_GREEN,
)


class Scene02MeanProjection(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_mean_projection")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            b = beats[i]
            self.play_timed(b["start"] + fraction * (b["end"] - b["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())

        self.add_section_header("EP 11 / 02", "减均值的几何落点")
        badge = make_paper_badge("Zhang & Sennrich, 2019").shift(.24*LEFT)

        def p(x, y):
            return np.array([-3.30 + .55*x, .05 + .55*y, 0])

        def tex(s, size=32, color=INK):
            return MathTex(s, font_size=size, color=color)

        def arrow(start, end, color, width=4):
            return Arrow(start, end, buff=0, color=color, stroke_width=width,
                         tip_length=.15, max_tip_length_to_length_ratio=.22)

        o, a, b, c = p(0, 0), p(3, 1), p(6, 2), p(1, -1)
        axes = VGroup(arrow(p(-5, 0), p(6.8, 0), MUTED, 1.6),
                      arrow(p(0, -4), p(0, 4.9), MUTED, 1.6))
        for i in range(-4, 7):
            axes.add(Line(p(i, -.07), p(i, .07), color=MUTED, stroke_width=1))
        for i in range(-3, 5):
            axes.add(Line(p(-.07, i), p(.07, i), color=MUTED, stroke_width=1))
        axes.add(tex("x", 25).next_to(axes[0].get_end(), DOWN, buff=.08),
                 tex("y", 25).next_to(axes[1].get_end(), LEFT, buff=.10))
        vector = arrow(o, b, QUERY_BLUE).set_z_index(3)
        a_label = tex("A=(3,1)", 28, QUERY_BLUE).next_to(a, RIGHT, buff=.15)
        ring = Circle(radius=.07, color=QUERY_BLUE, stroke_width=2).move_to(a)
        title = tex(r"\mathrm{LayerNorm}\quad (2)", 33).move_to((3.72, 2.66, 0))
        xs = (2.58, 4.86)

        def cells(values, y, color):
            row = VGroup()
            for x, value in zip(xs, values):
                plate = Rectangle(width=1.54, height=.62, color=color, stroke_width=1.5,
                                  fill_color=CARD_BG, fill_opacity=1).move_to((x, y, 0))
                row.add(VGroup(plate, tex(value, 33, color).move_to(plate)))
            return row

        inputs = cells(("3", "1"), 1.88, QUERY_BLUE)
        doubled = cells(("6", "2"), 1.88, QUERY_BLUE)
        self.add(axes, ring, vector, doubled, badge)
        begin(0)
        play(0, .78, Transform(vector, arrow(o, a, QUERY_BLUE).set_z_index(3)),
             Transform(doubled, inputs), FadeIn(title), FadeIn(a_label))

        mean = tex(r"\mu=\frac{3+1}{2}=2", 34, KEY_AMBER).move_to((3.72, .88, 0))
        feeds = VGroup(*(Line(box.get_bottom(), mean.get_corner(side+UP)+.05*UP,
                              color=RULE_LINE, stroke_width=2)
                         for box, side in zip(inputs, (LEFT, RIGHT))))
        outputs = cells(("3-2", "1-2"), -.14, KEY_AMBER)
        branches = VGroup(*(arrow(mean.get_corner(side+DOWN)+.05*DOWN, box.get_top(),
                                  KEY_AMBER, 2) for box, side in zip(outputs, (LEFT, RIGHT))))
        begin(1)
        play(1, .48, Create(feeds), FadeIn(mean))
        play(1, .94, Create(branches), TransformFromCopy(doubled, outputs))

        diagonal = DashedLine(p(-3.7, -3.7), p(4.3, 4.3), color=MUTED, stroke_width=1.5)
        diag_label = tex("y=x", 25, MUTED).next_to(diagonal.get_end(), RIGHT, buff=.1)
        shift = arrow(a, c, KEY_AMBER, 3)
        corner = p(3, -1)
        legs = VGroup(*(DashedLine(u, v, color=KEY_AMBER, stroke_width=1.6)
                        for u, v in ((a, corner), (corner, c))))
        delta = tex("(-2,-2)", 26, KEY_AMBER).next_to(corner, RIGHT, buff=.12)
        begin(2)
        play(2, .38, Create(diagonal), FadeIn(diag_label))
        play(2, .94, Create(shift), Create(legs), FadeIn(delta))

        green = arrow(o, c, VALUE_GREEN).set_z_index(3)
        c_label = tex("C=(1,-1)", 28, VALUE_GREEN).next_to(c, DOWN+LEFT, buff=.16)
        begin(3)
        play(3, .88, Transform(vector, green), ring.animate.set_opacity(.5),
             Transform(outputs, cells(("1", "-1"), -.14, VALUE_GREEN)), FadeIn(c_label))

        zero = Line(p(-4.1, 4.1), p(4.1, -4.1), color=VALUE_GREEN, stroke_width=2)
        zero_label = tex("x+y=0", 26, VALUE_GREEN).next_to(zero.get_start(), UP, buff=.12)
        square = VMobject(color=VALUE_GREEN, stroke_width=2).set_points_as_corners(
            [c + .12*(RIGHT+DOWN), c+.24*RIGHT, c+.12*(RIGHT+UP)])
        begin(4)
        play(4, .82, FadeOut(legs), FadeOut(delta), Create(zero), FadeIn(zero_label),
             Create(square))

        offset = ValueTracker(0)
        def ghost_tip():
            return a + offset.get_value()*(RIGHT+UP)

        ghost = always_redraw(lambda: Dot(ghost_tip(), radius=.065, color=QUERY_BLUE))
        guide = always_redraw(lambda: DashedLine(c, ghost_tip(), dash_length=.09,
                                                 color=KEY_AMBER, stroke_width=2.8))
        begin(5)
        play(5, .17, FadeOut(shift), FadeIn(guide), FadeIn(ghost))
        play(5, .91, offset.animate(rate_func=there_and_back).set_value(.87))

        sigma = tex(r"\sigma=\sqrt{\frac{1^2+(-1)^2}{2}}=1", 34).move_to((3.72, -1.18, 0))
        gain = tex("g=(1,1)", 26, MUTED).next_to(sigma, DOWN, buff=.14)
        begin(6)
        play(6, .66, TransformFromCopy(outputs, sigma))
        play(6, .95, FadeIn(gain))

        angle = np.arctan2(1, 3)
        arc = Arc(radius=.44, start_angle=-np.pi/4, angle=angle+np.pi/4,
                  arc_center=o, color=KEY_AMBER, stroke_width=3)
        begin(7)
        play(7, .52, FadeOut(guide), FadeOut(ghost), FadeIn(arrow(o, a, QUERY_BLUE)))
        play(7, .88, Create(arc))
        self.wait_until(scene_duration)
