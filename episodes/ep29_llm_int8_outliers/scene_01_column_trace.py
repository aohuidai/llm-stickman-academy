"""Trace repeated activation outliers along the token axis."""
import json
from pathlib import Path

from manim import (
    Brace, Create, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, MathTex,
    Rectangle, ReplacementTransform, RIGHT, Square, SurroundingRectangle,
    Text, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, INK, MUTED, PAPER_BG, QUERY_BLUE,
    RULE_LINE, SANS_FONT,
)


class Scene01ColumnTrace(AcademicScene):
    scene_id = "scene_01_column_trace"

    def construct(self):
        episode = Path(__file__).parent
        audio_dir = episode / "output" / "audio"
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

        self.add_section_header("EP 29 / LLM.int8()", "跨词元的列")
        badge = make_paper_badge("Dettmers et al. (2022) · §4.2").shift(LEFT*.23 + UP*.10)
        self.add(badge)

        def label(words):
            return Text(words, font=SANS_FONT, font_size=23, color=MUTED).move_to((3.15, 1.65, 0))

        def note(tex, color=INK):
            return MathTex(tex, color=color, font_size=54).move_to((3.15, .65, 0))

        tokens = VGroup(*(Square(side_length=.41, stroke_width=1.4, color=QUERY_BLUE,
                                  fill_opacity=.23) for _ in range(12)))
        dots = MathTex(r"\cdots", color=MUTED, font_size=30)
        sequence = VGroup(*tokens[:6], dots, *tokens[6:]).arrange(RIGHT, buff=.035)
        sequence.move_to((-3.15, .65, 0))
        brace = Brace(sequence, DOWN, buff=.11, color=MUTED)
        length = MathTex("s=2048", font_size=38, color=INK).next_to(brace, DOWN, buff=.14)
        count = note(r"6.7\,\mathrm{B}")
        begin(0)
        play(0, .55, LaggedStart(*(FadeIn(part) for part in sequence), lag_ratio=.06),
             FadeIn(count))
        play(0, .81, Create(brace), FadeIn(length))

        begin(1)
        layers = VGroup(*(Rectangle(width=2.30, height=.76, color=QUERY_BLUE,
                                    stroke_width=1.5, fill_color=CARD_BG, fill_opacity=1)
                          .move_to((2.92+.15*k, .91-.16*k, 0)) for k in range(4)))
        caption = label("跨层总数")
        play(1, .45, ReplacementTransform(count, layers[0]), FadeIn(caption),
             LaggedStart(*(FadeIn(layer, shift=DOWN*.12) for layer in layers[1:]), lag_ratio=.45))
        total = note(r"N\approx150{,}000")
        play(1, .84, ReplacementTransform(layers, total))

        begin(2)
        marks = VGroup(*(Rectangle(width=.37, height=1.03, color=ACCENT_RED,
                                   fill_opacity=.60, stroke_width=1.5) for _ in range(6)))
        marks.arrange(RIGHT, buff=.39).move_to(sequence)
        play(2, .70, ReplacementTransform(sequence, marks), FadeOut(VGroup(brace, length)),
             Transform(total, note(r"\lvert O\rvert=6")), Transform(caption, label("通道数")))

        begin(3)
        example = label("示例")
        play(3, .24, Transform(caption, example), FadeOut(marks))
        brief = json.loads((episode / "paper_brief.json").read_text("utf-8-sig"))
        values = brief["running_example"]["X"]
        peak = max(abs(v) for row in values for v in row)
        rows, row_ids = VGroup(), VGroup()
        for r, values_row in enumerate(values):
            row = VGroup()
            for c, value in enumerate(values_row):
                strength = abs(value) / peak
                cell = Rectangle(width=1.12, height=.84, color=RULE_LINE, stroke_width=1.3,
                                 fill_color=QUERY_BLUE, fill_opacity=.17+.73*strength)
                number = MathTex(f"{value:g}", font_size=32,
                                 color=PAPER_BG if strength > .8 else INK)
                row.add(VGroup(cell, number).move_to((-4.85+c*1.22, 1.12-r*.96, 0)))
            rows.add(row)
            row_ids.add(MathTex(f"t={r+1}", font_size=26, color=MUTED)
                        .next_to(row, LEFT, buff=.20))
        play(3, .84, LaggedStart(*(FadeIn(VGroup(row, idx), shift=RIGHT*.12)
                                  for row, idx in zip(rows, row_ids)), lag_ratio=.38),
             Transform(total, note(r"X\in\mathbb{R}^{2\times4}")))

        begin(4)
        columns = VGroup(*(MathTex(f"h={c+1}", font_size=26, color=MUTED)
                           .next_to(cell, UP, buff=.18) for c, cell in enumerate(rows[0])))
        play(4, .79, LaggedStart(*(FadeIn(idx) for idx in columns), lag_ratio=.54),
             Transform(total, note("h=4")))

        def outline(obj):
            return SurroundingRectangle(obj, buff=.025, color=QUERY_BLUE, stroke_width=3)

        first, second = (outline(row[2]) for row in rows)
        begin(5)
        play(5, .75, Create(first), Transform(total, note(r"\lvert x_{1,3}\rvert=64", QUERY_BLUE)))
        begin(6)
        play(6, .73, TransformFromCopy(first, second),
             Transform(total, note(r"\lvert x_{2,3}\rvert=32", QUERY_BLUE)))
        begin(7)
        play(7, .77, ReplacementTransform(VGroup(first, second), outline(rows[0])),
             FadeOut(rows[1]), FadeOut(row_ids[1]), Transform(total, note(r"X_{1,:}", QUERY_BLUE)))
        self.wait_until(scene_duration)
