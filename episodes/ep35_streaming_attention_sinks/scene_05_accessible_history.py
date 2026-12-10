"""Figure 3, Table 2, and a direct-read probe on the rolling cache."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Circle, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut,
    FadeTransform, LEFT, Line, MathTex, Rectangle, ReplacementTransform,
    RIGHT, Text, Transform, UP, VGroup, VMobject, linear,
)

from academy_ui.components import make_attention_chord, make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def label(value, size=22, color=INK):
    return Text(value, font=SANS_FONT, font_size=size, color=color)


def math(value, size=32, color=INK):
    return MathTex(value, font_size=size, color=color)


def experiment(source, length, capacity):
    return VGroup(label(source), label("Llama-2-7B   /   PG19", color=MUTED),
                  math(length), math(f"C={capacity}")).arrange(RIGHT, buff=.38).move_to((0, 2.53, 0))


def curve(points, color):
    return VMobject().set_points_as_corners(points).set_stroke(color, 3.4)


class Scene05AccessibleHistory(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_accessible_history")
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
        self.add_section_header("EP 35 / 05", "能预测多远，能回看哪里")
        badge = make_paper_badge("Xiao et al.  /  ICLR 2024").shift(LEFT*.25 + UP*.18)
        meta = experiment("图 3", r"20\mathrm{K}", 2048)
        note = label("趋势示例", 18, MUTED).move_to((0, -2.13, 0))
        axes, headings, cursors = VGroup(), VGroup(), VGroup()
        prefixes, traces = [], []
        split = 2048 / 20000
        for i, center in enumerate((-3.225, 3.225)):
            left, width = center - 2.57, 5.14
            y0 = -1.34
            def point(t, y):
                return np.array([left + width*t, y, 0])

            def low(t):
                return -.95 + .076*np.sin(75*t) + .044*np.cos(119*t)

            heading = VGroup(label(("纯滑窗", "StreamingLLM")[i]),
                             math(("0+2048", "4+2044")[i])).arrange(RIGHT, buff=.36)
            headings.add(heading.move_to((center, 1.83, 0)))
            axis = VGroup(Line(point(0, 1.19), point(0, y0), color=MUTED),
                          Line(point(0, y0), point(1, y0), color=MUTED),
                          DashedLine(point(split, y0), point(split, .85), color=KEY_AMBER),
                          label("逐出", 16, KEY_AMBER).move_to(point(split, 1.05)),
                          label("PPL", 18).move_to(point(0, 1.38)),
                          math("0", 22).move_to(point(0, -1.59)),
                          math(r"20\mathrm{K}", 23).move_to(point(.97, -1.59)))
            axes.add(axis)
            cursor = Dot(point(0, y0), radius=.06, color=QUERY_BLUE)
            cursors.add(cursor)
            prefixes.append(curve([point(t, low(t)) for t in np.linspace(0, split, 12)], INK))
            points = []
            for t in np.linspace(split, 1, 80):
                rise = min(1, (t-split)/.08)
                y = low(t) + (1.63 + .16*np.sin(53*t))*rise if i == 0 else low(t)
                points.append(point(t, y))
            traces.append(curve(points, (ACCENT_RED, VALUE_GREEN)[i]))

        begin(0)
        play(0, .42, FadeIn(meta), FadeIn(headings), FadeIn(axes), FadeIn(note), FadeIn(badge))
        self.add(cursors)
        play(0, .92, *(Create(p, rate_func=linear) for p in prefixes),
             cursors.animate(rate_func=linear).shift(RIGHT*width*split))
        begin(1)
        faint = traces[1].copy().set_stroke(opacity=.36)
        play(1, .93, Create(traces[0], rate_func=linear), Create(faint, rate_func=linear),
             cursors.animate(rate_func=linear).shift(RIGHT*width*(1-split)))
        begin(2)
        play(2, .87, Create(traces[1], rate_func=linear))
        self.remove(faint)

        begin(3)
        play(3, .30, FadeOut(VGroup(axes, cursors, note, *prefixes, *traces)),
             ReplacementTransform(meta, table_meta := experiment("表 2", r"400\mathrm{K}", 4096)))
        methods, values, budgets = VGroup(), VGroup(), VGroup()
        for i, center in enumerate((-3.225, 3.225)):
            methods.add(label(("纯滑窗", "StreamingLLM")[i], 30).move_to((center, 1.35, 0)))
            number = MathTex(("3359", "9")[i], (".95", ".59")[i], color=INK, font_size=68)
            number[0].set_color((ACCENT_RED, VALUE_GREEN)[i])
            values.add(VGroup(label("PPL", 19, MUTED), number).arrange(RIGHT, buff=.25)
                       .move_to((center, .30, 0)))
            a, b = np.array([center-2.25, -.55, 0]), np.array([center+2.25, -.55, 0])
            budgets.add(VGroup(Line(a, b), Line(a, a+UP*.12), Line(b, b+UP*.12)).set_color(MUTED))
            budgets[-1].add(math(("0+4096", "4+4092")[i]).move_to((center, -1, 0)))
        play(3, .62, FadeTransform(headings, methods))
        play(3, .93, FadeIn(values[0]), FadeIn(budgets[0]))
        begin(4)
        play(4, .8, FadeIn(budgets[1]), FadeIn(values[1]))

        begin(5)
        play(5, .18, FadeOut(VGroup(table_meta, methods, values, budgets)))
        xs = [-4.9 + 1.4*j for j in range(8)]
        physical = [0, 1, 2, 3, 8, 9, 6, 7]
        frames, contents, reads, indices = VGroup(), VGroup(), VGroup(), VGroup()

        def kv(token, x):
            return VGroup(math(f"k_{{{token}}}", 31, KEY_AMBER), math(f"v_{{{token}}}", 31, VALUE_GREEN)
                          ).arrange(DOWN, buff=.12).move_to((x, 1.35, 0))

        def read(token, j):
            return math(f"x_{{{token}}}", 36, HEAD_PLUM if j < 4 else QUERY_BLUE).move_to((xs[j], -.8, 0))

        for j, (x, token) in enumerate(zip(xs, physical)):
            frame = Rectangle(width=1.12, height=.98, color=HEAD_PLUM if j < 4 else MUTED,
                              fill_color=CARD_BG, fill_opacity=1, stroke_width=2).move_to((x, 1.35, 0))
            frames.add(frame)
            contents.add(kv(token, x))
            reads.add(read(sorted(physical)[j], j))
            indices.add(math(str(j), 23, MUTED).move_to((x, -1.38, 0)))
        labels = VGroup(label("读取", 18).move_to((-6.03, -.8, 0)),
                        label("位置", 18, MUTED).move_to((-6.03, -1.38, 0)))
        ticks = VGroup(*(math(str(j), 24).move_to((-4.9+.97*j, 2.54, 0)) for j in range(11)))
        history = VGroup(label("历史", 18).move_to((-6, 2.54, 0)),
                         Line((-5.1, 2.23, 0), (5.05, 2.23, 0), color=RULE_LINE))
        ring = Circle(radius=.22, color=ACCENT_RED).move_to(ticks[5])
        cursor = Dot(ticks[9].get_bottom()+DOWN*.18, radius=.055, color=QUERY_BLUE)
        pointer = Arrow((xs[6], .14, 0), (xs[6], .82, 0), buff=.03, color=KEY_AMBER)
        play(5, .58, FadeIn(VGroup(history, ticks, frames, contents, reads, indices, labels, cursor, pointer)))
        # Route the probe through the central gutter and stop short of both readable groups.
        joint = np.array([0., .04, 0.])
        probe = VGroup(*(DashedLine(a, b, color=ACCENT_RED, stroke_width=2)
                        for a, b in [(ring.get_bottom(), joint), (joint, (-2.8, -.43, 0)),
                                     (joint, (2.8, -.43, 0))]))
        play(5, .95, Create(ring), Create(probe))
        begin(6)
        play(6, .48, cursor.animate.shift(RIGHT*.97), Transform(contents[6], kv(10, xs[6])),
             pointer.animate.shift(RIGHT*1.4))
        play(6, .85, *(Transform(reads[j], read(j+3, j)) for j in range(4, 8)),
             *(r.animate.scale(1.1) for r in reads[:4]))
        begin(7)
        play(7, .27, FadeOut(VGroup(history, ticks, contents, reads, indices, labels, cursor,
                                     pointer, ring, probe, *frames[4:])))
        sink = VGroup(Rectangle(width=3.05, height=1.0, color=HEAD_PLUM, fill_color=CARD_BG,
                                fill_opacity=1), label("Sink Token", 34, HEAD_PLUM)).move_to((-3.35, -.55, 0))
        title = VGroup(label("§3.3", 25, MUTED), label("预训练", 28)).arrange(RIGHT).move_to((0, 2.5, 0))
        queries = VGroup(*(math(f"q_{j}", 40, QUERY_BLUE).move_to((x, -.55, 0))
                           for j, x in enumerate((.4, 2.35, 4.3), 1)))
        play(7, .59, FadeTransform(frames[:4], sink), FadeIn(title), FadeIn(queries),
             FadeIn(label("可学习", 20, MUTED).next_to(sink, DOWN)))
        arcs = VGroup(*(make_attention_chord(q.get_top()+UP*.12, sink.get_top()+UP*.32,
                                              .45, HEAD_PLUM, .65+.22*j) for j, q in enumerate(queries)))
        play(7, .92, Create(arcs), FadeIn(math("?", 48, HEAD_PLUM).next_to(sink, UP, buff=.05)))
        self.wait_until(scene_duration)
