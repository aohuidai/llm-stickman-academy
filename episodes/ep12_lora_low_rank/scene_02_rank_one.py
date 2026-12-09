"""共线修正：三个输入，一列输出方向。"""
import json
from pathlib import Path

from manim import (
    Circle, Create, DOWN, FadeIn, FadeOut, GrowArrow, LEFT, MathTex,
    ReplacementTransform, RIGHT, Square, Text, Transform, TransformFromCopy,
    UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    SANS_FONT,
)
from episodes.ep12_lora_low_rank.lora_stage import (
    BASE, B1, SHIFT, TARGET, ZERO, arrow, formula, inputs, marker, marks,
    matrix, output_grid, project, segment,
)


class Scene02RankOne(AcademicScene):
    scene_id = "scene_02_rank_one"

    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        record = next(s for s in timings["scenes"] if s["scene_id"] == self.scene_id)
        beats, scene_duration = record["beats"], record["scene_duration"]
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
        self.add_section_header("EP 12", "共线修正")
        badge = make_paper_badge("Hu et al., 2021").shift(LEFT * .23 + UP * .12)
        example = Text("示例", font=SANS_FONT, font_size=20, color=MUTED).move_to((5.95, 2.72, 0))

        plot = inputs(0)
        points = plot[-3:]
        plot[:-3].set_stroke(MUTED, width=1.5, opacity=.65)
        labels = VGroup(*(MathTex(f"x_{i+1}", color=QUERY_BLUE, font_size=30)
                          .next_to(p, side, buff=.20)
                          for i, (p, side) in enumerate(zip(points, (DOWN, LEFT, RIGHT)))))
        base_grid = output_grid()
        base_grid.set_stroke(MUTED, width=1.8)
        bases = marks(BASE, INK)
        targets = marks(TARGET, ACCENT_RED, True).set_z_index(3)
        ring = Circle(radius=.18, color=INK, stroke_width=1.6).move_to(points[0])
        row = matrix("A_1", [[1, 0]], -.80, 1.56, KEY_AMBER)
        column = matrix("B_1=b_1", [[1], [0], [1]], -.80, -.72, HEAD_PLUM)
        cell = Square(side_length=.53, color=KEY_AMBER, stroke_width=1.6,
                      fill_color=KEY_AMBER, fill_opacity=.09).move_to((-.80, .60, 0))

        def value(n):
            return MathTex(str(n), color=KEY_AMBER, font_size=32).move_to(cell)

        def focus(i):
            return [ring.animate.move_to(points[i]), *(
                p.animate.set_fill(QUERY_BLUE, opacity=float(j == i))
                for j, p in enumerate(points))]

        begin(0)
        self.add(plot, labels, base_grid, bases, badge, example)
        play(0, .68, FadeIn(targets), Create(ring), base_grid.animate.set_opacity(.42))

        begin(1)
        vector = MathTex(r"\begin{bmatrix}1\\0\end{bmatrix}", color=QUERY_BLUE,
                         font_size=32).next_to(row, RIGHT, buff=.12)
        number = value(1)
        play(1, .56, FadeIn(row), TransformFromCopy(points[0], vector))
        play(1, .91, ReplacementTransform(vector, number), Create(cell))

        begin(2)
        band = formula(r"A_1X=\begin{bmatrix}1&-1&1\end{bmatrix}")
        play(2, .24, ring.animate.scale(1.16))
        play(2, .55, *focus(1), Transform(number, value(-1)))
        play(2, .94, *focus(2), Transform(number, value(1)), FadeIn(band))

        begin(3)
        direction = arrow(ZERO, B1, HEAD_PLUM)
        height = segment([1, 0, 0], B1, MUTED, dashed=True)
        play(3, .44, FadeIn(column))
        play(3, .93, GrowArrow(direction), Create(height))

        begin(4)
        half = .5 * B1
        scale = formula(r"s=\alpha/r=1/2,\qquad r=1,\quad\alpha=0.50")
        play(4, .42, *focus(0), Transform(band, scale))
        play(4, .89, Transform(direction, arrow(ZERO, half, HEAD_PLUM)), FadeOut(height))

        begin(5)
        circle_arrow = arrow(BASE[0], BASE[0] + half, HEAD_PLUM)
        play(5, .28, TransformFromCopy(direction, circle_arrow), *focus(1),
             Transform(number, value(-1)))
        play(5, .62, Transform(direction, arrow(ZERO, -half, HEAD_PLUM)),
             Transform(band, formula(r"\Delta h_2=-b_1/2")))
        play(5, .94, direction.animate.shift(project(BASE[1]) - project(ZERO)))

        begin(6)
        diamond_arrow = arrow(BASE[2], BASE[2] + half, HEAD_PLUM)
        parallels = VGroup(*(segment(BASE[0] + d, BASE[2] + d, MUTED, dashed=True)
                             for d in (ZERO, half)))
        play(6, .45, *focus(2), Transform(number, value(1)),
             Transform(band, formula(r"\Delta h_3=\Delta h_1=b_1/2")))
        play(6, .90, TransformFromCopy(circle_arrow, diamond_arrow), Create(parallels))

        begin(7)
        arrows = (circle_arrow, direction, diamond_arrow)
        goal_marks = marks(SHIFT, ACCENT_RED, True).set_z_index(3)
        play(7, .36, *(a.animate.shift(project(ZERO) - project(b)) for a, b in zip(arrows, BASE)),
             Transform(targets, goal_marks), FadeOut(parallels), FadeOut(bases),
             Transform(band, formula(r"\Delta h_i\in\mathrm{span}(b_1)")))
        self.remove(diamond_arrow)
        tag = marker(0, project(half), QUERY_BLUE, True).set_z_index(4)
        play(7, .48, *focus(0), FadeIn(tag))
        residual = segment(-half, SHIFT[1], ACCENT_RED, dashed=True)
        play(7, .69, *focus(1), Transform(number, value(-1)),
             Transform(tag, marker(1, project(-half), QUERY_BLUE, True)), Create(residual))
        play(7, .94, *focus(2), Transform(number, value(1)),
             Transform(tag, marker(2, project(half), QUERY_BLUE, True)),
             ReplacementTransform(residual, segment(half, SHIFT[2], ACCENT_RED, dashed=True)))
        self.wait_until(scene_duration)
