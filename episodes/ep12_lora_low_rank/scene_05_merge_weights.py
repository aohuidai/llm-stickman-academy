"""EP 12 · 固定适配器的权重合并与逐点验证。"""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Create, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, Line, MathTex,
    ReplacementTransform, RIGHT, RoundedRectangle, Text, Transform,
    TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)
from episodes.ep12_lora_low_rank.lora_stage import (
    BASE, B1, B2, EXAMPLE, TARGET, ZERO, arrow, formula, marker, math,
    output_grid, project,
)


def plate(width, height, center, color=RULE_LINE):
    return RoundedRectangle(width=width, height=height, corner_radius=.09,
                            stroke_color=color, stroke_width=1.4,
                            fill_color=CARD_BG, fill_opacity=1).move_to(center)


def weight(symbol, values, x, y, color):
    rows = []
    for row in values:
        cells = VGroup()
        for value in row:
            number = str(int(value)) if float(value).is_integer() else f"{value:.2f}"
            box = plate(.67, .38, (0, 0, 0), color)
            cells.add(VGroup(box, MathTex(number, font_size=24, color=color)))
        rows.append(cells.arrange(RIGHT, buff=.035))
    data = VGroup(*rows).arrange(DOWN, buff=.04).move_to((x, y, 0))
    title = MathTex(symbol, color=color, font_size=30).next_to(data, UP, buff=.08)
    return VGroup(title, data)


