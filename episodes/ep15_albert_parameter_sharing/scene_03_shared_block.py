"""Cross-layer parameter sharing in ALBERT, with the Table 4 control."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Brace, Create, Dot, DOWN, FadeIn, FadeOut, GrowFromEdge, Integer,
    LaggedStart, LEFT, Line, MathTex, Rectangle, RIGHT, RoundedRectangle,
    Text, Transform, UP, ValueTracker, VGroup, linear,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene03SharedBlock(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_shared_block")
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
        self.add_section_header("EP 15 / 03", "跨层共享")
        badge = make_paper_badge("Lan et al., ICLR 2020 · Table 4").shift(LEFT*.24 + UP*.12)

        def label(s, size=22, color=INK):
            return Text(s, font=SANS_FONT, font_size=size, color=color)

        def box(w, h, stroke, fill):
            return RoundedRectangle(width=w, height=h, corner_radius=.07, color=stroke,
                                    stroke_width=1.6, fill_color=fill, fill_opacity=1)

        def segment(x1, y1, x2, y2, color=HEAD_PLUM):
            return Line((x1, y1, 0), (x2, y2, 0), color=color, stroke_width=1.6)

        xs = np.linspace(-5.4, 4.3, 12)
        inputs = VGroup(*(VGroup(*(Rectangle(width=.10, height=.13, stroke_width=0,
            fill_color=color, fill_opacity=alpha) for alpha in (.45, .72, 1))).arrange(RIGHT, buff=.018)
            for color in (QUERY_BLUE, KEY_AMBER))).arrange(DOWN, buff=.17).move_to((-6.12, 0, 0))
        layers, indices, arrows = VGroup(), VGroup(), VGroup()
        for i, x in enumerate(xs):
            frame = box(.53, .98, MUTED, CARD_BG)
            lanes = VGroup(*(Line(LEFT*.15, RIGHT*.15, color=c, stroke_width=3.5)
                             for c in (QUERY_BLUE, KEY_AMBER))).arrange(DOWN, buff=.30)
            layers.add(VGroup(frame, lanes).move_to((x, 0, 0)))
            indices.add(Integer(i+1, font_size=24, color=MUTED).move_to((x, -.77, 0)))
            if i:
                arrows.add(Arrow((xs[i-1]+.28, -.32, 0), (x-.28, -.32, 0), buff=0,
                                 color=MUTED, stroke_width=2, tip_length=.09))

        begin(0)
        play(0, .22, FadeIn(inputs), FadeIn(badge))
        play(0, .94, LaggedStart(*(FadeIn(VGroup(layer, idx)) for layer, idx in zip(layers, indices)),
                                  lag_ratio=.21), LaggedStart(*(Create(a) for a in arrows), lag_ratio=.24))

        weights, stems = VGroup(), VGroup()
        for i, x in enumerate(xs):
            weights.add(VGroup(box(.57, .57, HEAD_PLUM, "#ECE2FC"),
                         MathTex(rf"\theta_{{{i+1}}}", font_size=28, color=HEAD_PLUM)).move_to((x, 1.54, 0)))
            stems.add(segment(x, .49, x, 1.255))
        begin(1)
        play(1, .90, LaggedStart(*(FadeIn(w, shift=DOWN*.18) for w in weights), lag_ratio=.14),
             LaggedStart(*(Create(s) for s in stems), lag_ratio=.14))

        calls = label("调用", color=VALUE_GREEN).move_to((5.55, .47, 0))
        count = Integer(0, font_size=52, color=VALUE_GREEN).next_to(calls, DOWN, buff=.14)
        progress = ValueTracker(0)
        pulse = VGroup(*(Dot(radius=.095, color=c) for c in (QUERY_BLUE, KEY_AMBER)))
        pulse.arrange(DOWN, buff=.11)

        def follow(m):
            m.set_x(np.interp(progress.get_value(), np.arange(13), [-6.12, *xs]))
        pulse.add_updater(follow, call_updater=True)
        count.add_updater(lambda m: m.set_value(int(progress.get_value()+1e-6)).set_x(calls.get_x()))
        begin(2)
        play(2, .16, FadeIn(calls), FadeIn(count), FadeIn(pulse))
        play(2, 1, progress.animate(rate_func=linear).set_value(12))

        shared = VGroup(box(.76, .62, HEAD_PLUM, "#ECE2FC"),
                        MathTex(r"\theta", font_size=40, color=HEAD_PLUM)).move_to((0, 1.8, 0))
        bus = segment(xs[0], 1, xs[-1], 1)
        trunk = segment(0, 1, 0, 1.49)
        taps = VGroup(*(segment(x, .49, x, 1) for x in xs))
        begin(3)
        play(3, .27, FadeOut(weights), FadeOut(stems), FadeOut(pulse))
        play(3, .53, FadeIn(shared), Create(trunk))
        play(3, .95, Create(bus), FadeIn(taps))

        details = VGroup(MathTex(r"\theta", font_size=34, color=HEAD_PLUM),
                         label("Attention", 24), label("FFN", 24),
                         MathTex(r"\ldots", font_size=29, color=MUTED)).arrange(RIGHT, buff=.28)
        expanded = VGroup(box(details.width+.52, .62, HEAD_PLUM, "#ECE2FC"), details).move_to(shared)
        active = 6
        tap = taps[active]
        begin(4)
        play(4, .88, Transform(shared, expanded), bus.animate.set_stroke(opacity=.43),
             FadeOut(VGroup(*(taps[i] for i in range(1, 11) if i != active))),
             tap.animate.set_stroke(width=3), layers[active][0].animate.set_stroke(HEAD_PLUM, 2.6))

        brace = Brace(shared, UP, color=HEAD_PLUM, buff=.05)
        sets = VGroup(label("参数组", 19, HEAD_PLUM), Integer(1, font_size=27, color=HEAD_PLUM)
                      ).arrange(RIGHT, buff=.14).next_to(brace, UP, buff=.06)
        ruler = VGroup(segment(xs[0], -1.17, xs[-1], -1.17, VALUE_GREEN),
                       *(segment(x, -1.24, x, -1.10, VALUE_GREEN) for x in xs))
        begin(5)
        progress.set_value(0)
        pulse.update()
        play(5, .22, Create(ruler), FadeIn(brace), FadeIn(sets), FadeIn(pulse))
        play(5, 1, progress.animate(rate_func=linear).set_value(12))
        pulse.clear_updaters()
        count.clear_updaters()

        begin(6)
        small = VGroup(box(.83, .62, HEAD_PLUM, "#ECE2FC"),
                       MathTex(r"\theta", font_size=38, color=HEAD_PLUM)).move_to((-4.22, 1.13, 0))
        pair_x = (-4.95, -3.49)
        pair_bus = VGroup(segment(*[pair_x[0], .70, pair_x[1], .70]),
                          segment(-4.22, .70, -4.22, .82),
                          *(segment(x, .49, x, .70) for x in pair_x))
        link = Arrow((pair_x[0]+.28, -.32, 0), (pair_x[1]-.28, -.32, 0),
                     buff=0, color=MUTED, stroke_width=2, tip_length=.1)
        play(6, .48, FadeOut(VGroup(*layers[2:], indices, inputs, pulse, arrows, calls, count,
                                    taps[0], tap, taps[-1], bus, trunk, brace, sets, ruler)),
             Transform(shared, small), *(layer.animate.set_x(x) for layer, x in zip(layers[:2], pair_x)))
        title = VGroup(label("Table 4", 24, HEAD_PLUM), label("ALBERT-base", 28),
                       MathTex("E=128", color=MUTED, font_size=30)).arrange(RIGHT, buff=.30)
        title.move_to((-.98, 1.67, 0), aligned_edge=LEFT)
        axis_x = 1.05
        axis = segment(axis_x, -1.14, axis_x, .85, MUTED)
        zero = Integer(0, font_size=21, color=MUTED).next_to(axis, DOWN, buff=.09)
        bars, names, values = VGroup(), VGroup(), VGroup()
        for y, name, n, color in ((.42, "not-shared", 89, MUTED), (-.61, "all-shared", 12, HEAD_PLUM)):
            bar = Rectangle(width=3.88*n/89, height=.30, fill_color=color, fill_opacity=.9,
                            stroke_width=0).move_to((axis_x, y, 0), aligned_edge=LEFT)
            bars.add(bar)
            names.add(label(name, 22).next_to(bar, LEFT, buff=.21))
            values.add(MathTex(rf"{n}\,\mathrm{{M}}", font_size=31, color=color).next_to(bar, RIGHT, buff=.15))
        metric = label("总参数量", 20, MUTED).next_to(title, DOWN, buff=.24).align_to(title, LEFT)
        play(6, 1, Create(pair_bus), Create(link), FadeIn(title), FadeIn(metric), Create(axis),
             FadeIn(zero), FadeIn(names), *(GrowFromEdge(b, LEFT) for b in bars))
        begin(7)
        play(7, .62, LaggedStart(*(FadeIn(v) for v in values), lag_ratio=.75))
        self.wait_until(scene_duration)
