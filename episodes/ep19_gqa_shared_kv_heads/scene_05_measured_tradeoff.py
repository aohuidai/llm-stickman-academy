"""Table 1 measurements and the transition from shared KV to query row blocks."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Circle, Create, DashedLine, DOWN, FadeIn, FadeOut, LEFT, Line, MathTex,
    Rectangle, ReplacementTransform, RIGHT, Square, SurroundingRectangle,
    Text, Transform, TransformFromCopy, Triangle, UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene05MeasuredTradeoff(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_measured_tradeoff")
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
        self.add_section_header("EP 19 / TABLE 1", "实测取舍")
        badge = make_paper_badge("Ainslie et al., 2023").shift(.23*LEFT + .08*UP)

        def label(s, size=22, color=INK):
            return Text(s, font=SANS_FONT, font_size=size, color=color)

        def math(s, size=30, color=INK):
            return MathTex(s, font_size=size, color=color)

        def xy(x, y):
            return np.array([x, y, 0.])

        def plot(t, score):
            return xy(-1.35 + 7*t/1.7, -1.65 + 3.9*(score-46.4))

        example_tag = label("示例", 22, MUTED).move_to(xy(-5.85, 2.72))
        bars = VGroup()
        for i, (count, color) in enumerate(zip((8, 2, 1), (QUERY_BLUE, HEAD_PLUM, VALUE_GREEN))):
            bar = Rectangle(width=.34*count, height=.16, stroke_width=0,
                            fill_color=color, fill_opacity=.82)
            bar.move_to(xy(-6.12, 2.05-.43*i), aligned_edge=LEFT)
            bars.add(VGroup(bar, math(str(count), 24, color).next_to(bar, RIGHT, buff=.13)))
        target = bars.copy()
        bars.scale(1.4).move_to(xy(-.8, .5))
        self.add(bars, example_tag, badge)

        axes = VGroup(Line(plot(0, 46.4), plot(1.7, 46.4)),
                      Line(plot(0, 46.4), plot(0, 47.4))).set_stroke(MUTED, 1.7)
        for t in (0, .5, 1, 1.5):
            p = plot(t, 46.4)
            tick = Line(p, p+.08*DOWN, color=MUTED, stroke_width=1.5)
            axes.add(tick, math(f"{t:g}", 20).next_to(tick, DOWN, buff=.06))
        for s in (46.4, 46.6, 46.8, 47., 47.2, 47.4):
            p = plot(0, s)
            tick = Line(p, p+.08*LEFT, color=MUTED, stroke_width=1.5)
            axes.add(tick, math(f"{s:.1f}", 20).next_to(tick, LEFT, buff=.07))
        caption = VGroup(label("Table 1", 23), label("七任务", 18), label("开发集", 18),
                         label("均分", 18)).arrange(RIGHT, buff=.14)
        caption.move_to(xy(-1.55, 2.73), aligned_edge=LEFT)
        units = VGroup(label("TPUv4", 19), math(r"\mathrm{s}/(\mathrm{sample}\cdot\mathrm{chip})", 24))
        units.arrange(RIGHT, buff=.17).move_to(xy(.9, -2.39))
        axes.add(caption, units)
        begin(0)
        play(0, .45, Transform(bars, target))
        play(0, .94, FadeIn(axes))

        models = ("MHA", "GQA", "MQA")
        colors = (QUERY_BLUE, HEAD_PLUM, VALUE_GREEN)
        symbols = (Circle(radius=.10), Square(side_length=.19), Triangle().scale_to_fit_height(.22))
        ruler = VGroup()
        heading = VGroup(label("XXL"), math("H=64", 27)).arrange(RIGHT, buff=.22)
        ruler.add(heading.move_to(xy(-6.12, .34), aligned_edge=LEFT))
        for j, (name, count, symbol, color) in enumerate(zip(models, (64, 8, 1), symbols, colors)):
            symbol.set_fill(color, 1).set_stroke(color, 1).move_to(xy(-5.78+1.26*j, -.67))
            ruler.add(symbol, label(name, 17, color).next_to(symbol, UP, buff=.16),
                      math(str(count), 27).next_to(symbol, DOWN, buff=.14))
        begin(1)
        play(1, .88, FadeIn(ruler))

        plotted = VGroup()
        measurements = ((1.51, 47.2), (.28, 47.1), (.24, 46.6))
        for beat_index, j in enumerate((0, 2, 1), 2):
            t, score = measurements[j]
            p = plot(t, score)
            point = symbols[j].copy().move_to(p).set_z_index(2)
            guides = VGroup(DashedLine(plot(0, score), p), DashedLine(plot(t, 46.4), p))
            guides.set_stroke(colors[j], 1.35, .55)
            offset = xy(-.37, .28) if j == 0 else xy(.52, -.22 if j == 1 else .18)
            leader = Line(p, p+offset, color=colors[j], stroke_width=1.4)
            value = math(f"({t:.2f}, {score:.1f})", 26, colors[j])
            value.next_to(leader.get_end(), LEFT if j == 0 else RIGHT, buff=.08)
            begin(beat_index)
            play(beat_index, .46, TransformFromCopy(symbols[j], point))
            play(beat_index, .9, Create(guides), Create(leader), FadeIn(value))
            plotted.add(point, guides, leader, value)

        def bracket(low, high, equation):
            a, b = plot(.13, low), plot(.13, high)
            lines = VGroup(Line(a, b), Line(a, a+.10*RIGHT), Line(b, b+.10*RIGHT))
            lines.set_stroke(ACCENT_RED, 2.4)
            note = math(equation, 27, ACCENT_RED)
            note.move_to((a+b)/2 + RIGHT*(.89+note.width/2))
            return VGroup(lines, note)

        begin(5)
        delta = bracket(46.6, 47.1, "47.1-46.6=0.5")
        play(5, .74, Create(delta[0]), FadeIn(delta[1]))
        begin(6)
        play(6, .37, Transform(delta, bracket(47.1, 47.2, r"\Delta=0.1")))
        play(6, .57, FadeOut(delta))
        count_ratio = VGroup(label("KV 个数比", 20), math("64/8=8", 29, HEAD_PLUM))
        count_ratio.arrange(RIGHT, buff=.17).move_to(xy(-4.47, -1.94))
        time_ratio = VGroup(label("耗时比", 20), math(r"1.51/0.28\approx5.39", 27, ACCENT_RED))
        time_ratio.arrange(RIGHT, buff=.14).move_to(xy(4.1, 2.73))
        play(6, .94, FadeIn(count_ratio), FadeIn(time_ratio))

        begin(7)
        play(7, .19, FadeOut(VGroup(axes, plotted, ruler, count_ratio, time_ratio)))
        columns, rows = VGroup(), VGroup()
        for i, token in enumerate(("The", "cat", "sat")):
            word = math(r"\mathrm{" + token + "}", 35)
            query = math(rf"q_{{{i},0}}={int(i == 2)}", 34, QUERY_BLUE)
            columns.add(VGroup(word, query).arrange(DOWN, buff=.24))
            rows.add(VGroup(word.copy(), query.copy()).arrange(RIGHT, buff=.45))
        columns.arrange(RIGHT, buff=1.0).move_to(xy(0, .55))
        rows.arrange(DOWN, buff=.35, aligned_edge=RIGHT).move_to(xy(-1.4, .17))
        head = math("h=0", 32, HEAD_PLUM).next_to(rows, UP, buff=.45)
        play(7, .49, ReplacementTransform(bars, columns))
        play(7, .75, ReplacementTransform(columns, rows), FadeIn(head))
        block = SurroundingRectangle(rows[:2], buff=.14, color=QUERY_BLUE, stroke_width=2)
        next_title = VGroup(label("查询行块", 23, QUERY_BLUE), label("FlashAttention-2", 30))
        next_title.arrange(DOWN, aligned_edge=LEFT, buff=.23).next_to(block, RIGHT, buff=.58)
        play(7, .96, Create(block), FadeIn(next_title))
        self.wait_until(scene_duration)
