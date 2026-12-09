"""An eight-head decoder cache, built one position at a time."""
import json
from pathlib import Path

from manim import (
    Circle, Create, DashedVMobject, Dot, DOWN, FadeIn, FadeOut, LaggedStart,
    LEFT, Line, MathTex, Polygon, Rectangle, ReplacementTransform, RIGHT,
    RoundedRectangle, Square, Transform, TransformFromCopy, UP, VGroup,
    there_and_back,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, VALUE_GREEN,
)


class Scene01DecodeCache(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_decode_cache")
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
        self.add_section_header("EP 19 / MHA", "逐词留存")
        badge = make_paper_badge("示例").shift(.20 * LEFT + .12 * UP)

        xs = (-3, 0, 3)
        ys = [1.75 - .48 * h for h in range(8)]
        slots = VGroup(*(RoundedRectangle(width=1.68, height=.52, corner_radius=.09,
                        color=RULE_LINE, stroke_width=2, fill_color=CARD_BG,
                        fill_opacity=1).move_to((x, 2.5, 0)) for x in xs))
        words = VGroup(*(MathTex(r"\mathrm{" + word + "}", font_size=32, color=INK)
                         .move_to(slot) for word, slot in zip(("The", "cat", "sat"), slots)))
        cursor = Line(.66 * LEFT, .66 * RIGHT, color=QUERY_BLUE, stroke_width=3)
        cursor.next_to(slots[0], DOWN, buff=.045)
        rails = VGroup(*(Line((-5.8, y, 0), (5.8, y, 0), color=RULE_LINE,
                              stroke_width=1.6).set_z_index(-1) for y in ys))
        heads = VGroup(*(MathTex(fr"h_{{{h}}}", font_size=22, color=MUTED)
                         .move_to((-6.15, y, 0)) for h, y in enumerate(ys)))
        begin(0)
        self.add(badge)
        play(0, .55, FadeIn(slots), FadeIn(words[0]), FadeIn(rails), FadeIn(heads))
        play(0, .86, Create(cursor))

        pair = VGroup(*(Square(side_length=.29, stroke_width=1.6, color=color,
                        fill_color=color, fill_opacity=.85) for color in (KEY_AMBER, VALUE_GREEN)))
        pair.arrange(RIGHT, buff=.09)
        columns = [VGroup(*(pair.copy().move_to((x, y, 0)) for y in ys)) for x in xs]
        legend = MathTex("K", r"\quad", "V", font_size=33, color=INK).move_to((-4.9, -2.32, 0))
        legend[0].set_color(KEY_AMBER)
        legend[2].set_color(VALUE_GREEN)
        begin(1)
        play(1, .30, FadeIn(columns[0][0], shift=.20 * DOWN), FadeIn(legend))
        play(1, .96, LaggedStart(*(TransformFromCopy(columns[0][0], p)
                                   for p in columns[0][1:]), lag_ratio=.18))
        query = Dot(radius=.083, color=QUERY_BLUE).move_to((.57, ys[0], 0))
        begin(2)
        play(2, .42, FadeIn(words[1]), cursor.animate.set_x(0),
             columns[0].animate.set_fill(opacity=.48))
        play(2, .92, LaggedStart(*(FadeIn(p, shift=.22 * DOWN) for p in columns[1]),
                                 lag_ratio=.08), FadeIn(query))

        inputs = VGroup(*(query.copy().move_to((-5.8, y, 0)) for y in ys))
        outputs = VGroup(*(Circle(radius=.105, color=VALUE_GREEN, stroke_width=2,
                           fill_color=PAPER_BG, fill_opacity=1).move_to((5.8, y, 0)) for y in ys))
        begin(3)
        play(3, .28, FadeIn(words[2]), cursor.animate.set_x(3), query.animate.shift(3 * RIGHT),
             columns[1].animate.set_fill(opacity=.48))
        play(3, .61, TransformFromCopy(columns[1], columns[2]))
        play(3, .98, ReplacementTransform(query, inputs), FadeIn(outputs))

        begin(4)
        scan = inputs[0].copy()
        scores = VGroup(*(MathTex(fr"s_{j}", color=KEY_AMBER, font_size=27)
                          .next_to(columns[j][0], RIGHT, buff=.18) for j in range(3)))
        score_rule = MathTex(r"s_j=q_0 k_{0j}^{\mathsf T}/\sqrt{d}", color=INK,
                             font_size=30).move_to((0, -2.30, 0))
        play(4, .18, rails[0].animate.set_stroke(QUERY_BLUE, 2.2, .6), FadeIn(score_rule))
        for j in range(3):
            play(4, .37 + .27*j, scan.animate.move_to(columns[j][0][0]),
                 FadeIn(scores[j], shift=.10*DOWN))
        self.remove(scan)

        begin(5)
        weights = VGroup(*(MathTex(fr"a_{j}", color=VALUE_GREEN, font_size=27)
                           .move_to(s) for j, s in enumerate(scores)))
        softmax = MathTex(r"(a_0,a_1,a_2)=\mathrm{softmax}(s_0,s_1,s_2)",
                          font_size=30, color=INK).move_to(score_rule)
        total = MathTex(r"o_0=\sum_{j=0}^{2}a_j v_{0j}", color=VALUE_GREEN,
                        font_size=30).move_to(score_rule)
        play(5, .39, ReplacementTransform(score_rule, softmax), ReplacementTransform(scores, weights))
        terms = [VGroup(weights[j], columns[j][0][1]).copy() for j in range(3)]
        play(5, .75, ReplacementTransform(softmax, total),
             *(Transform(term, outputs[0].copy().set_fill(VALUE_GREEN, 1)) for term in terms))
        self.remove(*terms)
        outputs[0].set_fill(VALUE_GREEN, 1)
        play(5, .99, LaggedStart(*(o.animate(rate_func=there_and_back).set_fill(VALUE_GREEN, 1)
                                   for o in outputs[1:]), lag_ratio=.21))

        begin(6)
        play(6, .26, FadeOut(outputs), FadeOut(weights), FadeOut(total),
             rails[0].animate.set_stroke(RULE_LINE, 1.6, 1))
        written = VGroup(slots, words, cursor, *columns)
        play(6, .55, written.animate.shift(1.5 * LEFT))
        future = VGroup(*(DashedVMobject(cell.copy().set_fill(opacity=0),
                          num_dashes=8, dashed_ratio=.56).shift(3 * RIGHT)
                          for p in columns[2] for cell in p))
        arrow = Polygon((3.94, 2.45, 0), (4.37, 2.45, 0), (4.37, 2.36, 0),
                        (4.58, 2.50, 0), (4.37, 2.64, 0), (4.37, 2.55, 0),
                        (3.94, 2.55, 0), color=MUTED, stroke_width=2,
                        fill_color=PAPER_BG, fill_opacity=1)
        play(6, .94, Create(arrow), LaggedStart(*(FadeIn(p) for p in future), lag_ratio=.06))
        begin(7)
        play(7, .33, FadeOut(future), FadeOut(arrow))
        groups = VGroup(*(RoundedRectangle(width=12.68, height=1.85, corner_radius=.10,
                          color=HEAD_PLUM, stroke_width=2.2).move_to(
                          (0, (ys[h]+ys[h+3])/2, 0)) for h in (0, 4)))
        play(7, .87, LaggedStart(*(Create(g) for g in groups), lag_ratio=.23))
        self.wait_until(scene_duration)

