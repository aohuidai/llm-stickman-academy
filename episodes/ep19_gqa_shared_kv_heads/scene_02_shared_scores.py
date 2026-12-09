"""Two queries read one KV head and normalize independently across positions."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Brace, Circle, Create, Dot, DOWN, FadeIn, FadeOut, LaggedStart, LEFT,
    Line, MathTex, Rectangle, RIGHT, SurroundingRectangle, Text, Transform,
    TransformFromCopy, UP, VGroup, there_and_back,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, VALUE_GREEN,
)


def math_at(tex, x, y, color=INK, size=30):
    return MathTex(tex, color=color, font_size=size).move_to((x, y, 0))


def cell(tex, x, y, color):
    box = Rectangle(width=.96, height=.42, color=color, stroke_width=1.4,
                    fill_color=CARD_BG, fill_opacity=1)
    return VGroup(box, MathTex(tex, color=color, font_size=26)).move_to((x, y, 0))


def cache_strip(y, large=False):
    # Paired key/value bands, with one pair per historical position.
    width, height = (1.32, .23) if large else (1.32, .105)
    columns = VGroup()
    for _ in range(3):
        columns.add(VGroup(*(Rectangle(width=width, height=height, color=c,
                              stroke_width=1, fill_color=c, fill_opacity=.27)
                              for c in (KEY_AMBER, VALUE_GREEN))).arrange(DOWN, buff=.025))
    return columns.arrange(RIGHT, buff=.12).move_to((.25, y, 0))


class Scene02SharedScores(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_shared_scores")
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
        self.add_section_header("EP 19 / 02", "同键异权")
        badge = make_paper_badge("Ainslie et al., 2023").shift(LEFT*.18 + UP*.10)
        ys = [1.4, -1.05]
        dots, frames, old, shared, fans = (VGroup() for _ in range(5))
        for y in ys:
            group = VGroup(*(Dot((-5.25, y+dy, 0), radius=.092, color=QUERY_BLUE)
                             for dy in (.72, .24, -.24, -.72)))
            dots.add(group)
            frames.add(SurroundingRectangle(group, buff=.15, color=HEAD_PLUM, stroke_width=2))
            old.add(*(cache_strip(point.get_y()) for point in group))
            strip = cache_strip(y, large=True)
            shared.add(strip)
            fans.add(VGroup(*(Line(point.get_right(), strip.get_left()+LEFT*.12,
                                   stroke_width=1.5, color=QUERY_BLUE) for point in group)))
        legend = VGroup(math_at("K", 0, 0, KEY_AMBER), math_at("V", 0, 0, VALUE_GREEN))
        legend.arrange(RIGHT, buff=.22).move_to((.25, 2.73, 0))
        begin(0)
        self.add(badge, old, legend, dots, frames)
        play(0, .91, *(Transform(frame, Brace(group, LEFT, color=HEAD_PLUM, buff=.10))
                       for frame, group in zip(frames, dots)))
        begin(1)
        play(1, .32, FadeOut(old))
        play(1, .90, Create(fans), FadeIn(shared))

        xs = (-2.55, 0, 2.55)
        keys = np.array([1, 0, -1])
        values = np.array([2, 4, 6])
        key_row = VGroup(*(cell(str(k), x, 2.13, KEY_AMBER) for x, k in zip(xs, keys)))
        words = VGroup(*(Text(w, font="Georgia", font_size=28, color=INK).move_to((x, 2.73, 0))
                         for x, w in zip(xs, ("The", "cat", "sat"))))
        key_label = math_at("K", -4.9, 2.13, KEY_AMBER)
        begin(2)
        play(2, .38, FadeOut(fans), FadeOut(frames), FadeOut(legend), FadeOut(dots))
        play(2, .93, Transform(shared[0], key_row), FadeIn(words), FadeIn(key_label),
             shared[1].animate.scale(.28).move_to((-5.0, -2.39, 0)))

        bases = (.9, -1.8)
        scores = np.outer([1, -1], keys)
        probs = np.exp(scores)
        probs /= probs.sum(axis=1, keepdims=True)
        rows, guides, queries = [], [], []
        formula = math_at(r"q_h K^T/\sqrt{d}", 5, 2.12, INK, 32)
        for h, (q, base) in enumerate(zip((1, -1), bases)):
            i = h+3
            y = base+.25
            query = math_at(fr"q_{h+1}={q}", -4.9, y, QUERY_BLUE)
            queries.append(query)
            row = VGroup(*(cell(str(n), x, y, QUERY_BLUE) for n, x in zip(scores[h], xs)))
            row.set_z_index(2)
            # A horizontal query bus and one key tap per position.
            lines = VGroup(Line(query.get_right()+RIGHT*.12, (xs[-1], y, 0)),
                           *(Line(key.get_bottom(), (x, y, 0)) for x, key in zip(xs, key_row)))
            lines.set_stroke(MUTED, 1.2, .50).set_z_index(-1)
            begin(i)
            play(i, .31, FadeIn(query), *( [FadeIn(formula)] if h == 0 else [] ))
            connection = Create(lines) if h == 0 else TransformFromCopy(guides[0], lines)
            play(i, .59, connection)
            play(i, .93, LaggedStart(*(TransformFromCopy(key, result)
                 for key, result in zip(key_row, row)), lag_ratio=.22),
                 *([Transform(formula, math_at(r"\sqrt{d}=\sqrt{1}=1", 5, 2.12))]
                   if h == 0 else []))
            rows.append(row)
            guides.append(lines)

        begin(5)
        play(5, .23, FadeOut(VGroup(*guides)), FadeOut(formula), FadeOut(shared[0]), FadeOut(key_label))
        bars, peaks, axes = [], [], VGroup()
        for h, base in enumerate(bases):
            bars.append(VGroup())
            axes.add(Line((-3.30, base, 0), (3.30, base, 0), color=RULE_LINE, stroke_width=2))
            for x, p in zip(xs, probs[h]):
                bar = Rectangle(width=.79, height=1.2*p, color=QUERY_BLUE, stroke_width=1.4,
                                fill_color=QUERY_BLUE, fill_opacity=.54)
                bar.move_to((x, base, 0), aligned_edge=DOWN)
                label = MathTex(fr"\approx {p:.2f}", font_size=24, color=INK).next_to(bar, UP, buff=.08)
                bars[h].add(VGroup(bar, label))
            peaks.append(SurroundingRectangle(bars[h][np.argmax(probs[h])], buff=.07,
                                              color=ACCENT_RED, stroke_width=1.6))
        normalization = math_at(r"a_h=\operatorname{softmax}(s_h)", 0, -2.41, MUTED, 26)
        play(5, .76, Create(axes), FadeIn(normalization),
             *(Transform(rows[h][j], bars[h][j]) for h in range(2) for j in range(3)))
        play(5, .98, *(Create(peak) for peak in peaks))
        value_row = VGroup(*(cell(str(v), x, .30, VALUE_GREEN) for v, x in zip(values, xs)))
        begin(6)
        play(6, .32, FadeIn(value_row), FadeIn(math_at("V", -4.9, .30, VALUE_GREEN)))
        for j in range(3):
            play(6, .53+.21*j, *(obj.animate(rate_func=there_and_back).set_color(VALUE_GREEN)
                                  for obj in (rows[0][j], rows[1][j])),
                 value_row[j].animate(rate_func=there_and_back).scale(1.13))

        begin(7)
        outputs, products, rails = [], [], []
        for h, base in enumerate(bases):
            output = Circle(radius=.56, color=VALUE_GREEN, stroke_width=2,
                            fill_color=CARD_BG, fill_opacity=1).move_to((5.05, base+.28, 0))
            number = math_at(fr"\approx {probs[h] @ values:.2f}", 5.05, base+.28, VALUE_GREEN, 27)
            outputs.append(VGroup(output, number))
            y = base-.18
            rail = VGroup(Line((xs[0], y, 0), (4.00, y, 0)),
                          Line((4.00, y, 0), output.get_left()))
            rails.append(rail.set_stroke(VALUE_GREEN, 1.5, .6))
            products.append(VGroup(*(math_at(fr"a_{{{h+1},{j+1}}}\cdot {v}", x, y,
                                               VALUE_GREEN, 21).add_background_rectangle(
                                               color=PAPER_BG, opacity=1, buff=.02)
                                     for j, (x, v) in enumerate(zip(xs, values)))))
        play(7, .30, *(Create(rail) for rail in rails), *(FadeIn(row) for row in products),
             Transform(normalization, math_at(r"o_h=\sum_t a_{h,t}v_t", 0, -2.41, INK, 26)))
        play(7, .71, *(FadeOut(term, target_position=(4, term.get_y(), 0))
                       for row in products for term in row))
        play(7, .95, *(FadeIn(out) for out in outputs),
             *(Transform(peak, SurroundingRectangle(out, buff=.07, color=ACCENT_RED,
                         stroke_width=1.6)) for peak, out in zip(peaks, outputs)))
        self.wait_until(scene_duration)
