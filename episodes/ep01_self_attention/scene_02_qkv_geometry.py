"""Five token positions, three learned projections, and one row of dot products."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Axes, Create, DashedLine, Dot, FadeIn, FadeOut, GrowArrow, LaggedStart,
    Line, MathTex, Rectangle, ReplacementTransform, RoundedRectangle, Text,
    TransformFromCopy, VGroup, LEFT, RIGHT, UP, DOWN,
)

from academy_ui.components import make_formula_card, make_paper_badge, make_vector_bar
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, GRID_LINE, INK, KEY_AMBER, MONO_FONT,
    MUTED, PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, SERIF_FONT, VALUE_GREEN,
)

WORDS = ("Law", "never", "perfect", "but", "its")
Q = np.array([(1, 1), (0, 1), (-1, 1), (1, -1), (2, 0)])
K = np.array([(2, 0), (-1, 1), (0, 2), (0.5, -1), (1, 1)])
V = np.array([(2, 0), (0, 1), (0, 1), (0, 1), (0, 0)])


def label(value, size=23, color=INK, font=MONO_FONT):
    return Text(str(value), font=font, font_size=size, color=color)


def row_y(i):
    return 1.25 - 0.70 * i


def number_row(values, color, width):
    cells = make_vector_bar(values, color, cell_w=width, cell_h=0.44, vertical=False)
    for cell, value in zip(cells, values):
        cell.set_fill(color, opacity=0.22 if value else 0.06)
    digits = VGroup(*(label(f"{v:g}", 23, color).move_to(c) for v, c in zip(values, cells)))
    return VGroup(cells, digits)


class Scene02QKVGeometry(AcademicScene):
    def construct(self):
        timing_path = Path(__file__).parent / "output/audio/narration_timings.json"
        scenes = json.loads(timing_path.read_text(encoding="utf-8-sig"))["scenes"]
        timing = next(s for s in scenes if s["scene_id"] == "scene_02_qkv_geometry")
        beats = {b["beat_id"]: b for b in timing["beats"]}
        scene_duration = timing["scene_duration"]

        def begin(beat):
            self.wait_until(beats[beat]["start"])

        self.add_paper_backdrop(show_grid=True)
        self.add_section_header("EP 01 / Q · K · V", "查询与键的平面几何")
        quote = label("The Law will never be perfect, but its application should be just.",
                      22, MUTED, SERIF_FONT).move_to((-6.25, 2.76, 0), aligned_edge=LEFT)
        example = label("示例", 21, MUTED, SANS_FONT).move_to((5.94, 2.76, 0))
        self.add(quote, example, make_paper_badge("Vaswani et al., 2017 · § 3.2.1").shift(LEFT*0.23+UP*0.05))
        words = VGroup(*(label(w, 27, QUERY_BLUE if w == "its" else INK)
                         .move_to((-6.00, row_y(i), 0), aligned_edge=LEFT)
                         for i, w in enumerate(WORDS)))
        self.play(LaggedStart(*(FadeIn(w, shift=DOWN*0.22) for w in words), lag_ratio=0.25),
                  run_time=1.8)

        begin("2.02")
        x_rows = VGroup(*(number_row(row, QUERY_BLUE, 0.49).move_to((-3.32, row_y(i), 0))
                          for i, row in enumerate(np.eye(5))))
        x_title = MathTex(r"X=I_5", color=INK, font_size=34).move_to((-3.32, 2.02, 0))
        focus = RoundedRectangle(width=4.18, height=0.56, corner_radius=0.08,
                                 color=QUERY_BLUE, stroke_width=1.7).move_to((-4.05, row_y(4), 0))
        self.play(FadeIn(x_title), LaggedStart(*(FadeIn(r, shift=RIGHT*0.18) for r in x_rows),
                                             lag_ratio=0.18), run_time=1.5)
        self.play(Create(focus), run_time=0.45)

        begin("2.03")
        tables = []
        for name, values, color, x in zip("QKV", (Q, K, V), (QUERY_BLUE, KEY_AMBER, VALUE_GREEN),
                                          (-0.63, 2.04, 4.80)):
            title = MathTex(fr"{name}=XW^{{{name}}}", color=color, font_size=32).move_to((x, 2.02, 0))
            rows = VGroup(*(number_row(v, color, 0.73).move_to((x, row_y(i), 0))
                            for i, v in enumerate(values)))
            self.play(FadeIn(title), FadeIn(rows[:4]), TransformFromCopy(x_rows[-1], rows[-1]),
                      run_time=0.95)
            tables.append(VGroup(title, rows))

        begin("2.04")
        query, keys, values = tables
        axes = Axes(x_range=(-1.65, 2.70, 0.5), y_range=(-1.24, 2.38, 0.5),
                    x_length=4.35, y_length=3.62, tips=False,
                    axis_config={"color": MUTED, "stroke_width": 1.5, "tick_size": 0.045})
        axes.shift(np.array([-0.70, -0.09, 0])-axes.c2p(0, 0))
        p = axes.c2p
        grid = VGroup(*(Line(p(x,-1.24), p(x,2.38)) for x in np.arange(-1.5,2.6,0.5)),
                      *(Line(p(-1.65,y), p(2.7,y)) for y in np.arange(-1,2.1,0.5)))
        grid.set_stroke(GRID_LINE, width=1.25)
        ticks = VGroup(*(label(f"{x:g}", 15, MUTED).next_to(p(x,0), DOWN, buff=0.09)
                         for x in (-1, 0, 0.5, 1, 2)))
        self.play(FadeOut(VGroup(x_title, x_rows, focus, query[0], query[1][:4], keys[0])),
                  values.animate.scale(0.77).move_to((5.52, 0.36, 0)),
                  FadeIn(grid), Create(axes), FadeIn(ticks), run_time=0.85)
        origin = p(0, 0)
        offsets = [(0.38,0.28), (-0.52,0.15), (0.77,0.05), (0.56,0), (0.48,0.16)]
        key_arrows = VGroup()
        tags = VGroup()
        for i, ((x, y), (dx, dy)) in enumerate(zip(K, offsets)):
            arrow = Arrow(origin, p(x,y), buff=0, color=KEY_AMBER,
                          stroke_width=11 if i == 0 else 3.8, tip_length=0.28 if i == 0 else 0.15)
            if i == 0:
                arrow.set_opacity(0.57)
            key_arrows.add(arrow)
            tags.add(MathTex(r"k_{\mathrm{" + WORDS[i] + "}}", font_size=28, color=KEY_AMBER)
                     .move_to(p(x,y)+np.array([dx,dy,0])))
        q_arrow = Arrow(origin, p(*Q[-1]), buff=0, color=QUERY_BLUE, stroke_width=3.0,
                        tip_length=0.12).set_z_index(2)
        q_tag = MathTex(r"q_{\mathrm{its}}=(2,0)", color=QUERY_BLUE, font_size=28
                        ).next_to(p(2,0), RIGHT, buff=0.18).shift(DOWN*0.28)
        self.play(ReplacementTransform(query[1][-1], q_arrow), FadeIn(q_tag), run_time=0.55)
        self.play(LaggedStart(*(ReplacementTransform(row, arrow) for row, arrow in zip(keys[1], key_arrows)),
                              lag_ratio=0.15), FadeIn(tags), run_time=1.8)

        begin("2.05")
        # Keep a separate signed ruler beside each word so coincident intervals stay legible.
        projections = VGroup()
        feet = VGroup()
        for i, (x, y) in enumerate(K):
            foot = Dot(p(x,0), radius=0.05, color=KEY_AMBER).set_z_index(3)
            feet.add(foot)
            guide = DashedLine(p(x,y), p(x,0), dash_length=0.09,
                               stroke_width=2, color=KEY_AMBER) if y else None
            segment = Line(origin, p(x,0), color=KEY_AMBER, stroke_width=5) if x else foot.copy()
            base = np.array([-3.85,row_y(i),0])
            end = base + RIGHT*0.53*x
            ruler = VGroup(Line(base+DOWN*0.10, base+UP*0.10, stroke_width=1.5, color=MUTED),
                           Dot(end, radius=0.047, color=KEY_AMBER))
            if x:
                ruler.add(Line(base,end,color=KEY_AMBER,stroke_width=4))
            ruler.add(label(f"{x:+g}" if x else "0", 18, KEY_AMBER).next_to(ruler, DOWN, buff=0.06))
            self.play(*([Create(guide)] if guide is not None else []), FadeIn(foot),
                      FadeIn(segment), run_time=0.32)
            self.play(ReplacementTransform(segment, ruler), run_time=0.37)
            projections.add(ruler)

        begin("2.06")
        formula = make_formula_card(["q", r"\cdot", "k", "=", r"\lVert", "q", r"\rVert",
                                     r"\lVert", "k", r"\rVert", r"\cos\theta"],
                                    {"q": QUERY_BLUE, "k": KEY_AMBER}, font_size=32)
        formula.move_to((0.3,-1.94,0))
        self.play(FadeIn(formula, shift=UP*0.15), feet[0].animate.set_color(ACCENT_RED),
                  tags[0].animate.set_color(ACCENT_RED), run_time=1.0)

        begin("2.07")
        scale = MathTex(r"\lVert q_{\mathrm{its}}\rVert=2", color=QUERY_BLUE, font_size=30)
        scale.move_to((-4.40, 2.03, 0))
        self.play(FadeIn(scale), FadeOut(formula), run_time=0.48)
        self.play(*(ruler.animate.stretch(2, 0, about_point=ruler[0].get_center())
                    for ruler in [r[:len(r)-1] for r in projections]),
                  *(FadeOut(r[-1]) for r in projections), run_time=0.55)
        scores = K @ Q[-1]
        animations = []
        for i, (word, score) in enumerate(zip(WORDS, scores)):
            x = -2.5 + i*1.18
            color = ACCENT_RED if i == 0 else INK
            box = Rectangle(width=1.15, height=0.44, stroke_color=color if i == 0 else RULE_LINE,
                            stroke_width=1.5, fill_color=CARD_BG, fill_opacity=1).move_to((x,-2.23,0))
            cell = VGroup(box, label(f"{score:g}", 25, color).move_to(box))
            animations.extend([ReplacementTransform(projections[i][:-1], cell),
                               TransformFromCopy(words[i], label(word,19,color).move_to((x,-1.80,0)))])
        self.play(LaggedStart(*animations, lag_ratio=0.09), run_time=1.8)
        self.wait_until(scene_duration)

