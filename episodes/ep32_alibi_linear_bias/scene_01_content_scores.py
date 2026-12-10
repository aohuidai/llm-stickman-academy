"""From the Figure 10 prefix to a tie in a one-dimensional teaching example."""
import json
from pathlib import Path

from manim import (
    AnimationGroup, Circle, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut,
    LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT,
    RoundedRectangle, Text, TransformFromCopy, UP, VGroup, VMobject,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, INK, KEY_AMBER, MUTED, PAPER_BG, QUERY_BLUE, RULE_LINE,
    SANS_FONT,
)


class Scene01ContentScores(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_content_scores")
        beats = scene["beats"]
        scene_duration = scene["scene_duration"]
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
        self.add_section_header("EP 32 / FIG. 10", "一行点积里的平局")
        badge = make_paper_badge("Fig. 10").shift(LEFT * .23 + UP * .08)

        def marker(solid):
            return Circle(radius=.077, color=KEY_AMBER, stroke_width=2,
                          fill_color=KEY_AMBER if solid else PAPER_BG, fill_opacity=1)

        words = VGroup()
        for i, word in enumerate("The big gray cat sat on the mat".split()):
            tile = RoundedRectangle(width=1.34, height=.68, corner_radius=.08,
                                    stroke_color=QUERY_BLUE if i == 3 else RULE_LINE,
                                    stroke_width=3 if i == 3 else 1.4,
                                    fill_color="#E4EBF7" if i == 3 else "#E9E2D5",
                                    fill_opacity=1)
            label = Text(word, font="Georgia", font_size=31, color=INK)
            if i in (0, 2):
                label = VGroup(marker(i == 0), label).arrange(RIGHT, buff=.08)
            words.add(VGroup(tile, label))
        words.arrange(RIGHT, buff=.15).set_y(2.20)
        flash = words[4][0].copy().set_fill(opacity=0).set_stroke(QUERY_BLUE, 3)
        begin(0)
        play(0, .40, FadeIn(badge), LaggedStart(*(FadeIn(w) for w in words), lag_ratio=.10))
        play(0, .66, Create(flash))
        play(0, .88, FadeOut(flash))

        xs = (-4.5, -1.5, 1.5, 4.5)
        values = (2, 1, 2, 0)
        begin(1)
        play(1, .40, FadeOut(words[4:]))
        play(1, .62, *(word.animate.set_x(x) for word, x in zip(words[:4], xs)))
        stem = Line((4.85, 1.86, 0), (4.85, 1.35, 0), color=QUERY_BLUE)
        query = Dot(stem.get_end(), color=QUERY_BLUE)
        keys = VGroup(*(Dot((x, 1.07, 0), radius=.11, color=KEY_AMBER) for x in xs))
        play(1, .96, Create(stem), FadeIn(query),
             LaggedStart(*(FadeIn(k, shift=DOWN*.42) for k in keys), lag_ratio=.18))

        def number(v, color):
            return MathTex(str(v), font_size=35, color=color)

        digits = VGroup(*(number(v, KEY_AMBER).move_to(k) for v, k in zip(values, keys)))
        example = Text("示例", font=SANS_FONT, font_size=22, color=KEY_AMBER).move_to((5.96, 2.78, 0))
        begin(2)
        play(2, .83, FadeIn(example),
             *(ReplacementTransform(k, n) for k, n in zip(keys, digits)))

        base = Line((-5.45, -1.5, 0), (5.45, -1.5, 0), color=MUTED, stroke_width=2)
        formula = MathTex(r"q_4=[1]", color=QUERY_BLUE, font_size=31).next_to(query, RIGHT, buff=.06)
        products = VGroup(*(MathTex(r"1\times", str(v), font_size=34, color=INK)
                            .move_to((x, -.14, 0)) for x, v in zip(xs, values)))
        scores = VGroup(*(number(v, INK).move_to((x, -1.29, 0)) for x, v in zip(xs, values)))
        begin(3)
        play(3, .24, ReplacementTransform(query, formula), Create(base))
        play(3, .58, LaggedStart(*(TransformFromCopy(k, p) for k, p in zip(digits, products)),
                                 lag_ratio=.17))
        play(3, .94, LaggedStart(*(ReplacementTransform(p, s) for p, s in zip(products, scores)),
                                 lag_ratio=.17))

        bars, labels = VGroup(), VGroup()
        for v, x in zip(values, xs):
            if v:
                bar = Rectangle(width=.72, height=.9*v, stroke_color=KEY_AMBER, stroke_width=2,
                                fill_color=KEY_AMBER, fill_opacity=.62).move_to((x, -1.5+.45*v, 0))
            else:
                bar = Dot((x, -1.5, 0), radius=.055, color=KEY_AMBER)
            bars.add(bar)
            labels.add(number(v, INK).next_to(bar, UP, buff=.11))
        begin(4)
        play(4, .88, FadeOut(digits), LaggedStart(*(
            AnimationGroup(TransformFromCopy(s, b), ReplacementTransform(s, n))
            for s, b, n in zip(scores, bars, labels)), lag_ratio=.14))
        tie = DashedLine((-4.5, .30, 0), (1.5, .30, 0), color=KEY_AMBER, dash_length=.12)
        pins = VGroup(*(marker(i == 0).move_to((xs[i], .30, 0)) for i in (0, 2)))
        begin(5)
        play(5, .84, Create(tie), FadeIn(pins),
             *(VGroup(bars[i], labels[i]).animate.set_color(MUTED) for i in (1, 3)))

        def bracket(x, y, distance):
            path = VMobject(color=QUERY_BLUE, stroke_width=2).set_points_as_corners([
                (4.5, y+.12, 0), (4.5, y, 0), (x, y, 0), (x, y+.12, 0)])
            label = MathTex(str(distance), font_size=25, color=QUERY_BLUE).next_to(path, DOWN, buff=.03)
            return VGroup(path, label, marker(distance == 3).move_to((x, y+.12, 0)))

        far, near = bracket(xs[0], -2.35, 3), bracket(xs[2], -1.90, 1)
        begin(6)
        play(6, .50, Create(far[0]), FadeIn(far[1:]))
        play(6, .93, Create(near[0]), FadeIn(near[1:]))

        # Keep the score diagram as a reference beside the common-origin ruler.
        chart = VGroup(words[:4], stem, formula, base, bars, labels, tie, pins, far, near)
        begin(7)
        play(7, .39, chart.animate.scale(.54).move_to((3.10, .16, 0)))
        origin = (-5.80, .05, 0)
        def segment(distance):
            end = (origin[0] + 1.38*distance, origin[1], 0)
            line = Line(origin, end, color=QUERY_BLUE, stroke_width=2)
            pin = marker(distance == 3).move_to(end)
            label = number(distance, INK).next_to(pin, DOWN, buff=.14)
            return VGroup(line, pin, label)

        zero = Dot(origin, radius=.046, color=QUERY_BLUE)
        play(7, .70, TransformFromCopy(far, segment(3)), FadeIn(zero))
        play(7, .96, TransformFromCopy(near, segment(1)))
        self.wait_until(scene_duration)
