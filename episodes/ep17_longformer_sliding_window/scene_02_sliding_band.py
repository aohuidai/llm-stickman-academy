"""Longformer Figure 2(b): count the directed scores of a local window."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Brace, Create, DashedVMobject, Dot, DOWN, FadeIn, FadeOut, LaggedStart,
    LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT, Square,
    SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, SANS_FONT,
)


class Scene02SlidingBand(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_sliding_band")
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
        self.add_section_header("EP 17 / FIG. 2b", "滑动窗口")
        badge = make_paper_badge("Beltagy et al., 2020 · Fig. 2(b)").shift(.3*LEFT + .12*UP)
        example = Text("示例", font=SANS_FONT, font_size=19, color=MUTED).move_to((6, 2.85, 0))

        def math(tex, size=32, color=INK):
            return MathTex(tex, font_size=size, color=color)

        side = .28

        def position(row, col):
            return np.array([-5.85 + (col-.5)*side, 2.42 - (row-.5)*side, 0])

        def cell(row, col):
            return Square(side, stroke_color=RULE_LINE, stroke_width=.85,
                          fill_color=QUERY_BLUE, fill_opacity=.38).move_to(position(row, col))

        matrix = VGroup(*(VGroup(*(cell(i, j) for j in range(1, 17))) for i in range(1, 17)))
        red = SurroundingRectangle(matrix, buff=0, color=ACCENT_RED, stroke_width=2)
        focus = SurroundingRectangle(matrix[9], buff=.01, color=QUERY_BLUE, stroke_width=2.6)
        index = math("10", 24, QUERY_BLUE).next_to(focus, LEFT, buff=.10)
        caption = math("n=16").move_to((2.95, 1.98, 0))
        self.add(matrix, red, badge, example, caption)
        begin(0)
        play(0, .85, FadeOut(red), Create(focus), FadeIn(index),
             *(r.animate.set_fill(opacity=.10) for r in matrix if r is not matrix[9]))

        def strip(count):
            return VGroup(*(Square(.65, stroke_color=KEY_AMBER, stroke_width=2,
                                   fill_color=KEY_AMBER, fill_opacity=.22)
                            for _ in range(count))).arrange(RIGHT, buff=.035)

        begin(1)
        active = VGroup(*(cell(10, j).set_fill(KEY_AMBER, .8) for j in (9, 10, 11)))
        ruler = strip(3).move_to((2.95, .85, 0))
        tick = Line(ruler[1].get_top(), ruler[1].get_top()+.19*UP, color=KEY_AMBER)
        def indices(first):
            return VGroup(*(math(str(first+k), 26).next_to(s, DOWN, buff=.14)
                            for k, s in enumerate(ruler)))
        labels = indices(9)
        window = math("w=2").move_to(caption)
        play(1, .45, matrix[9].animate.set_fill(opacity=.10), FadeIn(active))
        play(1, .91, TransformFromCopy(active, ruler), Create(tick), FadeIn(labels),
             ReplacementTransform(caption, window))

        begin(2)
        trace = active.copy().set_fill(opacity=.26)
        self.add(trace)
        play(2, .76, active.animate.shift(side*(RIGHT+DOWN)), focus.animate.shift(side*DOWN),
             Transform(index, math("11", 24, QUERY_BLUE).move_to(index).shift(side*DOWN)),
             Transform(labels, indices(10)))

        begin(3)
        play(3, .20, FadeOut(trace), FadeOut(active), FadeOut(focus), FadeOut(index))
        sweeps = []
        for i, row in enumerate(matrix):
            target = row.copy()
            for j, square in enumerate(target):
                if abs(i-j) <= 1:
                    square.set_fill(KEY_AMBER, .78)
                else:
                    square.set_fill(CARD_BG, .42)
            sweeps.append(Transform(row, target))
        play(3, .94, LaggedStart(*sweeps, lag_ratio=.25))

        begin(4)
        ghosts = VGroup(*(DashedVMobject(cell(i, j).set_fill(opacity=0)
                         .set_stroke(ACCENT_RED, 2), num_dashes=12) for i, j in [(1, 0), (16, 17)]))
        braces = VGroup(Brace(matrix[0][:2], UP, buff=.04, color=KEY_AMBER),
                        Brace(matrix[-1][-2:], DOWN, buff=.04, color=KEY_AMBER))
        play(4, .35, FadeIn(ghosts))
        play(4, .84, *(FadeOut(g, target_position=matrix[r][c].get_center())
                       for g, r, c in zip(ghosts, [0, -1], [0, -1])), Create(braces))

        begin(5)
        middle = strip(3).move_to((2.85, .36, 0))
        end = strip(2).next_to(middle, UP, buff=.28).align_to(middle, LEFT)
        factors = VGroup(math(r"\times 2").next_to(end, RIGHT, buff=.25),
                         math(r"\times 14").next_to(middle, RIGHT, buff=.25))
        count = math(r"2\times2+14\times3=46", 40).move_to((3, -1.05, 0))
        play(5, .44, FadeOut(tick), FadeOut(labels), FadeOut(window), Transform(ruler, middle),
             TransformFromCopy(matrix[0][:2], end), FadeIn(factors))
        play(5, .90, TransformFromCopy(VGroup(end, ruler, factors), count))

        begin(6)
        corner = VGroup(*(matrix[i][j] for i in (14, 15) for j in (14, 15)))
        zoom = corner.copy().scale(2.7).move_to((2.45, .63, 0))
        play(6, .31, FadeOut(VGroup(end, ruler, factors, braces)), TransformFromCopy(corner, zoom))
        pitch = side*2.7
        extra = VGroup(*(DashedVMobject(Square(pitch, stroke_width=3, color=ACCENT_RED)
                        .move_to(zoom[-1].get_center()+pitch*(dx*RIGHT+dy*DOWN)), num_dashes=16)
                         for dx, dy in [(1, 0), (0, 1), (1, 1)]))
        total = math("46+3=49", 40).move_to((3, -1.66, 0))
        play(6, .66, Create(extra), ReplacementTransform(count, total))
        play(6, .98, FadeOut(extra), FadeOut(zoom, target_position=corner.get_center()))

        begin(7)
        # Keep the difference ruler local to the final unit of sequence length.
        def point(n, c):
            return np.array([1.02+.40*(n-8), -1.52+.072*(c-22), 0])
        a, b, c = point(8, 22), point(16, 46), point(17, 49)
        origin = point(7, 18)
        axes = VGroup(Line(origin, point(19, 18)), Line(origin, point(7, 56))).set_stroke(MUTED, 1.4)
        axis_names = VGroup(math("n", 28).next_to(axes[0], RIGHT), math("C", 28).next_to(axes[1], UP))
        rule = math("C=3n-2", 36).move_to((3, 1.85, 0))
        labels = VGroup(math("(8,22)", 24).next_to(a, RIGHT, buff=.13).shift(.10*DOWN),
                        math("(16,46)", 24).next_to(b, LEFT, buff=.14).shift(.18*UP),
                        math("(17,49)", 24).next_to(c, UP, buff=.14))
        marks = VGroup(*(Dot(p, radius=.055, color=QUERY_BLUE) for p in (a, b, c)))
        elbow = point(17, 46)
        diff = VGroup(Line(b, elbow), Line(elbow, c)).set_stroke(ACCENT_RED, 2.4)
        mid = (elbow+c)/2
        leader = Line(mid, mid+.52*RIGHT, color=ACCENT_RED, stroke_width=1.1)
        numbers = VGroup(math("1", 25, ACCENT_RED).next_to(diff[0], DOWN, buff=.10),
                         math("3", 25, ACCENT_RED).next_to(leader, RIGHT, buff=.07))
        play(7, .32, ReplacementTransform(total, rule), Create(axes), FadeIn(axis_names))
        play(7, .62, Create(Line(a, b, color=QUERY_BLUE)), FadeIn(marks[:2]), FadeIn(labels[:2]))
        play(7, .94, Create(Line(b, c, color=QUERY_BLUE)), FadeIn(marks[2]), FadeIn(labels[2]),
             Create(diff), Create(leader), FadeIn(numbers))
        self.wait_until(scene_duration)
