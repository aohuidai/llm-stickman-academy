"""Symmetric INT8 quantization, viewed on the original activation axis."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, LEFT, Line,
    MathTex, Rectangle, RIGHT, SurroundingRectangle, Transform,
    TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, INK, KEY_AMBER, MUTED,
    QUERY_BLUE, RULE_LINE, VALUE_GREEN,
)


class Scene02IntegerGrid(AcademicScene):
    scene_id = "scene_02_integer_grid"

    def construct(self):
        folder = Path(__file__).parent
        audio_dir = folder / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == self.scene_id)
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

        self.add_section_header("EP 29 / 02", "整数刻度")
        badge = make_paper_badge("LLM.int8()  /  Dettmers et al., 2022").shift(.25*LEFT + .10*UP)
        self.add(badge)
        example = json.loads((folder / "paper_brief.json").read_text("utf-8-sig"))["running_example"]
        values = np.array(example["X"][0])
        delta = np.max(np.abs(values)) / 127
        codes = np.rint(values / delta).astype(int)
        colors = (QUERY_BLUE, VALUE_GREEN, ACCENT_RED, INK)

        def tex(value, size=32, color=INK):
            return MathTex(value, font_size=size, color=color)

        cells = VGroup(*(Rectangle(width=1.6, height=.70, stroke_color=RULE_LINE,
                                  stroke_width=1.3, fill_color=CARD_BG, fill_opacity=1)
                         for _ in values)).arrange(RIGHT, buff=.03).set_y(1.65)

        def digits(numbers):
            return VGroup(*(tex(f"{n:g}", 38, c).move_to(cell)
                            for n, c, cell in zip(numbers, colors, cells)))

        row = digits(values)
        def row_name(code=False):
            return tex(r"Q(X_{1,:})" if code else r"X_{1,:}", 33).next_to(cells, LEFT, buff=.38)

        name = row_name()
        frame = SurroundingRectangle(cells[2], buff=.045, color=ACCENT_RED, stroke_width=2.7)
        maximum = tex(r"m=64", 29, ACCENT_RED).next_to(frame, UP, buff=.13)
        y, span = -.53, 5.32

        def point(x):
            return np.array([x, y, 0.])

        def tick(x, h=.12):
            return Line(point(x)-UP*h, point(x)+UP*h, color=MUTED, stroke_width=2)

        axis = Line(point(-span), point(span), color=INK, stroke_width=2.2)
        major = VGroup(*(tick(x) for x in (-span, 0, span)))
        def axis_labels(labels):
            return VGroup(*(tex(label, 30).next_to(t, DOWN, buff=.13)
                            for label, t in zip(labels, major)))

        labels = axis_labels(("-64", "0", "64"))
        begin(0)
        play(0, .40, FadeIn(cells), FadeIn(row), FadeIn(name))
        play(0, .85, Create(frame), FadeIn(maximum), Create(axis), FadeIn(major), FadeIn(labels))

        begin(1)
        mapping = VGroup(*(tex(s, 31, QUERY_BLUE).next_to(labels[k], DOWN, buff=.27)
                           for k, s in ((0, r"-64\mapsto-127"), (2, r"64\mapsto127"))))
        play(1, .78, TransformFromCopy(labels[0], mapping[0]), TransformFromCopy(labels[2], mapping[1]))

        begin(2)
        near = VGroup(*(tick(s*span/127, .17).set_color(KEY_AMBER) for s in (-1, 1)))
        step = tex(r"\Delta=\frac{64}{127}\approx0.504", 35, KEY_AMBER).set_y(-1.81)
        self.add(near)
        play(2, .78, near[0].animate.shift(LEFT*span*(1-1/127)),
             near[1].animate.shift(RIGHT*span*(1-1/127)),
             Transform(labels, axis_labels((r"-\Delta", "0", r"+\Delta"))),
             FadeOut(mapping), FadeOut(frame), FadeOut(maximum), FadeIn(step))

        begin(3)
        xs = span*values[:2]/delta
        origins = [point(x)+UP*h for x, h in zip(xs, (.62, 1.02))]
        def needle(i, x):
            return Arrow(origins[i], point(x), buff=0, color=colors[i], stroke_width=2.4,
                         tip_length=.13, max_tip_length_to_length_ratio=.22)

        pins = VGroup(*(needle(i, x) for i, x in enumerate(xs)))
        anchors = VGroup(*(Dot(p, radius=.041, color=c) for p, c in zip(origins, colors)))
        fractions = VGroup(*(tex(s, 31, colors[i]).next_to(anchors[i], UP, buff=.07)
                             for i, s in enumerate((r"1/8", r"1/4"))))
        play(3, .77, *(TransformFromCopy(row[i], fractions[i]) for i in range(2)),
             FadeIn(anchors), Create(pins))

        begin(4)
        band = Rectangle(width=span, height=.42, stroke_width=0, fill_color=KEY_AMBER,
                         fill_opacity=.13).move_to(point(0)).set_z_index(-1)
        bounds = VGroup()
        for sign in (-1, 1):
            p = point(sign*span/2)
            dash = DashedLine(p+UP*.22, p+DOWN*.36, dash_length=.055, color=KEY_AMBER)
            end = p + sign*RIGHT*.37 + DOWN*.58
            leader = Line(dash.get_end(), end, color=KEY_AMBER, stroke_width=1.2)
            label = tex(("-" if sign < 0 else "+") + "32/127", 27, KEY_AMBER)
            bounds.add(VGroup(dash, leader, label.next_to(end, DOWN, buff=.05)))
        play(4, .73, FadeIn(band), Create(bounds))
        self.bring_to_front(pins, anchors, fractions)

        begin(5)
        merged = tex(r"q(1/8)=q(1/4)=0", 35, QUERY_BLUE).move_to(step)
        play(5, .78, *(Transform(pins[i], needle(i, 0)) for i in range(2)),
             Transform(row, digits(codes)), Transform(name, row_name(True)), Transform(step, merged))

        begin(6)
        play(6, .68, Transform(step, tex(r"0\cdot\Delta=0", 37).move_to(step)))

        begin(7)
        play(7, .52, FadeOut(band), FadeOut(bounds), FadeOut(pins), FadeOut(anchors),
             FadeOut(fractions), FadeOut(near), Transform(labels, axis_labels(("-64", "0", "64"))),
             Transform(row, digits(values)), Transform(name, row_name()), FadeOut(step))
        index = tex("k=3", 37, ACCENT_RED).set_y(-1.81)
        play(7, .88, Create(frame), TransformFromCopy(row[2], index))
        self.wait_until(scene_duration)
