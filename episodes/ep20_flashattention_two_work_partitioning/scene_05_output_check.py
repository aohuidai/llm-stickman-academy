"""Verify the four output rows, then revisit the partitions behind Figure 5(a)."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Create, Dot, DOWN, FadeIn, FadeOut, GrowFromEdge, LEFT, Line,
    MathTex, Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle,
    Text, Transform, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE, RULE_LINE,
    SANS_FONT, VALUE_GREEN,
)


def label(s, size=23, color=INK):
    return Text(s, font=SANS_FONT, font_size=size, color=color)


def math(s, size=33, color=INK):
    return MathTex(s, font_size=size, color=color)


def box(w, h, x, y, color, opacity=.07):
    return Rectangle(width=w, height=h, stroke_color=color, stroke_width=1.4,
                     fill_color=color, fill_opacity=opacity).move_to((x, y, 0))


class Scene05OutputCheck(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_output_check")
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

        brief = json.loads(Path(__file__).with_name("paper_brief.json").read_text("utf-8-sig"))
        example = brief["example"]
        dense, tiled = (np.array(example[k]) for k in ("O_dense64", "O_tiled32"))
        errors = np.max(np.abs(dense - tiled), axis=1)
        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 20 / 05", "逐行验算与前向吞吐")
        badge = make_paper_badge("Dao, 2023").shift(LEFT*.2 + UP*.20)
        self.add(badge)

        ys = [1.05 - i*.67 for i in range(4)]

        def table(array, x):
            rows = VGroup()
            for y, values in zip(ys, array):
                row = VGroup(box(2.76, .67, x, y, HEAD_PLUM))
                for j, value in enumerate(values):
                    row.add(math(f"{value:.2f}", color=HEAD_PLUM).move_to((x-.66+1.32*j, y, 0)))
                rows.add(row)
            return rows

        ref, result = table(dense, -4.25), table(tiled, -.65)
        titles = VGroup(label("稠密基准"), label("分块输出"))
        for title, x in zip(titles, (-4.25, -.65)):
            title.move_to((x, 1.82, 0))
        tag = label("示例", 19, HEAD_PLUM).next_to(ref, DOWN, buff=.22)
        begin(0)
        play(0, .45, FadeIn(ref), FadeIn(titles), FadeIn(tag), FadeIn(result[:2]))
        play(0, .89, FadeIn(result[2:], shift=LEFT*.85))
        scan = Line((-5.65, .78, 0), (.75, .78, 0), color=QUERY_BLUE, stroke_width=3)
        pairs = VGroup()
        begin(1)
        for i, y in enumerate(ys):
            pair = VGroup(*(Dot((x, y, 0), radius=.083, color=c)
                            for x, c in [(2.65, HEAD_PLUM), (2.98, QUERY_BLUE)]))
            pairs.add(pair)
            play(1, (i+1)*.23, Create(scan) if i == 0 else scan.animate.set_y(y-.27),
                 FadeIn(pair))

        precision = VGroup(label("稠密 FP64"), label("分块 FP32"))
        for obj, old in zip(precision, titles):
            obj.move_to(old)
        formula = math(r"\max_j |O_{ij}^{32}-O_{ij}^{64}|", 31).move_to((3.75, 1.85, 0))
        origin = 2.1
        axis = Line((origin, -1.24, 0), (origin, 1.35, 0), color=MUTED)
        unit = math(r"\times 10^{-7}", 26, MUTED).move_to((5.52, -1.59, 0))
        zero = math("0", 24, MUTED).move_to((origin, -1.59, 0))
        bars = VGroup()
        for error, y in zip(errors, ys):
            scaled = error * 1e7
            w = 2.16*scaled
            bar = box(w, .23, origin+w/2, y, HEAD_PLUM, .68)
            bars.add(VGroup(bar, math(f"{scaled:.3f}", 25).next_to(bar, RIGHT, buff=.11)))
        begin(2)
        play(2, .35, FadeOut(scan), Transform(titles, precision), FadeIn(formula), Create(axis))
        play(2, .88, ReplacementTransform(pairs, bars), FadeIn(unit), FadeIn(zero))

        begin(3)
        play(3, .22, FadeOut(VGroup(ref, result, titles, tag, formula, axis, bars, zero, unit)))
        conditions = VGroup(label("A100 80GB SXM4", 23), label("无因果掩码", 22),
                            math(r"d=64,\ H=32,\ B=4", 29)).arrange(RIGHT, buff=.50)
        conditions.move_to((0, 2.36, 0))
        band = SurroundingRectangle(conditions, buff=.15, color=RULE_LINE, stroke_width=1)
        rows = VGroup(*(box(2.85, .38, -3.55, .72-.40*i, QUERY_BLUE) for i in range(4)))
        base = -1.25
        axis_x = .45
        chart = VGroup(label("Fig. 5(a)   前向吞吐   TFLOPs/s", 21).move_to((3.12, 1.65, 0)),
                       Line((axis_x, base, 0), (6.05, base, 0), color=MUTED),
                       Line((axis_x, base, 0), (axis_x, 1.25, 0), color=MUTED))
        for tick in (0, 100, 200):
            y = base + tick*.011
            chart.add(math(str(tick), 22, MUTED).move_to((.05, y, 0)),
                      Line((axis_x, y, 0), (axis_x-.09, y, 0), color=MUTED))
        n = math("N=4096", 27).move_to((3.1, -2.14, 0))
        play(3, .92, FadeIn(conditions), Create(band), Create(chart), FadeIn(rows), FadeIn(n))

        evidence = brief["evidence"]["Figure 5(a)"]
        idx = evidence["sequence"].index("4k")
        columns, captions = VGroup(), VGroup()
        for name, key, x, color in [("FlashAttention", "FlashAttention", 2.0, MUTED),
                                    ("FlashAttention-2", "FlashAttention2", 4.7, QUERY_BLUE)]:
            value = evidence[key][idx]
            h = value*.011
            bar = box(1.06, h, x, base+h/2, color, .78)
            columns.add(bar)
            captions.add(math(str(value), 30, color).next_to(bar, UP, buff=.08),
                         label(name, 19).move_to((x, -1.57, 0)))
        begin(4)
        play(4, .63, *(GrowFromEdge(b, DOWN) for b in columns))
        play(4, .89, FadeIn(captions))

        blocks = VGroup(*(box(2.85, .71, -3.55, y, QUERY_BLUE, .13) for y in (.66, -.50)))
        starts = VGroup(*(Dot(b.get_left(), color=QUERY_BLUE, radius=.09) for b in blocks))
        caption = label("线程块").move_to((-3.55, 1.56, 0))
        begin(5)
        play(5, .57, ReplacementTransform(rows, blocks), FadeIn(caption))
        play(5, .83, FadeIn(starts))
        begin(6)
        writes = VGroup(*(VGroup(Arrow(b.get_right(), b.get_right()+RIGHT*.73, buff=.06,
                                       color=HEAD_PLUM), math(fr"O_{i+1}", 31, HEAD_PLUM)
                                .move_to(b.get_right()+RIGHT*1.08)) for i, b in enumerate(blocks)))
        play(6, .33, FadeOut(starts), Create(writes), Transform(caption, label("分行写回").move_to(caption)))
        windows = VGroup(*(box(1.35, 1.56, x, .08, KEY_AMBER) for x in (-4.3, -2.8)))
        divides = VGroup(*(math(r"\div", color=KEY_AMBER).move_to(w) for w in windows))
        play(6, .62, FadeOut(writes), ReplacementTransform(blocks, windows), FadeIn(divides),
             Transform(caption, label("末端归一").move_to(caption)))
        norm = math(r"A_i/\ell_i", 34, HEAD_PLUM).move_to((-1.06, .08, 0))
        play(6, .94, ReplacementTransform(divides, norm),
             Create(Arrow(windows.get_right(), norm.get_left(), buff=.04, color=HEAD_PLUM)))

        begin(7)
        # Keep the two column windows and split each into its two query blocks.
        arrow = next(m for m in self.mobjects if isinstance(m, Arrow))
        tiles = VGroup(*(box(1.65, .94, x, y, MUTED, .055)
                         for x in (-1.55, .10) for y in (.68, -.26)))
        play(7, .29, FadeOut(VGroup(chart, columns, captions, n, band, conditions, norm, caption, arrow)),
             ReplacementTransform(windows, tiles))
        forward = SurroundingRectangle(VGroup(tiles[0], tiles[2]), buff=.035, color=QUERY_BLUE)
        direction = label("前向", 25, QUERY_BLUE).move_to((-.72, 1.75, 0))
        play(7, .49, Create(forward), FadeIn(direction))
        backward = SurroundingRectangle(tiles[:2], buff=.035, color=KEY_AMBER)
        kv = math(r"\mathrm{d}K_j,\ \mathrm{d}V_j", 34, KEY_AMBER).next_to(backward, DOWN, buff=.24)
        dq = VGroup(math(r"\mathrm{d}Q_i", color=QUERY_BLUE), label("待累加", 21, MUTED)).arrange(RIGHT, buff=.18)
        dq.next_to(tiles[2], RIGHT, buff=.37)
        play(7, .83, Transform(forward, backward), Transform(direction, label("反向", 25, KEY_AMBER).move_to(direction)),
             FadeIn(kv), FadeIn(dq))
        self.wait_until(scene_duration)
