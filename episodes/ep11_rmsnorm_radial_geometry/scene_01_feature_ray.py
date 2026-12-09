"""A token's feature row and the RMS of two points on its positive ray."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arc, Arrow, Circle, Create, DashedLine, DOWN, FadeIn, FadeOut,
    GrowArrow, LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT,
    SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup, VMobject,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, SANS_FONT,
)


class Scene01FeatureRay(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_feature_ray")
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
        self.add_section_header("EP 11 / RMSNorm", "同一条射线上的两个输入")
        badge = make_paper_badge("Zhang & Sennrich, 2019").shift(.23 * LEFT + .12 * UP)

        def label(s, size=23):
            return Text(s, font=SANS_FONT, font_size=size, color=MUTED)

        def math(s, color=INK, size=34):
            return MathTex(s, color=color, font_size=size)

        def cells(values, color=QUERY_BLUE):
            result = VGroup()
            for value in values:
                box = Rectangle(width=.74, height=.58, color=color, stroke_width=1.4,
                                fill_color=color, fill_opacity=.10)
                result.add(VGroup(box, math(value, color)))
            return result.arrange(RIGHT, buff=.06)

        field = VGroup(*(Rectangle(width=.49, height=.64, color=QUERY_BLUE, stroke_width=1,
                                   fill_color=QUERY_BLUE, fill_opacity=opacity)
                         for opacity in (.12, .28, .46, .18, .36, .22, .53, .14, .32, .42)))
        field.arrange(RIGHT, buff=.04).move_to((-3.1, .4, 0))
        frame = SurroundingRectangle(field, buff=.09, color=QUERY_BLUE, stroke_width=2)
        token = label("词元特征").next_to(frame, UP, buff=.22).align_to(frame, LEFT)
        tag = label("Transformer").move_to((6.30, 2.76, 0), aligned_edge=RIGHT)
        begin(0)
        play(0, .42, FadeIn(token), FadeIn(field), FadeIn(tag), FadeIn(badge))
        play(0, .83, Create(frame))

        origin = np.array([-3.30, .05, 0])
        def point(x, y):
            return origin + .55 * np.array([x, y, 0])

        a, b = point(3, 1), point(6, 2)
        axes = VGroup()
        for start, end in ((point(-4.6, 0), point(7, 0)), (point(0, -3.6), point(0, 4.15))):
            axes.add(Arrow(start, end, buff=0, tip_length=.12, stroke_width=2, color=MUTED))
        for k in range(-4, 7):
            if k:
                axes.add(Line(point(k, -.09), point(k, .09), color=MUTED, stroke_width=1.4))
        for k in (-3, -2, -1, 1, 2, 3, 4):
            axes.add(Line(point(-.09, k), point(.09, k), color=MUTED, stroke_width=1.4))
        pair = cells(("3", "1")).move_to((-4.8, 1.8, 0))
        variable = math("a=", QUERY_BLUE).next_to(pair, LEFT, buff=.12)
        example = label("示例").move_to((-6.30, 2.75, 0), aligned_edge=LEFT)
        axis_values = VGroup(math("3", QUERY_BLUE, 27).next_to(point(3, 0), DOWN, buff=.10),
                             math("1", QUERY_BLUE, 27).next_to(point(0, 1), LEFT, buff=.11))
        leads = VGroup(
            VMobject().set_points_as_corners([pair[0].get_bottom(), (-5.2, 1.25, 0),
                                              (-1.65, 1.25, 0), point(3, 0)]),
            Line(pair[1].get_bottom(), point(0, 1)),
        ).set_stroke(QUERY_BLUE, width=1.6, opacity=.55)
        begin(1)
        play(1, .50, ReplacementTransform(VGroup(field, frame), pair), FadeOut(token),
             FadeIn(variable), FadeIn(example))
        play(1, .96, Create(axes), Create(leads))

        guides = VGroup(*(DashedLine(p, a, dash_length=.07, color=MUTED, stroke_width=1.7)
                          for p in (point(3, 0), point(0, 1))))
        def vector(end):
            return Arrow(origin, end, buff=0, stroke_width=5, color=QUERY_BLUE, tip_length=.19)

        arrow = vector(a)
        angle = np.arctan2(1, 3)
        arc = Arc(radius=.62, start_angle=0, angle=angle, arc_center=origin,
                  color=KEY_AMBER, stroke_width=3.2)
        mark_a = math("A", QUERY_BLUE, 30).next_to(a, UP, buff=.13)
        begin(2)
        play(2, .35, FadeOut(leads), *(TransformFromCopy(cell[1], dest)
                                      for cell, dest in zip(pair, axis_values)))
        play(2, .64, Create(guides))
        play(2, .98, GrowArrow(arrow), Create(arc), FadeIn(mark_a))

        ring = Circle(radius=.075, color=QUERY_BLUE, stroke_width=2, fill_color=PAPER_BG,
                      fill_opacity=1).move_to(a).set_z_index(2)
        mark_b = math("B=(6,2)", QUERY_BLUE, 30).next_to(b, UP, buff=.15).align_to(b, RIGHT)
        begin(3)
        play(3, .80, Transform(arrow, vector(b)), FadeIn(ring), FadeIn(mark_b))

        centers = (2.45, 5.10)
        pairs, headings, brackets = VGroup(), VGroup(), VGroup()
        for x, coords, name in zip(centers, (("3", "1"), ("6", "2")), ("A", "B")):
            pair_col = cells(coords).move_to((x, .65, 0))
            pairs.add(pair_col)
            headings.add(math(name, QUERY_BLUE).move_to((x, 1.65, 0)))
            brackets.add(VMobject().set_points_as_corners([
                (x-1.04, 1.04, 0), (x-1.04, .04, 0),
                (x+1.04, .04, 0), (x+1.04, 1.04, 0)
            ]).set_stroke(MUTED, width=1.8))
        begin(4)
        play(4, .46, TransformFromCopy(mark_a, headings[0]), TransformFromCopy(mark_b, headings[1]),
             TransformFromCopy(pair, pairs[0]), TransformFromCopy(mark_b, pairs[1]))
        play(4, .89, Create(brackets))

        def squares(i, nums):
            return Transform(pairs[i], cells(nums, KEY_AMBER).move_to(pairs[i]))

        def result(i, tex):
            return math(tex, KEY_AMBER, 39).move_to((centers[i], -1.08, 0))

        stems = VGroup(*(Line((x, .04, 0), (x, -.50, 0), color=KEY_AMBER, stroke_width=2)
                         for x in centers))
        calculation = result(0, r"\frac{9+1}{2}=5")
        begin(5)
        play(5, .40, squares(0, ("9", "1")))
        play(5, .95, Create(stems[0]), FadeIn(calculation))

        twenty = result(1, "20")
        begin(6)
        play(6, .36, squares(1, ("36", "4")), Create(stems[1]), FadeIn(twenty),
             Transform(calculation, result(0, "5")))
        play(6, .94, Transform(calculation, result(0, r"\sqrt{5}")),
             Transform(twenty, result(1, r"2\sqrt{5}")))

        normal = np.array([-np.sin(angle), np.cos(angle), 0])
        ends = [p - .29 * normal for p in (a, b)]
        measure = VGroup(Line(*ends), *(Line(p-.08*normal, p+.08*normal) for p in ends))
        measure.set_stroke(ACCENT_RED, width=3)
        inner_arc = Arc(radius=.46, start_angle=0, angle=angle, arc_center=origin,
                        color=KEY_AMBER, stroke_width=3)
        begin(7)
        play(7, .42, Create(inner_arc), arc.animate.set_stroke(width=4.5),
             VGroup(headings, pairs, brackets, stems, calculation, twenty).animate.set_color("#92959B"))
        play(7, .89, Create(measure))
        self.wait_until(scene_duration)

