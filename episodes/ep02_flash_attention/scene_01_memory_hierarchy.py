"""Follow the fourth query from the example inputs to an A100 SM."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DOWN, DrawBorderThenFill, FadeIn, FadeOut, LaggedStart,
    LEFT, Line, MathTex, Rectangle, RIGHT,
    SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
    there_and_back,
)

from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def box(width, height, color=RULE_LINE, fill=PAPER_BG):
    return Rectangle(width=width, height=height, stroke_color=color,
                     stroke_width=1.4, fill_color=fill, fill_opacity=1)


def label(value, size=24, color=INK):
    return Text(value, font=SANS_FONT, font_size=size, color=color)


def math(value, size=30, color=INK):
    return MathTex(value, font_size=size, color=color)


class Scene01MemoryHierarchy(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_memory_hierarchy")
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

        self.add_section_header("EP 02 / FlashAttention", "芯片里的两级存储")
        badge = make_paper_badge("Dao et al., 2022 · Fig. 1").shift(.23*LEFT + .12*UP)
        tokens = VGroup(*(make_token_pill(w, QUERY_BLUE if w == "桥" else INK)
                          for w in "风吹过桥")).arrange(RIGHT, buff=.14).move_to((-4.4, 2.46, 0))
        example = make_token_pill("示例", MUTED, font_size=17).next_to(tokens, RIGHT, buff=.27)
        columns = VGroup()
        for name, values, color in (
            ("Q", ("0", "1", "0", "1"), QUERY_BLUE),
            ("K", ("0", r"\ln 2", r"\ln 4", "0"), KEY_AMBER),
            ("V", ("0", "2", "3", "0"), VALUE_GREEN),
        ):
            cells = VGroup()
            for value in values:
                rect = box(.95, .52, color).set_fill(color, opacity=.12 if value != "0" else .045)
                cells.add(VGroup(rect, math(value, 29, color)))
            cells.arrange(DOWN, buff=.055)
            columns.add(VGroup(cells, math(name, 34, color).next_to(cells, UP, buff=.14)))
        columns.arrange(RIGHT, buff=.16).move_to((-4.2, .20, 0))
        row_names = VGroup(*(label(w, 19, MUTED).next_to(cell, LEFT, buff=.19)
                             for w, cell in zip("风吹过桥", columns[0][0])))
        highlight = SurroundingRectangle(tokens[-1], color=QUERY_BLUE, buff=.04)
        begin(0)
        play(0, .17, LaggedStart(*(FadeIn(t) for t in tokens)), FadeIn(example), FadeIn(badge))
        play(0, .49, Create(highlight), FadeIn(columns), FadeIn(row_names))
        play(0, .78, Transform(highlight, SurroundingRectangle(columns[0][0][-1],
                                                                 buff=.02, color=QUERY_BLUE)))

        chip = box(3.96, 3.10).move_to((0, .18, 0))
        chip_name = label("A100", 26).move_to((-1.34, 1.42, 0))
        count = math(r"108\,\mathrm{SM}", 28).move_to((1.12, 1.42, 0))
        array = VGroup(*(box(.235, .185, MUTED, CARD_BG) for _ in range(108)))
        array.arrange_in_grid(rows=9, cols=12, buff=.052).move_to((0, -.08, 0))
        selected = array[53]
        local = box(3.46, 2.05, MUTED, CARD_BG).move_to(array)
        sm = label("SM", 25).move_to((-1.20, .67, 0))
        compute = box(1.20, 1.22).move_to((-.91, -.30, 0))
        alu = label("计算单元", 18).move_to(compute)
        sram = box(1.60, 1.22, VALUE_GREEN).move_to((.69, -.30, 0))
        sram_name = label("SRAM", 22, VALUE_GREEN).move_to((.69, .08, 0))
        per_sm = math(r"192\,\mathrm{KB}", 24).move_to((.69, -.25, 0))
        hbm = box(3.20, 3.10).move_to((4.68, .18, 0))
        hbm_name = label("HBM", 26).move_to((3.64, 1.41, 0))
        capacity = math(r"40\,\mathrm{GB}", 27).move_to((5.57, 1.41, 0))
        begin(1)
        play(1, .35, Create(chip), FadeIn(chip_name), FadeIn(count), FadeIn(array))
        play(1, .51, selected.animate.set_fill(VALUE_GREEN, 1))
        play(1, .70, TransformFromCopy(selected, local), FadeOut(array))
        play(1, .96, FadeIn(VGroup(sm, compute, alu, sram, sram_name, per_sm)),
             Create(hbm), FadeIn(hbm_name))

        begin(2)
        # Carry the tensors through the free lower rail before docking them in HBM.
        play(2, .13, FadeOut(highlight), FadeOut(row_names),
             columns.animate.scale(.72).move_to((-4.20, .25, 0)))
        stored = columns.copy().move_to((4.68, -.10, 0))
        transit = columns.copy().scale(.42).move_to((-4.20, -2.08, 0))
        play(2, .22, Transform(columns, transit))
        play(2, .34, columns.animate.set_x(4.68))
        play(2, .42, Transform(columns, stored), FadeIn(capacity))
        arrow = Arrow(hbm.get_left(), chip.get_right(), buff=.065, color=ACCENT_RED,
                      stroke_width=2.6, tip_length=.16)
        play(2, .50, Create(arrow))
        loaded = VGroup()
        for j in range(3):
            source = columns[j][0][-1]
            target = source.copy().scale_to_fit_width(.36).move_to((.25 + .44*j, -.64, 0))
            loaded.add(target)
            play(2, .57 + .09*j, TransformFromCopy(source, target))

        def bandwidth(name, value, length, y, color):
            left = -4.63
            bar = box(length, .20, color, color).set_stroke(width=0)
            bar.move_to((left, y, 0), aligned_edge=LEFT)
            return VGroup(label(name, 22, color).next_to(bar, LEFT, buff=.20), bar,
                          math(value, 27, color).next_to(bar, RIGHT, buff=.18))

        slow = bandwidth("HBM", r"1.5\,\mathrm{TB/s}", .45, -1.83, ACCENT_RED)
        fast = bandwidth("SRAM", r"19\,\mathrm{TB/s}", 5.70, -2.34, VALUE_GREEN)
        baseline = Line((-4.63, -2.52, 0), (-4.63, -1.65, 0), color=MUTED, stroke_width=1)
        play(2, .96, Create(baseline), FadeIn(slow))
        begin(3)
        play(3, .31, FadeIn(fast[0]), DrawBorderThenFill(fast[1]), FadeIn(fast[2]))
        detail = VGroup(sm, compute, alu, sram, sram_name, per_sm, loaded)
        play(3, .47, FadeOut(detail), Transform(local, selected.copy()),
             FadeIn(array), FadeOut(arrow))
        self.remove(local)
        aggregate = box(3.44, .67, VALUE_GREEN).move_to((0, -.89, 0))
        summary = VGroup(label("SRAM", 22, VALUE_GREEN), label("合计", 18, MUTED),
                         math(r"\approx 20\,\mathrm{MB}", 26)).arrange(RIGHT, buff=.18).move_to(aggregate)
        play(3, .66, array.animate.scale(.69).move_to((0, .34, 0)),
             FadeIn(aggregate), FadeIn(summary))
        for j, cell in enumerate(columns[0][0]):
            play(3, .74 + .08*j, cell[0].animate(rate_func=there_and_back).set_stroke(QUERY_BLUE, 5))
        self.wait_until(scene_duration)