class Scene05MergeWeights(AcademicScene):
    scene_id = "scene_05_merge_weights"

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
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                low = line.get_start().copy()
                low[1] = -2.90
                line.put_start_and_end_on(low, line.get_end())
        self.add_section_header("EP 12", "权重合并")
        badge = make_paper_badge("Hu et al. (2021)").shift(.25 * LEFT + .05 * UP)
        example = Text("示例", font=SANS_FONT, font_size=21, color=MUTED).move_to((5.83, 2.72, 0))
        self.add(badge, example)

        origin = np.array([-5.85, .18, 0])
        diamond = marker(2, origin, QUERY_BLUE).scale(1.6)
        base = weight("W_0", EXAMPLE["W_0"], -2.65, 1.24, INK)
        a = weight("A", EXAMPLE["A"], -3.85, -.83, KEY_AMBER)
        b = weight("B", EXAMPLE["B"], -1.42, -.83, HEAD_PLUM)
        junction = (.43, .18, 0)
        plus = math(r"\oplus", *junction[:2], size=39)
        def link(p, q):
            return Line(p, q, color=MUTED, stroke_width=2, buff=.08)

        def side(tile, direction):
            return tile[1].get_critical_point(direction)

        wires = VGroup(link(origin, side(base, LEFT)), link(origin, side(a, LEFT)),
                       link(side(a, RIGHT), side(b, LEFT)),
                       link(side(b, RIGHT), junction), link(side(base, RIGHT), junction))
        panel = plate(5.1, 3.77, (3.72, .32, 0))
        lattice = output_grid()
        base_point = marker(2, project(BASE[2]), INK)
        targets = VGroup(*(marker(i, project(t), ACCENT_RED, True).scale(1.55)
                           for i, t in enumerate(TARGET)))
        eq = formula(r"x_3=(1,1)^\top")
        begin(0)
        play(0, .38, FadeIn(panel), Create(lattice), FadeIn(diamond), FadeIn(eq))
        play(0, .65, Create(wires), FadeIn(base), FadeIn(a), FadeIn(b), FadeIn(plus))
        pulses = [diamond.copy(), diamond.copy()]
        play(0, 1, *(pulse.animate.move_to(side(tile, LEFT)) for pulse, tile in zip(pulses, (base, a))))
        begin(1)
        play(1, .38, pulses[0].animate.move_to(junction), pulses[1].animate.set_fill(opacity=0))
        play(1, 1, ReplacementTransform(pulses[0], base_point),
             Transform(eq, formula(r"W_0 x_3=(2,1,0)^\top")))
        begin(2)
        first, second = arrow(ZERO, B1, HEAD_PLUM), arrow(B1, B1+B2, VALUE_GREEN)
        play(2, .32, Transform(eq, formula(r"Ax_3=(1,1)^\top")), FadeOut(pulses[1]))
        play(2, .70, Transform(eq, formula(r"BAx_3=(1,1,2)^\top")),
             LaggedStart(Create(first), Create(second), lag_ratio=.75))
        total = arrow(ZERO, B1+B2, HEAD_PLUM)
        play(2, 1, ReplacementTransform(VGroup(first, second), total))
        begin(3)
        scale = math(r"\alpha=1,\ r=2", -1.42, -1.68, KEY_AMBER, width=1.85, size=24)
        play(3, .45, FadeIn(scale), Transform(total, arrow(ZERO, .5*(B1+B2), HEAD_PLUM)),
             Transform(eq, formula(r"s=\alpha/r=1/2")))
        play(3, 1, Transform(total, arrow(BASE[2], TARGET[2], HEAD_PLUM)),
             Create(targets[2]), Transform(eq, formula(r"h_3=(2.50,1.50,1.00)^\top")))
        begin(4)
        delta = weight(r"\Delta W", EXAMPLE["delta_W"], -1.80, .28, HEAD_PLUM)
        base_pos = base.copy().move_to((-4.20, delta.get_center()[1], 0))
        add = math("+", -3.00, .28)
        play(4, .54, Transform(base, base_pos), ReplacementTransform(VGroup(a,b), delta[0]),
             FadeOut(scale), Transform(plus, add), wires.animate.set_opacity(.14),
             Transform(eq, formula(r"\Delta W=sBA")))
        play(4, 1, LaggedStart(*(FadeIn(row[c]) for c in range(2) for row in delta[1]), lag_ratio=.32))
        begin(5)
        merged = weight("W_m", EXAMPLE["W_merged"], .36, .28, VALUE_GREEN)
        equals = math("=", -.72, .28, size=24)
        play(5, .23, FadeIn(equals), FadeIn(merged[0]), Transform(eq, formula(r"W_m=W_0+sBA")))
        for j in range(3):
            play(5, .45+.275*j, *(TransformFromCopy(VGroup(base[1][j][c], delta[1][j][c]),
                                                      merged[1][j][c]) for c in range(2)))
        begin(6)
        center = np.array([-2.35, .18, 0])
        single = VGroup(link(origin, center + .72*LEFT), link(center+.72*RIGHT, junction))
        play(6, .16, FadeOut(VGroup(base,delta,plus,equals,wires)))
        play(6, .30, merged.animate.shift(center-merged[1].get_center()),
             FadeIn(single), Transform(eq, formula(r"h=W_m x")))
        hits = VGroup()
        for step, i in enumerate((2, 0, 1)):
            start = marker(i, origin, QUERY_BLUE)
            hit = marker(i, project(TARGET[i]), VALUE_GREEN)
            if i != 2:
                self.remove(diamond)
                diamond = start
                self.add(diamond)
            pulse = diamond.copy().set_z_index(2)
            play(6, .40+.22*step, pulse.animate.move_to(center))
            anims = [ReplacementTransform(pulse, hit)]
            if i != 2:
                anims.append(Create(targets[i]))
            play(6, .52+.22*step, *anims)
            hits.add(hit)
        begin(7)
        block = plate(6.8, 2.3, (0,.35,0))
        projections = VGroup()
        for name, color in zip(("q","k","v","o"), (VALUE_GREEN,MUTED,MUTED,MUTED)):
            tile = plate(1.23, .82, (0,0,0), color)
            projections.add(VGroup(tile, MathTex("W_"+name, color=color, font_size=35)))
        projections.arrange(RIGHT,buff=.31).move_to((0,.24,0))
        heading = Text("注意力",font=SANS_FONT,font_size=22,color=INK).move_to((0,1.04,0))
        fig = make_paper_badge("Fig. 1").move_to(example)
        play(7,.31, FadeOut(VGroup(single,diamond,panel,lattice,total,base_point,targets,hits,eq)),
             FadeIn(block), FadeIn(heading), ReplacementTransform(merged, projections[0]),
             FadeIn(projections[1:]), ReplacementTransform(example,fig))
        play(7,.53, FadeOut(VGroup(block,heading,projections,fig,badge)))
        corner = (-2.8,-.92,0)
        axes = VGroup(*(Arrow(corner,end,buff=0,color=INK,stroke_width=3,tip_length=.14)
                        for end in ((2.8,-.92,0),(-2.8,1.38,0))))
        labels = VGroup(Text("参数量",font=SANS_FONT,font_size=23,color=INK).next_to(axes[0],DOWN,.15).align_to(axes[0],RIGHT),
                        Text("训练词元",font=SANS_FONT,font_size=23,color=INK).next_to(axes[1],LEFT,.18).align_to(axes[1],UP))
        title = Text("EP 13 · Chinchilla",font=SANS_FONT,font_size=34,color=INK).move_to((0,2.03,0))
        play(7,1, Create(axes), FadeIn(labels), FadeIn(title))
        self.wait_until(scene_duration)
