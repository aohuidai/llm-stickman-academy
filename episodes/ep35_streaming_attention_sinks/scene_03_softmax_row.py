"""Eight-key example of deleting a term from the softmax denominator."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Brace, Circle, Create, DashedVMobject, Dot, DOWN, FadeIn, FadeOut,
    LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT,
    Text, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED, PAPER_BG, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene03SoftmaxRow(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_softmax_row")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        def tex(value, size=31, color=INK):
            return MathTex(value, color=color, font_size=size)

        def label(value):
            return Text(value, font=SANS_FONT, font_size=23, color=MUTED)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())

        self.add_section_header("EP 35 / 03", "删去分母中的一项")
        badge = make_paper_badge("Xiao et al.  /  Eq. (1)").shift(LEFT*.24 + DOWN*.06)
        query = VGroup(label("示例"), tex(r"q_7", 36, QUERY_BLUE), label("固定")).arrange(RIGHT, buff=.23)
        query.move_to((-6.05, 2.64, 0), aligned_edge=LEFT)
        formula = tex(r"p_i=\frac{e^{x_i}}{e^{x_0}+\sum_{j=1}^{7} e^{x_j}}", 38)
        formula.move_to((3.18, 2.40, 0))
        cells = VGroup(*(Rectangle(width=.65, height=.65, stroke_color=RULE_LINE,
                                   stroke_width=1.4, fill_color=CARD_BG, fill_opacity=1)
                         for _ in range(8))).arrange(RIGHT, buff=.035).move_to((-3.30, 1.39, 0))
        indices = VGroup(*(tex(str(j), 23, MUTED).next_to(c, UP, buff=.10)
                           for j, c in enumerate(cells)))
        frame = Rectangle(width=cells.width, height=cells.height, color=QUERY_BLUE,
                          stroke_width=2).move_to(cells)
        begin(0)
        self.add(frame, badge, query, formula)
        play(0, .68, ReplacementTransform(frame, cells), FadeIn(indices))
        scores = VGroup(*(tex(r"\ln 21" if j == 0 else "0", 24).move_to(c)
                          for j, c in enumerate(cells)))
        masses = VGroup(*(tex("21" if j == 0 else "1", 27, KEY_AMBER if j == 0 else INK)
                          .move_to(c) for j, c in enumerate(cells)))
        sticks = VGroup()
        for j, c in enumerate(cells):
            height = .50 if j == 0 else .50/21
            sticks.add(Rectangle(width=.46, height=height, stroke_width=0,
                                 fill_color=KEY_AMBER if j == 0 else QUERY_BLUE,
                                 fill_opacity=.82).move_to((c.get_x(), .49+height/2, 0)))
        stage = tex(r"x_i", 32).next_to(query, RIGHT, buff=.60)
        begin(1)
        play(1, .31, FadeIn(scores), FadeIn(stage))
        play(1, .85, Transform(scores, masses), Transform(stage, tex(r"e^{x_i}", 32).move_to(stage)),
             FadeIn(sticks))

        width = cells.width
        def stack(weights, y, original):
            segments = VGroup()
            for j, w in enumerate(weights):
                color = KEY_AMBER if original and j == 0 else QUERY_BLUE
                segments.add(Rectangle(width=width*w, height=.34, stroke_color=PAPER_BG,
                                       stroke_width=1.3, fill_color=color, fill_opacity=.85))
            return segments.arrange(RIGHT, buff=0).move_to((-3.30, y, 0))

        upper = stack([.75]+[1/28]*7, -.57, True)
        lower = stack([1/7]*7, -1.70, False)
        denom = tex("Z=21+7=28").move_to((cells.get_left()[0], .11, 0), aligned_edge=LEFT)
        unit = tex(r"\sum_i p_i=1", 27).move_to((cells.get_right()[0], .11, 0), aligned_edge=RIGHT)
        share = tex("3/4", 26, PAPER_BG).move_to(upper[0])
        def bracket(group, value):
            brace = Brace(group, DOWN, buff=.05, color=MUTED)
            return VGroup(brace, tex(value, 25).next_to(brace, DOWN, buff=.04))
        small = bracket(upper[1:], "1/28")
        large = bracket(lower, "1/7")
        begin(2)
        play(2, .40, FadeIn(denom), FadeIn(unit))
        play(2, .92, TransformFromCopy(sticks, upper), FadeIn(share), FadeIn(small))
        ghost = DashedVMobject(cells[0].copy().set_fill(opacity=0).set_stroke(MUTED, 1.7), num_dashes=18)
        mask = cells[0].copy().set_fill(PAPER_BG, 1).set_stroke(PAPER_BG, 2)
        begin(3)
        play(3, .64, FadeIn(mask), FadeIn(ghost), FadeOut(sticks[0]),
             Transform(denom, tex("Z=7").move_to(denom, aligned_edge=LEFT)))
        begin(4)
        play(4, .78, TransformFromCopy(upper[1:], lower), FadeIn(large))

        # One scene unit per coordinate interval in both directions (scaled equally).
        origin = np.array([1.46, -1.54, 0.])
        def point(x, y):
            return origin + 1.42*np.array([x, y, 0.])

        axes = VGroup()
        for tick in (.5, 1, 1.5, 2):
            axes.add(Line(point(tick, 0), point(tick, 2), color=RULE_LINE, stroke_width=1),
                     Line(point(0, tick), point(2, tick), color=RULE_LINE, stroke_width=1))
        for end in (point(2.25, 0), point(0, 2.25)):
            axes.add(Arrow(origin, end, buff=0, color=MUTED, stroke_width=2, tip_length=.10))
        colors = (QUERY_BLUE, KEY_AMBER, VALUE_GREEN)
        def vector(a, b, color):
            return Arrow(a, b, buff=0, color=color, stroke_width=3.3, tip_length=.13,
                         max_tip_length_to_length_ratio=.27)
        ends = [point(2, 0), point(0, 2), point(1, 1)]
        arrows = VGroup(*(vector(origin, end, col) for end, col in zip(ends, colors)))
        value_labels = VGroup(tex(r"\underbrace{(2,0)}_{\times 3}", 25, colors[0]).next_to(ends[0], UP, buff=.12),
                              tex(r"\underbrace{(0,2)}_{\times 3}", 25, colors[1]).next_to(ends[1], RIGHT),
                              tex("(1,1)", 27, colors[2]).next_to(ends[2], RIGHT))
        zero = Dot(origin, radius=.055, color=INK)
        zero_label = tex(r"v_0=(0,0)", 25).next_to(origin, DOWN, buff=.15)
        begin(5)
        play(5, .35, Create(axes), FadeIn(zero), FadeIn(zero_label))
        play(5, .95, LaggedStart(*(Create(a) for a in arrows), lag_ratio=.18), FadeIn(value_labels))

        def weighted_chain(z):
            vertices = [origin, point(6/z, 0), point(6/z, 6/z), point(7/z, 7/z)]
            return VGroup(*(vector(a, b, color) for a, b, color in zip(vertices, vertices[1:], colors)))
        old, new = point(.25, .25), point(1, 1)
        ring = Circle(radius=.066, stroke_width=2.5, color=VALUE_GREEN).move_to(old)
        old_label = tex("(0.25,0.25)", 25, VALUE_GREEN).next_to(old, UP, buff=.14).shift(LEFT*.48)
        begin(6)
        play(6, .62, Transform(arrows, weighted_chain(28)), FadeOut(value_labels))
        play(6, .92, Create(ring), FadeIn(old_label))
        marker = Dot(old, radius=.065, color=QUERY_BLUE)
        new_label = tex("(1.00,1.00)", 28, QUERY_BLUE).next_to(new, RIGHT, buff=.16)
        displacement = Arrow(old, new, buff=.095, color=QUERY_BLUE, tip_length=.12, stroke_width=2.6)
        begin(7)
        self.add(marker)
        play(7, .70, Transform(arrows, weighted_chain(7)), marker.animate.move_to(new), Create(displacement))
        play(7, .90, FadeIn(new_label))
        self.wait_until(scene_duration)
