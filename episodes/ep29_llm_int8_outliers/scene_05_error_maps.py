"""Compare two projections against one exact reference, then return to Fig. 2."""
import json
from pathlib import Path

from manim import (
    Arc, Arrow, Create, DOWN, FadeIn, FadeOut, GrowFromCenter, LEFT, Line,
    MathTex, PI, Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle,
    Text, Transform, UP, VGroup, interpolate_color, ManimColor,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, INK, MUTED, PAPER_BG, QUERY_BLUE, RULE_LINE,
    SANS_FONT, VALUE_GREEN,
)


def formula(tex, size=32, color=INK):
    return MathTex(tex, font_size=size, color=color)


def label(text, size=22, color=MUTED):
    return Text(text, font=SANS_FONT, font_size=size, color=color)


def heat(value):
    return interpolate_color(ManimColor(PAPER_BG), ManimColor(ACCENT_RED), .62 * value / .25)


def panel(values, x, caption, symbol, color, errors=False):
    cells = VGroup()
    for i, row in enumerate(values):
        for j, value in enumerate(row):
            tile = Rectangle(width=2.48, height=.89, stroke_color=RULE_LINE, stroke_width=1.6,
                             fill_color=heat(value) if errors else color,
                             fill_opacity=1 if errors else .13)
            number = formula(format(value, '.12g'), 31)
            cells.add(VGroup(tile, number).move_to((x + (j-.5)*2.48, .57 + (.5-i)*.89, 0)))
    heading = VGroup(label(caption, color=color), formula(symbol, 31, color))
    heading.arrange(RIGHT, buff=.26).next_to(cells, UP, buff=.24)
    return VGroup(cells, heading)


def mesh(rows, cols, width, height, color):
    tiles = VGroup(*(Rectangle(width=width/cols, height=height/rows, stroke_width=1.3,
                               stroke_color=color, fill_color=color, fill_opacity=.14)
                     for _ in range(rows*cols)))
    return tiles.arrange_in_grid(rows=rows, cols=cols, buff=0)


