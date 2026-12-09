"""Count directed reader/source pairs in two prefixes of the Longformer example."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Circle, Create, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, Line, MathTex,
    Rectangle, ReplacementTransform, RIGHT, Square, SurroundingRectangle,
    Text, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT,
)


class Scene01DenseScores(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_dense_scores")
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
        self.add_section_header("EP 17 / FIG. 2(a)", "读者与来源")
        badge = make_paper_badge("Beltagy et al., 2020 · Fig. 2(a)").shift(LEFT*.22 + UP*.10)

        def label(word, color=MUTED):
            return Text(word, font=SANS_FONT, font_size=20, color=color)

        example = label("示例").move_to((5.98, 2.85, 0))
        self.add(example, badge)
        question = VGroup(*(make_token_pill(w, QUERY_BLUE) for w in ("首位", "作者")))
        question.arrange(RIGHT, buff=.16).move_to((3.16, 1.86, 0))
        title = VGroup(*(Text(s, font="Georgia", font_size=size, color=INK)
                         for s, size in (("Longformer:", 38), ("The Long-Document Transformer", 25))))
        title.arrange(DOWN, aligned_edge=LEFT, buff=.14).move_to((3.17, .58, 0))
        names = VGroup(*(Text(s, font="Georgia", font_size=22, color=INK)
                         for s in ("Iz Beltagy", "Matthew E. Peters", "Arman Cohan")))
        names.arrange(RIGHT, buff=.43).scale_to_fit_width(5.42).move_to((3.17, -.67, 0))
        links = VGroup(*(Line(a.get_right()+RIGHT*.06, b.get_left()+LEFT*.06,
                              color=MUTED, stroke_width=1) for a, b in zip(names, names[1:])))
        card = Rectangle(width=6, height=2.42, color=RULE_LINE, stroke_width=1.3,
                         fill_color="#EEE7D9", fill_opacity=1).move_to((3.17, .09, 0))
        record = VGroup(card, title, links, names)
        begin(0)
        play(0, .84, FadeIn(question), LaggedStart(FadeIn(card), FadeIn(title),
             FadeIn(names), Create(links), lag_ratio=.18))

        def position(i):
            color = QUERY_BLUE if i < 2 else INK
            ring = Circle(radius=.205, color=color, stroke_width=1.5,
                          fill_color=PAPER_BG, fill_opacity=1)
            num = MathTex(str(i+1), font_size=23, color=color).move_to(ring)
            return VGroup(ring, num).move_to((.61 + .735*(i%8), 1.52 - .95*(i//8), 0))

        first = VGroup(*(position(i) for i in range(8)))
        second = VGroup(*(position(i) for i in range(8, 16)))
        focus = label("署名").next_to(first[-1], UP, buff=.13)
        tail = Line(first[-1].get_right(), first[-1].get_right()+RIGHT*.26, color=MUTED)
        begin(1)
        play(1, .78, ReplacementTransform(question, first[:2]),
             ReplacementTransform(record, first[2:]), FadeIn(focus), Create(tail))

        corner = np.array([-5.85, 2.42, 0])
        def axis_marks(indices, step, direction, offset, color):
            return VGroup(*(Circle(radius=.078 if step > .3 else .047, color=color,
                                   stroke_width=1.4, fill_color=color, fill_opacity=.55)
                            .move_to(corner + direction*(i+.5)*step + offset) for i in indices))

        rows = axis_marks(range(8), .56, DOWN, LEFT*.19, QUERY_BLUE)
        cols = axis_marks(range(8), .56, RIGHT, UP*.19, KEY_AMBER)
        row_label = label("查询", QUERY_BLUE).next_to(rows, DOWN, buff=.14)
        col_label = label("来源", KEY_AMBER).next_to(cols, RIGHT, buff=.14)
        matrix = VGroup(*(VGroup(*(Square(side_length=.56, stroke_color=MUTED,
                       stroke_width=.95, fill_color=PAPER_BG, fill_opacity=1)
                       .move_to(corner+RIGHT*(j+.5)*.56+DOWN*(i+.5)*.56)
                       for j in range(8))) for i in range(8)))
        begin(2)
        play(2, .50, TransformFromCopy(first, rows), TransformFromCopy(first, cols),
             FadeOut(focus), FadeIn(row_label), FadeIn(col_label))
        play(2, .95, LaggedStart(*(Create(row) for row in matrix), lag_ratio=.11))

        def outline(obj, color):
            return SurroundingRectangle(obj, buff=0, color=color, stroke_width=2.7).set_z_index(2)

        row_box = outline(matrix[2], QUERY_BLUE)
        col_box = outline(VGroup(*(row[0] for row in matrix)), KEY_AMBER)
        ticks = VGroup(*(Line(LEFT*.18, RIGHT*.18, color=INK, stroke_width=4)
                         .move_to((p.get_x(), .87, 0)) for p in first))
        begin(3)
        play(3, .16, Create(row_box), Create(col_box))
        for j in range(8):
            play(3, .26+.10*j, col_box.animate.set_x(matrix[2][j].get_x()),
                 matrix[2][j].animate.set_fill(INK, opacity=.60), Create(ticks[j]))

        count = MathTex(r"8\times8=64", font_size=48, color=INK).move_to((3.17, -.94, 0))
        begin(4)
        play(4, .20, FadeOut(row_box), FadeOut(col_box))
        play(4, .94, LaggedStart(*(Transform(row, matrix[2].copy().move_to(row))
                                  for i, row in enumerate(matrix) if i != 2), lag_ratio=.13),
             ReplacementTransform(ticks, count))

        begin(5)
        play(5, .51, matrix.animate.scale(.5, about_point=corner),
             Transform(rows, axis_marks(range(8), .28, DOWN, LEFT*.19, QUERY_BLUE)),
             Transform(cols, axis_marks(range(8), .28, RIGHT, UP*.19, KEY_AMBER)),
             FadeOut(tail), LaggedStart(*(FadeIn(p) for p in second), lag_ratio=.09))
        for_axis_rows = axis_marks(range(8, 16), .28, DOWN, LEFT*.19, QUERY_BLUE)
        for_axis_cols = axis_marks(range(8, 16), .28, RIGHT, UP*.19, KEY_AMBER)
        play(5, .95, TransformFromCopy(second, for_axis_rows), TransformFromCopy(second, for_axis_cols))

        begin(6)
        frames = VGroup()
        for q, offset in enumerate((RIGHT, DOWN, RIGHT+DOWN)):
            quadrant = matrix.copy().shift(offset*2.24)
            frame = outline(quadrant, ACCENT_RED)
            frames.add(frame)
            play(6, (q+.72)/3, TransformFromCopy(matrix, quadrant))
            play(6, (q+1)/3, Create(frame))

        outer = outline(VGroup(matrix, quadrant), INK)
        total = MathTex(r"16^2=256", font_size=46, color=INK).move_to((1.84, -.94, 0))
        factor = MathTex(r"\frac{256}{64}=4", font_size=41, color=ACCENT_RED).move_to((4.84, -.94, 0))
        begin(7)
        play(7, .56, ReplacementTransform(frames, outer), Transform(count, total))
        play(7, .93, TransformFromCopy(count, factor))
        self.wait_until(scene_duration)
