"""Incremental decoding of the third title word, following a single head."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Create, CubicBezier, DashedVMobject, DOWN, FadeIn, FadeOut,
    GrowFromEdge, LaggedStart, LEFT, Line, MathTex, Rectangle,
    ReplacementTransform, RIGHT, ShowPassingFlash, SurroundingRectangle,
    Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, VALUE_GREEN,
)


class Scene01TokenStep(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_token_step")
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

        def math(tex, x, y, color=INK, size=34):
            return MathTex(tex, color=color, font_size=size).move_to((x, y, 0))

        def cells(x, y, color):
            return VGroup(*(Rectangle(width=.62, height=.39, color=color, stroke_width=1.6,
                                      fill_color=color, fill_opacity=.22) for _ in range(2))
                          ).arrange(RIGHT, buff=.05).move_to((x, y, 0))

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())

        self.add_section_header("EP 31 / 01", "逐词追加")
        badge = make_paper_badge("Fast Transformer Decoding · Shazeer (2019)").shift(LEFT*.24 + UP*.10)
        example = make_token_pill("示例", MUTED, font_size=21).move_to((-5.9, 2.61, 0))
        tokens = [make_token_pill(w, font_size=29).move_to((x, 2.61, 0))
                  for w, x in zip(("Fast", "Transformer", "Decoding"), (-3.86, -1.24, 1.79))]
        third = tokens[2]
        slot = DashedVMobject(third[0].copy().set_fill(opacity=0), num_dashes=32)
        prediction = Rectangle(width=1.47, height=.51, stroke_color=MUTED,
                               stroke_width=1.7).move_to((5.14, 2.61, 0))
        begin(0)
        play(0, .48, FadeIn(badge), FadeIn(example),
             LaggedStart(*(FadeIn(t) for t in tokens[:2]), lag_ratio=.65))
        play(0, .91, Create(slot), FadeIn(third[1], shift=LEFT*.72), Create(prediction))

        ys = (1.02, .43, -.16)
        columns = (-1.73, .95)
        colors = (KEY_AMBER, VALUE_GREEN)
        rows = [[cells(x, y, c) for y in (*ys[:2], -1.25)] for x, c in zip(columns, colors)]
        labels = VGroup(*(math(tex, x, 1.70, c) for tex, x, c in zip(("K", "V"), columns, colors)))
        indices = [math(str(j+1), -.40, y, MUTED, 24) for j, y in enumerate(ys)]

        def frame(x, count, color):
            return Rectangle(width=1.53, height=.59*count, color=color, stroke_width=1.2
                             ).move_to((x, (ys[0]+ys[count-1])/2, 0))

        frames = [frame(x, 2, c) for x, c in zip(columns, colors)]
        x_vec = math("x", -5.14, -.09, size=49)
        ties = VGroup()
        for token, row in zip(tokens, rows[0][:2]):
            a, b = token.get_bottom(), row.get_left() + LEFT*.13
            ties.add(CubicBezier(a, a+DOWN*.44, b+LEFT*.86, b).set_stroke(MUTED, 1.4, .58))
        begin(1)
        third[0].set_fill(INK, 1).set_z_index(-1)
        play(1, .45, ReplacementTransform(slot, third[0]), third[1].animate.set_color(PAPER_BG))

        play(1, .94, TransformFromCopy(third[1], x_vec), Create(ties), FadeIn(labels),
             *(Create(f) for f in frames), *(FadeIn(row) for col in rows for row in col[:2]),
             *(FadeIn(n) for n in indices[:2]))

        def branch(j, y):
            a = x_vec.get_bottom()+DOWN*.06
            b = np.array((columns[j], y-.205, 0))
            return CubicBezier(a, a+DOWN*(.55+.68*j), b+DOWN*.35, b
                               ).set_stroke(colors[j], 2.2).set_z_index(-2)

        branches = [branch(j, -1.25) for j in range(2)]
        formula = math(r"k_3=xP_k,\qquad v_3=xP_v", -2.6, -2.16)
        begin(2)
        play(2, .88, *(Create(b) for b in branches), FadeIn(formula),
             *(TransformFromCopy(x_vec, col[2]) for col in rows))
        begin(3)
        play(3, .83, *(row[2].animate.set_y(ys[2]) for row in rows),
             *(Transform(f, frame(x, 3, c)) for f, x, c in zip(frames, columns, colors)),
             *(Transform(b, branch(j, ys[2])) for j, b in enumerate(branches)), FadeIn(indices[2]))
        begin(4)
        play(4, .84, FadeOut(ties), LaggedStart(*(
            ShowPassingFlash(SurroundingRectangle(col[j], buff=.045, color=c, stroke_width=4))
            for j in range(2) for col, c in zip(rows, colors)), lag_ratio=.22))

        def pointer(y):
            return Arrow((-4.79, .07, 0), (-2.56, y, 0), buff=0, color=QUERY_BLUE,
                         tip_length=.15, stroke_width=3)

        q = pointer(ys[0])
        q_label = math("q", -4.55, .49, QUERY_BLUE)
        score_formula = math(r"q=xP_q,\qquad s_j=q\cdot K_j", -2.6, -2.16)
        scores = np.array([1.3, .5, .85])
        bars = [Rectangle(width=.45, height=s, color=QUERY_BLUE, fill_opacity=.65,
                          stroke_width=1).move_to((3.0+j*.90, -.67+s/2, 0))
                for j, s in enumerate(scores)]
        axis = Line((2.55, -.69, 0), (5.25, -.69, 0), color=MUTED, stroke_width=1)
        ticks = [math(str(j+1), b.get_x(), -.98, MUTED, 25) for j, b in enumerate(bars)]
        begin(5)
        play(5, .32, TransformFromCopy(x_vec, q), FadeIn(q_label), Create(axis),
             ReplacementTransform(formula, score_formula), GrowFromEdge(bars[0], DOWN), FadeIn(ticks[0]))
        for j in (1, 2):
            play(5, .32+.30*j, Transform(q, pointer(ys[j])), GrowFromEdge(bars[j], DOWN), FadeIn(ticks[j]))

        weights = np.exp(scores) / np.exp(scores).sum()
        segments, links = [], []
        top = 1.40
        for j, weight in enumerate(weights):
            height = 2.05 * weight
            segment = Rectangle(width=.55, height=height, color=PAPER_BG, stroke_width=1.6,
                                fill_color=QUERY_BLUE, fill_opacity=.82-.17*j)
            segment.move_to((3.68, top-height/2, 0))
            top -= height
            segments.append(segment)
            links.append(Line(rows[1][j].get_right()+RIGHT*.14, segment.get_left(),
                              color=VALUE_GREEN, stroke_width=1.8))
        softmax = math(r"a_j=\frac{e^{s_j}}{\sum_{r=1}^{3}e^{s_r}},\qquad \sum_j a_j=1",
                       -2.6, -2.18, size=28)
        begin(6)
        play(6, .60, *(ReplacementTransform(b, s) for b, s in zip(bars, segments)),
             FadeOut(axis), *(FadeOut(t) for t in ticks), ReplacementTransform(score_formula, softmax))
        play(6, .92, *(Create(edge) for edge in links))

        out = cells(5.4, .47, VALUE_GREEN)
        chords = [Line(s.get_right(), out.get_left(), color=VALUE_GREEN,
                       stroke_width=1.5+3*w) for s, w in zip(segments, weights)]
        result = math(r"o=\sum_{j=1}^{3}a_j V_j", -2.6, -2.15, size=31)
        dots = math(r"\vdots", 5.25, 1.53, MUTED)
        onward = Arrow(dots.get_top(), prediction.get_bottom(), buff=.08, color=MUTED,
                       stroke_width=2, tip_length=.10)
        begin(7)
        play(7, .52, *(Create(c) for c in chords), TransformFromCopy(rows[1][2], out),
             ReplacementTransform(softmax, result))
        play(7, .91, FadeIn(dots), Create(onward))
        self.wait_until(scene_duration)
