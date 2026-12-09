"""A single preference pair and its shared DPO descent coefficient."""
import json
import math
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Axes, Circle, DashedLine, DecimalNumber, Dot, DOWN, FadeIn, LEFT,
    Line, MathTex, Rectangle, ReplacementTransform, RIGHT, Text, TransformFromCopy,
    UP, ValueTracker, VGroup, always_redraw,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene04GradientWeight(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_gradient_weight")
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
        self.add_section_header("EP 08", "梯度权重")
        badge = make_paper_badge("Rafailov et al., 2023 · §4").shift(LEFT * .20 + UP * .04)

        def tex(expression, size=32, color=INK):
            return MathTex(expression, font_size=size, color=color)

        def label(word, color=INK):
            return Text(word, font=SANS_FONT, font_size=22, color=color)

        extent = math.log(3)
        delta = ValueTracker(extent)
        complement = ValueTracker(0)

        def sigmoid(x):
            return 1 / (1 + math.exp(-x))

        def ordinate(x):
            p = sigmoid(x)
            return p + complement.get_value() * (1 - 2*p)

        # Both tracks use the same fixed 0..1 scale and a frozen midpoint.
        left, width = -5.45, 2.48
        tracks = VGroup()
        bars = VGroup()
        for y, index, color, sign in [(1.25, "w", VALUE_GREEN, 1), (-.35, "l", ACCENT_RED, -1)]:
            row = tex("y_"+index, color=color).move_to((-5.94, y, 0))
            track = Rectangle(width=width, height=.24, stroke_color=RULE_LINE, stroke_width=1,
                              fill_color=CARD_BG, fill_opacity=1).move_to((left+width/2, y, 0))
            ref = DashedLine((left+width/2, y-.26, 0), (left+width/2, y+.28, 0),
                             dash_length=.065, color=KEY_AMBER, stroke_width=2).set_z_index(3)
            tracks.add(row, track, ref)

            def fill(y=y, sign=sign, color=color):
                length = width * sigmoid(sign*delta.get_value())
                body = Rectangle(width=length, height=.22, stroke_width=0, fill_color=color,
                                 fill_opacity=.88).move_to((left+length/2, y, 0))
                group = VGroup(body)
                if sign < 0:
                    for offset in np.arange(.03, length-.11, .15):
                        group.add(Line((left+offset, y-.10, 0), (left+offset+.11, y+.10, 0),
                                       color=PAPER_BG, stroke_width=1))
                return group
            number = DecimalNumber(sigmoid(sign*extent), num_decimal_places=2, font_size=29,
                                   color=color).move_to((-2.55, y, 0))
            number.add_updater(lambda m, s=sign: m.set_value(sigmoid(s*delta.get_value())))
            bars.add(always_redraw(fill), number)
        check = tex(r"\checkmark", 23, VALUE_GREEN).next_to(tracks[0], LEFT, buff=.045)
        legend = VGroup(label("示例"), tex(r"\beta=1", 27)).arrange(RIGHT, buff=.18)
        legend.move_to((-5.52, 2.62, 0))
        ref_key = VGroup(label("参考", KEY_AMBER), tex("0.50", 26, KEY_AMBER)).arrange(RIGHT, buff=.10)
        ref_key.move_to((-3.10, 2.62, 0))

        axes = Axes(x_range=[-3, 3, 1], y_range=[0, 1, .25], x_length=6.05, y_length=2.95,
                    tips=False, axis_config={"include_ticks": False, "color": MUTED, "stroke_width": 1.5},
                    y_axis_config={"include_tip": False})
        axes.move_to((2.48, .38, 0))
        # Place ordinate ticks at the left edge so projections remain legible at delta=0.
        def tick(x, y, value, direction):
            pos = axes.c2p(x, y)
            return tex(value, 25, MUTED).next_to(pos, direction, buff=.11)
        ticks = VGroup(*(tick(x, 0, t, DOWN) for x, t in [(-extent, r"-\log 3"), (0, "0"), (extent, r"\log 3")]),
                       *(tick(-3, y, t, LEFT) for y, t in [(.25, "0.25"), (.5, "0.50"), (.75, "0.75")]),
                       tex(r"\Delta_\theta", 29).next_to(axes.x_axis, RIGHT, buff=.13))
        side = Line(axes.c2p(-3, 0), axes.c2p(-3, 1), color=RULE_LINE, stroke_width=1.3)
        frame = VGroup(axes, side, ticks)
        def heading(word, expression, color):
            return VGroup(label(word, color), tex(expression, 30, color)).arrange(RIGHT, buff=.23).move_to((2.4, 2.62, 0))
        title = heading("胜出概率", r"p_\theta=\sigma(\Delta_\theta)", QUERY_BLUE)
        weight_title = heading("梯度权重", r"w=\sigma(-\Delta_\theta)", HEAD_PLUM)
        def curve_color():
            return HEAD_PLUM if complement.get_value() > 0 else QUERY_BLUE
        curve = always_redraw(lambda: axes.plot(ordinate, x_range=[-3, 3, .12],
                                                color=curve_color(), stroke_width=3))
        def projections():
            x = delta.get_value()
            y = ordinate(x)
            point = axes.c2p(x, y)
            return VGroup(*(DashedLine(start, point, color=KEY_AMBER, stroke_width=1.7, dash_length=.085)
                            for start in (axes.c2p(-3, y), axes.c2p(x, 0))),
                          Dot(point, radius=.069, color=curve_color()))
        marker = always_redraw(projections)
        begin(0)
        self.add_to_stage(badge, legend, ref_key, tracks, bars, check, frame, title, curve, marker)
        self.wait_until(beats[0]["start"] + .29 * beats[0]["duration_ms"]/1000)
        play(0, .81, delta.animate.set_value(-extent))

        begin(1)
        play(1, .24, frame.animate.scale(.82).move_to((2.37, 1.10, 0)))
        formula = MathTex(r"-\nabla\ell=", r"\beta w", "(", r"\nabla\log\pi_w",
                          "-", r"\nabla\log\pi_l", ")", font_size=42, color=INK)
        for i, color in [(1, HEAD_PLUM), (3, VALUE_GREEN), (5, ACCENT_RED)]:
            formula[i].set_color(color)
        formula.move_to((2.30, -1.90, 0))
        play(1, .54, FadeIn(formula))
        center = np.array([-4.19, .45, 0])
        hub = VGroup(Circle(radius=.17, stroke_width=1.7, color=HEAD_PLUM,
                            fill_color=PAPER_BG, fill_opacity=1), tex("w", 24, HEAD_PLUM)).move_to(center)
        tails = [center + [0, .41, 0], center - [0, .41, 0]]
        stem = Line(tails[1], tails[0], color=HEAD_PLUM, stroke_width=1.6)
        def arrows():
            w = sigmoid(-delta.get_value())
            return VGroup(*(Arrow(tail, tail + direction*2.18*w, buff=0, color=color, stroke_width=3,
                                  tip_length=.13) for tail, direction, color in
                           zip(tails, (RIGHT, LEFT), (VALUE_GREEN, ACCENT_RED))))
        pair = always_redraw(arrows)
        play(1, .79, FadeIn(stem), TransformFromCopy(formula[1], hub))
        self.add(pair)
        begin(2)
        play(2, .19, ReplacementTransform(title, weight_title))
        play(2, .45, complement.animate.set_value(1))
        play(2, .93, delta.animate.set_value(0))
        begin(3)
        rings = VGroup(*(Circle(radius=.052, stroke_width=1.6, color=MUTED,
                                fill_color=PAPER_BG, fill_opacity=1).move_to(a.get_end()) for a in pair))
        play(3, .09, FadeIn(rings))
        play(3, .60, delta.animate.set_value(extent))
        self.wait_until(scene_duration)
