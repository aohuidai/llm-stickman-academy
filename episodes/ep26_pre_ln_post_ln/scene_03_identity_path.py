"""Backpropagation along the selected FFN residual edges of six decoder layers."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Circle, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, Indicate,
    LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT,
    RoundedRectangle, SurroundingRectangle, Text, Transform, TransformFromCopy,
    UP, VGroup, linear,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER,
    MUTED, PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def point(x, y):
    return np.array((x, y, 0.0))


def math(tex, x, y, size=30, color=INK):
    return MathTex(tex, color=color, font_size=size).move_to(point(x, y))


def tag(label, x, y, w, h, color):
    box = RoundedRectangle(width=w, height=h, corner_radius=.045,
                           fill_opacity=1, fill_color=PAPER_BG,
                           stroke_color=color, stroke_width=1.7)
    title = Text(label, font=SANS_FONT, font_size=20, color=color)
    title.scale(min(1, (w-.06)/title.width, (h-.06)/title.height))
    return VGroup(box, title).move_to(point(x, y))


def vector(a, b, color=VALUE_GREEN):
    return Arrow(a, b, buff=0, stroke_width=3, tip_length=.13, color=color,
                 max_tip_length_to_length_ratio=.25)


def layer(x, y, pre):
    # Two omitted attention sublayers precede the expanded FFN.
    color = QUERY_BLUE if pre else KEY_AMBER
    panel = RoundedRectangle(width=1.34, height=.88, corner_radius=.07,
                             color=RULE_LINE, stroke_width=1.2, fill_color=CARD_BG,
                             fill_opacity=1).move_to(point(x, y+.19))
    split, join = x-.37, x+(.50 if pre else .12)
    wire = VGroup(Line(point(x-.67, y), point(x+.67, y)),
                  Line(point(split, y), point(split, y+.42)),
                  Line(point(split, y+.42), point(join, y+.42)),
                  Line(point(join, y+.42), point(join, y))).set_stroke(color, 2)
    omitted = math(r"\cdots", x-.53, y+.16, 19, MUTED)
    norm = tag("LN", x+(-.19 if pre else .46), y+(.42 if pre else 0), .32, .26, HEAD_PLUM)
    ffn = tag("F", x+(.19 if pre else -.12), y+.42, .32, .26, KEY_AMBER)
    plus = VGroup(Circle(radius=.125, color=color, fill_color=PAPER_BG,
                         fill_opacity=1, stroke_width=1.5), MathTex("+", font_size=19, color=color))
    plus.move_to(point(join, y))
    return VGroup(panel, wire, omitted, norm, ffn, plus)


class Scene03IdentityPath(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_identity_path")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, f, *animations):
            b = beats[i]
            self.play_timed(b["start"] + f*(b["end"]-b["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 26 / FIG. 1", "从输出逆行六层")
        badge = make_paper_badge("Xiong et al., 2020").shift(LEFT*.18 + UP*.13)
        xs = [-5.2+1.8*k for k in range(6)]
        ys = (1.7, -.5)
        rows = [VGroup(*(layer(x, y, r == 1) for x in xs)) for r, y in enumerate(ys)]
        names = VGroup(*(Text(s, font=SANS_FONT, font_size=22, color=c).move_to(point(-5.66, y))
                         for s, c, y in (("Post-LN", KEY_AMBER, 2.78), ("Pre-LN", QUERY_BLUE, .55))))
        indices = VGroup(*(math(str(i+1), x, 2.55, 21, MUTED) for i, x in enumerate(xs)))
        rails = VGroup(*(vector(point(x+.67, y), point(x+1.13, y), MUTED)
                         for y in ys for x in xs[:-1]))
        heads = VGroup(*(tag("预测", 6, y, .70, .42, INK) for y in ys))
        final = tag("Final LN", 5.02, -.5, .91, .38, HEAD_PLUM)
        rails.add(vector(point(4.47, 1.7), heads[0].get_left(), MUTED),
                  Line(point(4.47, -.5), final.get_left(), color=MUTED),
                  vector(final.get_right(), heads[1].get_left(), MUTED))
        stacks = [row.copy().scale(.75).arrange(DOWN, buff=.14).move_to(point(x, .25))
                  for row, x in zip(rows, (-2.7, 2.7))]
        begin(0)
        self.add(badge, *stacks)
        play(0, .83, *(ReplacementTransform(a, b) for a, b in zip(stacks, rows)),
             FadeIn(names), FadeIn(indices), FadeIn(rails), FadeIn(heads), FadeIn(final))

        begin(1)
        losses = VGroup(*(math(r"\mathcal L", 6, y+.54, 29, VALUE_GREEN) for y in ys))
        sparks = [Dot(point(6, y), radius=.072, color=VALUE_GREEN) for y in ys]
        play(1, .30, FadeIn(losses), *(FadeIn(d) for d in sparks))
        play(1, .59, *(d.animate.set_x(5.02) for d in sparks), Indicate(final, color=HEAD_PLUM))
        play(1, .92, *(d.animate.set_x(4.32) for d in sparks))

        begin(2)
        zoom = SurroundingRectangle(rows[1][-1], buff=.065, color=ACCENT_RED, stroke_width=2)
        pane = RoundedRectangle(width=8.6, height=1.36, corner_radius=.08, color=RULE_LINE,
                                fill_color=PAPER_BG, fill_opacity=1, stroke_width=1.4).move_to(point(-.8, -1.85))
        plus = math(r"\oplus", -.65, -1.92, 39, QUERY_BLUE)
        incoming = vector(point(.96, -1.92), point(-.39, -1.92))
        direct = vector(point(-.9, -1.92), point(-2.25, -1.92))
        branch = vector(point(-.96, -1.80), point(-2.24, -1.37))
        labels = VGroup(math("g", -2.48, -1.92), math("g", -2.48, -1.39))
        play(2, .45, Create(zoom), FadeIn(pane), TransformFromCopy(rows[1][-1][-1], plus),
             TransformFromCopy(sparks[1], incoming), FadeOut(sparks[0]), FadeOut(sparks[1]))
        play(2, .93, TransformFromCopy(incoming, direct), TransformFromCopy(incoming, branch), FadeIn(labels))
        detail = VGroup(plus, incoming, direct, branch, labels)

        begin(3)
        trace = VGroup(*(vector(point(x+.49, -.5), point(x-1.31 if k else -6.12, -.5))
                         for k, x in reversed(list(enumerate(xs)))))
        trace.set_stroke(opacity=.85)
        play(3, .22, FadeOut(detail), FadeOut(pane), FadeOut(zoom))
        play(3, .94, LaggedStart(*(Create(edge) for edge in trace), lag_ratio=.85))
        begin(4)
        units = VGroup(*(math("I", x+.48, -.99, 24, VALUE_GREEN) for x in xs))
        play(4, .53, LaggedStart(*(TransformFromCopy(block[-1], unit)
                                  for block, unit in reversed(list(zip(rows[1], units)))), lag_ratio=.22))
        product = math(r"I\cdots I=I", -.8, -1.85, 43, VALUE_GREEN)
        play(4, .93, FadeIn(pane), TransformFromCopy(units, product))

        begin(5)
        play(5, .18, FadeOut(product), FadeOut(units), FadeOut(trace), Create(zoom))
        # Translate the branch vector unchanged, then join the original tail to its new tip.
        a, b, c = point(-4.53, -2.24), point(-3.14, -2.24), point(-2.38, -1.47)
        g = vector(a, b)
        jg = vector(a, a+c-b, HEAD_PLUM)
        total = vector(a, c, INK)
        formula = VGroup(math(r"g+J^{\mathsf T}g", .69, -1.62, 34),
                         math(r"J=J_F J_{\mathrm{LN}}", .69, -2.15, 26, HEAD_PLUM))
        play(5, .43, TransformFromCopy(rows[1][-1][-1], g),
             TransformFromCopy(rows[1][-1][4], jg))
        play(5, .69, jg.animate.shift(b-a))
        play(5, .96, Create(total), FadeIn(formula),
             FadeIn(math_g := math("g", -3.83, -2.39, 19, VALUE_GREEN)),
             FadeIn(math_j := math(r"J^{\mathsf T}g", -2.21, -1.95, 20, HEAD_PLUM)))

        begin(6)
        post_focus = SurroundingRectangle(rows[0][-1], buff=.065, color=ACCENT_RED, stroke_width=2)
        play(6, .22, FadeOut(VGroup(g, jg, total, formula, math_g, math_j, pane)),
             Transform(zoom, post_focus))
        stamps = [math(r"J_{\mathrm{LN}}^{\mathsf T}", x+.46, 1.15, 24, HEAD_PLUM) for x in xs]
        pulse = Dot(point(4.46, 1.7), radius=.069, color=VALUE_GREEN)
        self.add(pulse)
        for k in reversed(range(6)):
            play(6, .22+(6-k)*.125, pulse.animate(rate_func=linear).set_x(xs[k]-.36),
                 TransformFromCopy(rows[0][k][3], stamps[k]))

        begin(7)
        guides = VGroup(*(DashedLine(point(x-.12, 1.4), point(x-.12, -1.52),
                                     color=MUTED, stroke_width=1.1).set_z_index(-1) for x in xs))
        play(7, .19, FadeOut(VGroup(*stamps)), FadeOut(zoom), pulse.animate.move_to(rows[0][0][4]))
        for k in range(6):
            play(7, .24+k*.085, pulse.animate.move_to(rows[0][k][4]),
                 Indicate(rows[0][k][4], color=VALUE_GREEN), Create(guides[k]))
        matrix = VGroup(*(Rectangle(width=.18, height=.14, color=ACCENT_RED, stroke_width=1,
                                    fill_color=CARD_BG, fill_opacity=1)
                          for _ in range(15))).arrange_in_grid(rows=3, cols=5, buff=.025)
        matrix.move_to(point(xs[-1]-.12, -1.87))
        weight = math(r"W^{2,6}", 0, 0, 32, ACCENT_RED).next_to(matrix, LEFT, buff=.26)
        play(7, .95, TransformFromCopy(rows[0][-1][4], matrix), FadeIn(weight), FadeOut(pulse))
        self.wait_until(scene_duration)
