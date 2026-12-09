"""Order blindness, additive position features, and the relative-score objective."""
import json
from pathlib import Path

from manim import (
    Arrow, Circle, Create, DOWN, FadeIn, FadeOut, LEFT, Line, MathTex,
    PI, RIGHT, Rectangle, ReplacementTransform, Text, Transform,
    TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE, RULE_LINE,
    SANS_FONT,
)


class Scene01OrderBlindness(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_order_blindness")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        def label(word, size=22, color=MUTED):
            return Text(word, font=SANS_FONT, font_size=size, color=color)

        def math(tex, size=36, color=INK):
            return MathTex(tex, font_size=size, color=color)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 03", "词序盲区")
        badge = make_paper_badge("示例 · Su et al., 2021").shift(LEFT*.22 + UP*.12)

        # A single pitch underlies both windows onto the position scale.
        pitch = 2.18
        def x(pos):
            return (pos - 3) * pitch

        def ruler(first, last):
            group = VGroup(Line((x(first)-.77, 0, 0), (x(last)+.77, 0, 0), color=MUTED, stroke_width=2))
            for pos in range(first, last+1):
                tick = Line(DOWN*.09, UP*.09, color=INK).set_x(x(pos))
                group.add(tick, math(str(pos), 31).next_to(tick, DOWN, buff=.14))
            return group

        names = ("Enhanced", "Transformer")
        colors = (KEY_AMBER, QUERY_BLUE)
        pills = VGroup(*(make_token_pill(word, color, fill, 23).scale_to_fit_width(width)
                         .move_to((x(i+1), .76, 0))
                         for i, (word, color, fill, width) in enumerate(zip(
                             names, colors, ("#F1D6AB", "#D4DFF7"), (1.80, 2.12)))))
        chord = Arrow((x(2), 1.42, 0), (x(1), 1.42, 0), path_arc=1.05,
                      buff=0, color=HEAD_PLUM, stroke_width=3, tip_length=.15)
        roles = VGroup(*(label(t, 22, c).move_to((x(i+1), 2.15, 0))
                         for i, (t, c) in enumerate(zip(("键", "查询"), colors))))
        pair = VGroup(pills, chord, roles)
        left, right = ruler(1, 2), ruler(4, 5)
        translated = pair.copy().shift(RIGHT*3*pitch)
        begin(0)
        play(0, .22, FadeIn(badge), Create(left), FadeIn(pills), FadeIn(roles))
        play(0, .43, Create(chord))
        play(0, .83, Create(right), TransformFromCopy(pair, translated))

        # The unspecified Enhanced query in this example is also (1,0,1,0).
        # All four unscaled dot products equal two, before and after permutation.
        xs, ys = (3.30, 5.29), (.64, -.40)
        rows = VGroup(*(label(w, 19, c).move_to((1.53, y, 0))
                        for w, c, y in zip(names, colors, ys)))
        cols = VGroup(*(label(w, 19, c).move_to((cx, 1.48, 0))
                        for w, c, cx in zip(names, colors, xs)))
        titles = VGroup(label("查询行").move_to((1.53, 1.48, 0)),
                        label("键列").move_to((4.30, 2.30, 0)),
                        label("无掩码").move_to((1.53, 2.30, 0)))
        cells = VGroup()
        for row in range(2):
            for col in range(2):
                tracked = (row, col) == (1, 0)
                box = Rectangle(width=1.52, height=.74, fill_color="#DBD2EB", fill_opacity=1,
                                stroke_color=HEAD_PLUM if tracked else RULE_LINE,
                                stroke_width=4 if tracked else 1)
                cells.add(VGroup(box, math("2.00", 32)).move_to((xs[col], ys[row], 0)))
        matrix = VGroup(rows, cols, titles, cells)
        begin(1)
        play(1, .25, FadeOut(right), ReplacementTransform(translated, matrix))

        # Opposite cells orbit their common centre. The labels stay upright.
        def permute():
            swaps = []
            for objects, angle in ((rows, .65*PI), (cols, .45*PI), (cells, .46*PI)):
                targets = [obj.get_center() for obj in reversed(objects)]
                swaps.extend(Transform(obj, obj.copy().move_to(target), path_arc=angle)
                             for obj, target in zip(objects, targets))
            return swaps

        play(1, .65, *permute())
        play(1, .97, *permute())

        product = math(r"(x_m+p_m)^T A(x_n+p_n)", 39)
        definition = math(r"A=W_q^T W_k", 32, MUTED)
        baseline = VGroup(definition, product).arrange(DOWN, buff=.53).move_to((3.31, 1.10, 0))
        expansion = MathTex(r"x_m^T A x_n", "+", r"x_m^T A p_n", "+",
                            r"p_m^T A x_n", "+", r"p_m^T A p_n", color=INK,
                            font_size=40).move_to((-.72, -2.03, 0))
        cross = (2, 4)
        for index in cross:
            expansion[index].set_color(HEAD_PLUM)
        lines = VGroup(*(Line(product.get_bottom()+RIGHT*dx+DOWN*.10,
                              expansion[i].get_top()+UP*.09,
                              color=HEAD_PLUM, stroke_width=1.4)
                         for i, dx in zip(cross, (-.52, .52))))
        begin(2)
        play(2, .33, ReplacementTransform(matrix, baseline))
        play(2, .68, TransformFromCopy(product, expansion))
        play(2, .94, Create(lines))

        goal = VGroup(label("目标", 24, HEAD_PLUM), math(r"g(x_m,x_n,m-n)", 40)).arrange(
            RIGHT, buff=.38).move_to((0, -2.03, 0))
        bracket = VGroup(Line((x(1), -.81, 0), (x(2), -.81, 0), color=HEAD_PLUM),
                         *(Line((x(i), -.68, 0), (x(i), -.81, 0), color=HEAD_PLUM) for i in (1, 2)))
        measure = math("m-n=1", 29, HEAD_PLUM).next_to(bracket, DOWN, buff=.12)
        full = ruler(1, 5)
        moving = VGroup(pair, bracket, measure)
        begin(3)
        play(3, .15, FadeOut(baseline), FadeOut(expansion), FadeOut(lines))
        play(3, .32, FadeIn(goal), ReplacementTransform(left, full), Create(bracket), FadeIn(measure))
        play(3, .61, moving.animate.shift(RIGHT*3*pitch))
        play(3, .80, moving.animate.shift(LEFT*3*pitch))
        center = (-3.33, .67, 0)
        circle = Circle(radius=1.45, color=HEAD_PLUM, stroke_width=2.6).move_to(center)
        axes = VGroup(*(Line(circle.get_center()-direction*1.69, circle.get_center()+direction*1.69,
                             color=MUTED, stroke_width=1.4) for direction in (RIGHT, UP)))
        play(3, .99, FadeOut(full), ReplacementTransform(moving, circle), Create(axes))
        self.wait_until(scene_duration)
