"""Propagation from the tenth position through six local-attention layers."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Circle, Create, DOWN, FadeIn, FadeOut, GrowArrow, LaggedStart,
    LEFT, Line, MathTex, RIGHT, ReplacementTransform, Square, Text,
    TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, INK, KEY_AMBER, MUTED, PAPER_BG, RULE_LINE, SANS_FONT,
    VALUE_GREEN,
)


class Scene03ReceptiveField(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_receptive_field")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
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
        self.add_section_header("EP 17 / FIG. 2b", "沿层追踪一个来源")
        badge = make_paper_badge("Beltagy et al., 2020").shift(LEFT*.18 + UP*.03)

        def label(word):
            return Text(word, font=SANS_FONT, font_size=22, color=MUTED)

        def math(tex, size=24, color=INK):
            return MathTex(tex, font_size=size, color=color)

        def pos(i, layer):
            return np.array([-5.85 + .78*(i-1), -1.95 + .65*layer, 0])

        def node():
            return Circle(radius=.104, stroke_color=MUTED, stroke_width=2.1,
                          fill_color=PAPER_BG, fill_opacity=1).set_z_index(2)

        def fill(point):
            return point.set_fill(VALUE_GREEN, 1).set_stroke(VALUE_GREEN)

        rows, marks = [], []
        for layer in range(7):
            points = VGroup(*(node().move_to(pos(i, layer)) for i in range(1, 17)))
            axis = Line(pos(1, layer), pos(16, layer), color=RULE_LINE, stroke_width=1.8)
            rows.append(VGroup(axis, points))
            marks.append(math(str(layer)).next_to(points[0], LEFT, buff=.20))
        indices = VGroup(*(math(str(i), 22).next_to(p, DOWN, buff=.045)
                           for i, p in enumerate(rows[0][1], 1)))
        name = Text("Beltagy", font="Georgia", font_size=20, color=VALUE_GREEN)
        name.next_to(indices[9], DOWN, buff=.04)
        layer_key = math(r"\ell").move_to((-6.25, 2.4, 0))
        legend = VGroup(label("滑窗"), math("w=2", 31), fill(node()), label("可达"))
        legend.arrange(RIGHT, buff=.19).move_to((-4.52, 2.83, 0))
        example = label("示例").move_to((5.95, 2.85, 0))
        self.add(badge, legend, example, layer_key)

        begin(0)
        cell = Square(side_length=.28, stroke_color=VALUE_GREEN, fill_color=VALUE_GREEN,
                      fill_opacity=.7).move_to((-5.85 + 9.5*.28, 2.42 - 9.5*.28, 0))
        base = rows[0][1]
        self.add(cell)
        fill(base[9])
        play(0, .74, ReplacementTransform(cell, base[9]), Create(rows[0][0]),
             FadeIn(VGroup(*base[:9], *base[10:])), FadeIn(marks[0]), FadeIn(indices))
        play(0, .94, FadeIn(name))

        def arrow(i, j, layer):
            return Arrow(pos(i, layer), pos(j, layer+1), buff=.12, color=VALUE_GREEN,
                         stroke_width=2.5, tip_length=.095)

        begin(1)
        play(1, .45, TransformFromCopy(rows[0], rows[1]), FadeIn(marks[1]))
        fan = VGroup(*(arrow(10, j, 0) for j in (9, 10, 11)))
        play(1, .98, *(GrowArrow(a) for a in fan))
        begin(2)

        def activate(layer):
            return [p.animate.set_fill(VALUE_GREEN, 1).set_stroke(VALUE_GREEN)
                    for i, p in enumerate(rows[layer][1], 1) if abs(i-10) <= layer]

        play(2, .53, *activate(1))

        begin(3)
        play(3, .35, TransformFromCopy(rows[1], rows[2]), FadeIn(marks[2]))
        edges = VGroup(arrow(9, 8, 1), arrow(11, 12, 1),
                       *(Line(pos(i, 1), pos(i, 2), color=VALUE_GREEN, stroke_width=1.3)
                         for i in (9, 10, 11)))
        play(3, .76, Create(edges))
        play(3, .99, *activate(2))

        def ruler(lo, hi, layer):
            a, b = pos(lo, layer)+UP*.25, pos(hi, layer)+UP*.25
            return VGroup(*(Line(s, t, color=KEY_AMBER, stroke_width=2.2)
                            for s, t in ((a+DOWN*.09, a), (a, b), (b, b+DOWN*.09))))

        begin(4)
        ends = VGroup(ruler(8, 9, 2), ruler(11, 12, 2))
        span = ruler(8, 12, 2)
        count = math("12-8+1=5", 30, KEY_AMBER).next_to(span, LEFT, buff=.3).shift(DOWN*.14)
        play(4, .30, Create(ends))
        play(4, .82, ReplacementTransform(ends, span), FadeIn(count))

        begin(5)
        play(5, .15, FadeOut(span), FadeOut(count))
        play(5, .43, TransformFromCopy(rows[2], rows[3]), FadeIn(marks[3]))
        extensions = VGroup(arrow(8, 7, 2), arrow(12, 13, 2))
        full_span = ruler(7, 13, 3)
        metrics = VGroup(label("未触边"), label("跨度"), math(r"2\ell", 34),
                         label("点数"), math(r"2\ell+1", 34))
        metrics.arrange(RIGHT, buff=.20).next_to(full_span, UP, buff=.24)
        play(5, .78, Create(extensions), *activate(3), Create(full_span))
        play(5, .98, FadeIn(metrics))

        begin(6)
        play(6, .14, FadeOut(full_span), FadeOut(metrics))
        path = VGroup()
        for k in range(6):
            segment = Line(pos(10+k, k), pos(11+k, k+1), color=VALUE_GREEN,
                           stroke_width=4).set_z_index(1)
            path.add(segment)
            animations = [Create(segment)]
            if k >= 3:
                for j in range(10-k-1, 10+k+2):
                    fill(rows[k+1][1][j-1])
                animations.extend([FadeIn(rows[k+1]), FadeIn(marks[k+1])])
            play(6, .14+.13*(k+1), *animations)
        ring = Circle(radius=.165, color=VALUE_GREEN, stroke_width=2).move_to(pos(16, 6))
        play(6, .99, Create(ring))

        begin(7)
        diagram = VGroup(*rows, *marks, indices, name, fan, edges, extensions, path, ring, layer_key)
        play(7, .58, diagram.animate.scale(.48).move_to((-3.13, .10, 0)))
        endpoints = VGroup()
        for i, x in ((10, 1.25), (16, 5.52)):
            point = node().scale(1.8).move_to((x, .1, 0))
            endpoints.add(VGroup(point, math(str(i), 32).next_to(point, DOWN, buff=.12)))
        play(7, .88, TransformFromCopy(base[9], endpoints[0][0]),
             TransformFromCopy(ring, endpoints[1][0]), FadeIn(endpoints[0][1]),
             FadeIn(endpoints[1][1]))
        self.wait_until(scene_duration)