class Scene05ErrorMaps(AcademicScene):
    scene_id = "scene_05_error_maps"

    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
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
            self.play_timed(beat["start"] + fraction*(beat["end"]-beat["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())

        header = self.add_section_header("EP 29 / LLM.int8()", "共同参考")
        badge = make_paper_badge("自构示例").shift(.23*LEFT + .10*UP)
        example = json.loads(Path(__file__).with_name("paper_brief.json").read_text("utf8"))["running_example"]
        ref = panel(example["reference"], 0, "全精度", r"C_*=XW", VALUE_GREEN)
        begin(0)
        play(0, .48, GrowFromCenter(ref), FadeIn(badge))

        left = panel(example["direct"]["regular_f16"], -3, "直接法", r"C_8", QUERY_BLUE)
        begin(1)
        play(1, .42, ref.animate.shift(3*RIGHT))
        play(1, .74, FadeIn(left))

        direct = panel(example["direct_abs_error"], -3, "直接法", r"|C_8-C_*|", QUERY_BLUE, True)
        mixed = panel(example["mixed_abs_error"], 3, "混合法", r"|C_{\rm mix}-C_*|", VALUE_GREEN, True)
        ramp = VGroup(*(Rectangle(width=.10, height=.20, stroke_width=0, fill_opacity=1,
                                  fill_color=heat(.25*k/63)) for k in range(64))).arrange(RIGHT, buff=0)
        ramp.set_y(-1.15)
        legend = VGroup(ramp, formula("0", 25).next_to(ramp, LEFT),
                        formula("0.25", 25).next_to(ramp, RIGHT))
        begin(2)
        play(2, .66, ReplacementTransform(left, direct), FadeIn(legend))
        begin(3)
        play(3, .62, ReplacementTransform(ref, mixed))

        def outline(cell):
            return SurroundingRectangle(cell, buff=.025, color=ACCENT_RED, stroke_width=3.1)

        pair = VGroup(outline(direct[0][0]), outline(mixed[0][0]))
        last = outline(mixed[0][3])
        residual = formula(r"\frac{1}{64}=0.015625", 29, ACCENT_RED).next_to(ramp, DOWN, buff=.20)
        begin(4)
        play(4, .25, Create(pair))
        play(4, .55, FadeOut(pair))
        play(4, .88, Create(last), FadeIn(residual))

        channels = VGroup()
        for k in range(1, 5):
            color = ACCENT_RED if k == 3 else QUERY_BLUE
            tile = Rectangle(width=2.4, height=.54, color=color, stroke_width=1.3,
                             fill_color=color, fill_opacity=.23)
            channels.add(VGroup(tile, formula(fr"k={k}", 24, color)))
        channels.arrange(RIGHT, buff=0).set_y(-1.02)
        fraction = formula(r"|O|/h=1/4", 29, ACCENT_RED).next_to(channels, DOWN)
        begin(5)
        play(5, .36, FadeOut(last), FadeOut(residual), FadeOut(legend),
             direct.animate.set_opacity(.52), mixed.animate.set_opacity(.52))
        play(5, .77, FadeIn(channels), FadeIn(fraction))

        begin(6)
        play(6, .20, FadeOut(VGroup(direct, mixed, channels, fraction)))
        paper = make_paper_badge("Dettmers et al., 2022 · Fig. 2").shift(.23*LEFT + .10*UP)
        weight = mesh(4, 3, 1.65, 1.58, MUTED).move_to((-4, .72, 0))
        w = formula("W", 29).next_to(weight, UP, buff=.15)
        paths = VGroup()
        output = formula(r"C_{\rm mix}", 40).move_to((4.4, .72, 0))
        for y, color, tex in [(1.48, QUERY_BLUE, r"\mathrm{INT8}\quad X_R W_R"),
                              (.03, ACCENT_RED, r"\mathrm{FP16}\quad X_O W_O")]:
            branch = formula(tex, 32, color).move_to((0, y, 0))
            paths.add(branch, Arrow(weight.get_right(), branch.get_left(), buff=.16, color=color),
                      Arrow(branch.get_right(), output.get_left(), buff=.16, color=color))
        bar = VGroup(*(Rectangle(width=9.6*p, height=.25, stroke_width=0, fill_color=c,
                                 fill_opacity=1) for p,c in [(.001, ACCENT_RED), (.999, "#BBCBE2")]))
        bar.arrange(RIGHT, buff=0).set_y(-1.23)
        note = VGroup(label("离群维度"), formula(r"|O|/h\approx0.1\%", 28, ACCENT_RED))
        note.arrange(RIGHT, buff=.18).move_to((-2.55, -2.06, 0))
        leader = Line(note.get_left()+.11*UP, bar[0].get_bottom(), color=ACCENT_RED, stroke_width=2)
        play(6, .61, Transform(badge, paper), FadeIn(weight), FadeIn(w), Create(paths), FadeIn(output))
        play(6, .88, FadeIn(bar), Create(leader), FadeIn(note))

        begin(7)
        play(7, .22, FadeOut(VGroup(paths, output, bar, leader, note, w, badge)))
        self.remove(header)
        self.add_section_header("EP 30 · QLoRA", "低秩微调")
        base = weight.copy().scale(1.65).move_to((-2.85, .55, 0))
        lock = VGroup(Rectangle(width=.36, height=.25, stroke_width=1.8, color=MUTED),
                      Arc(radius=.13, start_angle=0, angle=PI, color=MUTED).shift(.14*UP))
        base_tag = VGroup(lock, label("冻结"), formula(r"W_{\rm 4\text{-}bit}", 30))
        base_tag.arrange(RIGHT, buff=.16).next_to(base, DOWN, buff=.24)
        a = mesh(2, 5, 1.8, .62, VALUE_GREEN).move_to((1.95, .65, 0))
        b = mesh(4, 2, .62, 1.48, VALUE_GREEN).move_to((4.12, .65, 0))
        update = VGroup(a, b, formula("A").next_to(a, DOWN), formula("B").next_to(b, DOWN),
                        formula(r"\Delta W=BA", 34, VALUE_GREEN).move_to((3.0, 1.99, 0)))
        play(7, .53, Transform(weight, base), FadeIn(base_tag))
        play(7, .85, FadeIn(update))
        self.wait_until(scene_duration)
