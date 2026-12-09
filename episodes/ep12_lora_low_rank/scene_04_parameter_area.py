"""训练面积 · 从初始前向到单层查询投影的参数计数。"""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Create, DOWN, FadeIn, FadeOut, LEFT, Line, MathTex, Rectangle,
    ReplacementTransform, RIGHT, RoundedRectangle, Square,
    Text, Transform, TransformFromCopy, UP, VGroup, VMobject,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)
from episodes.ep12_lora_low_rank.lora_stage import (
    BASE, EXAMPLE, TARGET, marks, matrix, output_grid, plane, project,
)


def equation(tex, x, y, color=INK, size=36):
    return MathTex(tex, color=color, font_size=size).move_to((x, y, 0))


def label(value, x, y, color=MUTED):
    return Text(value, font=SANS_FONT, font_size=24, color=color).move_to((x, y, 0))


def panel(x, y, w, h, color=RULE_LINE):
    return RoundedRectangle(corner_radius=.10, width=w, height=h, color=color,
                            stroke_width=1.5, fill_color=CARD_BG,
                            fill_opacity=.72).move_to((x, y, 0))


class Scene04ParameterArea(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_parameter_area")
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

        self.add_section_header("EP 12 / 04", "训练面积")
        badge = make_paper_badge("Hu et al., 2022").shift(.20*LEFT + .09*UP)
        scope = label("教学示例", 5.13, 2.65)
        xs = (-4.22, 0, 4.22)
        frames = VGroup(*(panel(x, .49, 3.58, 2.62) for x in xs))
        weights = [matrix(s, EXAMPLE[s], x, .48, c) for s, x, c in
                   zip(("W_0", "A", "B"), xs, (INK, KEY_AMBER, HEAD_PLUM))]
        names = VGroup(*(label(name, x, 2.14, color) for name, x, color in
                         zip(("底座", "降维", "升维"), xs, (INK, KEY_AMBER, HEAD_PLUM))))
        mesh = plane().move_to((4.22, .49, 0))
        self.add(mesh, badge, scope)
        begin(0)
        play(0, .62, FadeIn(frames), FadeIn(names), FadeIn(weights[0]), FadeIn(weights[1]),
             ReplacementTransform(mesh, weights[2]))

        # Show the distribution itself, without implying particular sampled values.
        t = np.linspace(-1.40, 1.40, 101)
        curve = VMobject(color=KEY_AMBER, stroke_width=3.3).set_points_smoothly(
            np.column_stack((t, -.04 + 1.04*np.exp(-2.6*t*t), np.zeros_like(t))))
        axis = Line((-1.46, -.05, 0), (1.46, -.05, 0), color=MUTED, stroke_width=1)
        gaussian = VGroup(axis, curve, equation(r"A_{ij}\sim\mathcal N(0,\sigma^2)", 0, -.43, KEY_AMBER, 28))
        zeros = matrix("B", [[0, 0]]*3, xs[2], .49, HEAD_PLUM)
        footer = equation(r"B=0\quad\Longrightarrow\quad sBA=0", 0, -1.88)
        begin(1)
        play(1, .64, ReplacementTransform(weights[1], gaussian), Transform(weights[2], zeros),
             FadeIn(footer))

        # Use the same projection and the same three sample shapes as the previous shot.
        lattice = output_grid()
        base, targets = marks(BASE, INK), marks(TARGET, ACCENT_RED, hollow=True)
        arrows = VGroup(*(Arrow(project(a), project(b), buff=0, color=HEAD_PLUM,
                                stroke_width=2.5) for a, b in zip(BASE, TARGET)))
        graph = VGroup(lattice, arrows, targets, base)
        graph.scale_to_fit_height(2.15).move_to(frames[2])
        begin(2)
        play(2, .36, ReplacementTransform(weights[2], lattice), FadeIn(targets), FadeIn(arrows))
        play(2, .71, *(ReplacementTransform(a, dot) for a, dot in zip(arrows, base)),
             Transform(footer, equation(r"h_i=W_0x_i+sBAx_i=W_0x_i", 0, -1.88)))

        frozen = label("冻结", xs[0], -1.15)
        gradient = equation(r"\nabla_A L_{\rm task}=sB^\top g x^\top=0", 0, -1.95)
        back = Arrow((5.63, -.08, 0), (5.06, -.08, 0), buff=0, color=HEAD_PLUM)
        begin(3)
        play(3, .44, FadeOut(VGroup(lattice, targets, *base)), FadeIn(zeros),
             FadeIn(back), FadeIn(frozen), frames[0].animate.set_stroke(INK, 2),
             frames[2].animate.set_stroke(HEAD_PLUM, 2), Transform(footer, gradient))
        factors = VGroup(*(label("可训练", x, -1.15, c) for x, c in
                           zip(xs[1:], (KEY_AMBER, HEAD_PLUM))))
        a_symbol = equation("A", 0, .49, KEY_AMBER, 54)
        play(3, .94, FadeOut(back), FadeOut(footer), FadeIn(factors),
             ReplacementTransform(gaussian, a_symbol),
             Transform(zeros, equation("B", xs[2], .49, HEAD_PLUM, 54)))

        side = 2.38
        square = Square(side_length=side, color=INK, stroke_width=2,
                        fill_color=INK, fill_opacity=.13).move_to((-4.15, .47, 0))
        dense = equation(r"d_{\rm in}d_{\rm out}", -4.15, -1.56)
        dims = VGroup(equation("12{,}288", -4.15, 1.99),
                      equation("12{,}288", -5.68, .47).rotate(np.pi/2))
        query = equation("W_q", -4.15, .47, size=49)
        begin(4)
        play(4, .61, ReplacementTransform(frames[0], square), ReplacementTransform(weights[0], query),
             FadeOut(VGroup(frames[1], frames[2], names, a_symbol, zeros, frozen, factors)),
             Transform(scope, label("GPT-3 175B", 5.13, 2.65)), FadeIn(dims), FadeIn(dense))

        thin = side * 2 / 12288
        strips, details, areas = VGroup(), VGroup(), VGroup()
        for x, horizontal, color, tex in ((-.64, True, KEY_AMBER, r"r d_{\rm in}"),
                                          (3.64, False, HEAD_PLUM, r"d_{\rm out}r")):
            w, h = (side, thin) if horizontal else (thin, side)
            strip = Rectangle(width=w, height=h, color=color, stroke_width=.85,
                              fill_opacity=1).move_to((x, .51, 0))
            frame = panel(x+1.10, 1.88, 1.14, .78)
            inset = Rectangle(width=.84 if horizontal else .20, height=.20 if horizontal else .57,
                              color=color, fill_opacity=.56, stroke_width=1).move_to(frame)
            link = Line(strip.get_right() if horizontal else strip.get_top(),
                        frame.get_bottom(), color=MUTED, stroke_width=1.2)
            details.add(VGroup(link, frame, inset))
            strips.add(strip)
            areas.add(equation(tex, x, -1.55, color))
        magnify = label("局部放大", 1.54, 2.66)
        begin(5)
        play(5, .40, *(TransformFromCopy(square, strip) for strip in strips))
        play(5, .79, Create(details), FadeIn(areas), FadeIn(magnify))

        sum_tex = equation(r"r(d_{\rm in}+d_{\rm out})", 1.6, -1.34)
        base_count = equation(r"12{,}288^2=150{,}994{,}944", -4.15, -2.11, size=29)
        low_count = equation(r"2(12{,}288+12{,}288)=49{,}152", 1.6, -2.11, VALUE_GREEN, 31)
        begin(6)
        play(6, .42, ReplacementTransform(areas, sum_tex), dense.animate.set_y(-1.34))
        play(6, .83, FadeIn(base_count), FadeIn(low_count))

        table = VGroup(label("Table 6", -2.3, 2.15), label("WikiSQL", 0, 2.15),
                       equation("W_q", 2.3, 2.15))
        cards, cols, points = VGroup(), VGroup(), VGroup()
        for x, rank, pct in ((-2.35, 1, "68.8"), (2.35, 2, "69.6")):
            card = panel(x, .05, 4.22, 2.68)
            heading = equation(f"r={rank}", x, .76)
            value = equation(pct+r"\%", x+.17, -.30, VALUE_GREEN, 48)
            dot = Square(side_length=.13, stroke_width=0, fill_color=VALUE_GREEN,
                         fill_opacity=1).rotate(np.pi/4).next_to(value, LEFT, buff=.19)
            cards.add(card)
            cols.add(heading)
            points.add(VGroup(dot, value))
        note = VGroup(label("验证准确率", 0, 0), equation(r"(\pm 0.5\%)", 0, 0, size=31))
        note.arrange(RIGHT, buff=.22).move_to((0, -1.94, 0))
        begin(7)
        play(7, .38, ReplacementTransform(square, cards[0]), ReplacementTransform(strips, cards[1]),
             FadeOut(VGroup(dims, query, dense, sum_tex, details, magnify, base_count, low_count)),
             FadeIn(cols), FadeIn(table))
        play(7, .61, FadeIn(points[0]), FadeIn(note))
        play(7, .81, FadeIn(points[1]))
        self.wait_until(scene_duration)
