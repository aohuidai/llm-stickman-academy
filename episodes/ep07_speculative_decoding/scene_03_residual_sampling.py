"""Follow the first rejected proposal from the fifth row to its replacement."""
import json
from pathlib import Path

from manim import (
    Create, Dot, DOWN, FadeIn, FadeOut, LEFT, Line, MathTex, Rectangle,
    ReplacementTransform, RIGHT, Text, TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    QUERY_BLUE, RULE_LINE, SERIF_FONT, VALUE_GREEN,
)


class Scene03ResidualSampling(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_residual_sampling")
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
        self.add_section_header("EP 07", "首拒补抽")
        badge = make_paper_badge("Leviathan et al., 2023 · Alg. 1").shift(LEFT*.22 + UP*.08)

        def math(tex, x, y, color=INK, size=33):
            return MathTex(tex, font_size=size, color=color).move_to((x, y, 0))

        prefix = VGroup(*(make_token_pill(w, VALUE_GREEN, font_size=24)
                          for w in ("japan", "'", "s", "benchmark")))
        bond = make_token_pill("bond", KEY_AMBER)
        VGroup(*prefix, bond).arrange(RIGHT, buff=.12).move_to((-6.16, 2.39, 0), aligned_edge=LEFT)
        example = Text("示例", font=SERIF_FONT, font_size=24, color=MUTED).move_to((5.65, 2.39, 0))
        row = math(r"q_5,\ p_5", 0, .06, size=44)
        self.add(prefix, bond, row, badge)

        words = ("bond", "n", "index", "rate")
        base = -.78
        scale = 2.10

        def chart(cx, symbol, values, color):
            panel = Rectangle(width=6.02, height=3.10, stroke_color=RULE_LINE, stroke_width=1,
                              fill_color=CARD_BG, fill_opacity=.48).move_to((cx, .16, 0))
            title = math(symbol, cx-2.52, 1.30, color, 39)
            axis = Line((cx-2.74, base, 0), (cx+2.74, base, 0), color=MUTED, stroke_width=1.4)
            bars, numbers, labels = VGroup(), VGroup(), VGroup()
            for i, (word, mass) in enumerate(zip(words, values)):
                x = cx + (i-1.5)*1.34
                h = scale*mass
                bars.add(Rectangle(width=.79, height=h, color=color, stroke_width=2,
                                   fill_color=color, fill_opacity=.26).move_to((x, base+h/2, 0)))
                numbers.add(math(f"{mass:.2f}", x, base+h+.24, color))
                labels.add(make_token_pill(word, color, font_size=18).move_to((x, -1.09, 0)))
            return VGroup(panel, title, axis, labels), bars, numbers

        q_frame, q, q_num = chart(-3.27, "q", (.40, .20, .20, .20), KEY_AMBER)
        p_frame, p, p_num = chart(3.27, "p", (.20, .35, .25, .20), QUERY_BLUE)
        begin(0)
        play(0, .33, FadeIn(q_frame), FadeIn(p_frame), FadeIn(example),
             ReplacementTransform(row, VGroup(q, p)))
        play(0, .49, FadeIn(q_num), FadeIn(p_num))
        play(0, .74, *(bar.animate.set_fill(opacity=.81) for bar in (q[0], p[0])))
        ratio = math(r"a(\mathrm{bond})=0.20/0.40=0.50", -2.90, -2.04)
        play(0, 1, FadeIn(ratio))

        def interval(x, y, width, split, colors, names):
            segments, labels = VGroup(), VGroup()
            for lo, hi, color, name in zip((0, split), (split, 1), colors, names):
                mid = x+width*(lo+hi)/2
                segments.add(Rectangle(width=width*(hi-lo), height=.16, color=color,
                                       fill_opacity=.75, stroke_width=1).move_to((mid, y, 0)))
                labels.add(Text(name, font=SERIF_FONT, font_size=21, color=color)
                           .move_to((mid, y+.35, 0)))
            ticks = VGroup(*(math(t, x+width*f, y-.28, MUTED, 25)
                             for f, t in ((0, "0"), (split, f"{split:.2f}"), (1, "1"))))
            return VGroup(segments, labels, ticks)

        def draw_point(x, y, value, color):
            dot = Dot((x, y, 0), radius=.084, color=color)
            value_label = math(value, x, y+.82, color)
            stem = Line(dot.get_top(), value_label.get_bottom()-UP*.04, color=color, stroke_width=1.3)
            return VGroup(dot, stem, value_label)

        begin(1)
        formula = math(r"a(x)=\min\!\left(1,\frac{p(x)}{q(x)}\right)", -2.90, -2.04)
        play(1, .30, ReplacementTransform(ratio, formula))
        gate = interval(.83, -.38, 4.88, .5, (VALUE_GREEN, ACCENT_RED), ("接受", "拒绝"))
        u = draw_point(.83+.70*4.88, -.38, "0.70", ACCENT_RED)
        # Keep the label above the draw clear of the leader.
        gate[1][1].shift(RIGHT*.51)
        play(1, .52, ReplacementTransform(p[0], gate), FadeOut(p[1:]), FadeOut(p_num),
             FadeOut(p_frame[2:]), FadeOut(p_frame[1]))
        play(1, .79, FadeIn(u, shift=DOWN*.15))
        strike = Line(bond.get_left(), bond.get_right(), color=ACCENT_RED, stroke_width=3)
        play(1, 1, Create(strike))

        begin(2)
        # Restore the target histogram before registering its outlines on the draft baseline.
        _, restored, values = chart(3.27, "p", (.20, .35, .25, .20), QUERY_BLUE)
        play(2, .12, FadeOut(u), ReplacementTransform(gate, restored), FadeIn(values),
             FadeIn(p_frame[1:]), FadeOut(formula))
        outlines = restored.copy().shift(LEFT*6.54).set_fill(opacity=0).set_stroke(width=3)
        d_formula = math(r"d=(p-q)_+=(0.00,0.15,0.05,0.00)", -2.54, -2.05)
        play(2, .31, ReplacementTransform(restored, outlines), FadeOut(values),
             FadeOut(p_frame[1:]), FadeOut(q_num), q[0].animate.set_fill(opacity=.26))
        slices = VGroup()
        for i in (1, 2):
            h = outlines[i].height-q[i].height
            cap = Rectangle(width=.79, height=h, color=HEAD_PLUM, fill_opacity=.78,
                            stroke_width=1).next_to(q[i], UP, buff=0)
            slices.add(cap)
        right_title = math(r"d", .76, 1.30, HEAD_PLUM, 39)
        play(2, .49, FadeIn(slices), FadeIn(d_formula), FadeIn(right_title))
        sampled = interval(.83, -.34, 4.88, .75, (HEAD_PLUM, QUERY_BLUE), ("n", "index"))
        # Place names below the scale so the draw marker can descend unobstructed.
        sampled[1].shift(DOWN*1.08)
        normalized = math(r"p'=d/0.20=(0.00,0.75,0.25,0.00)", -2.54, -2.05)
        play(2, .72, TransformFromCopy(slices, sampled[0]), FadeIn(sampled[1:]),
             ReplacementTransform(right_title, math("p'", .76, 1.30, HEAD_PLUM, 39)),
             ReplacementTransform(d_formula, normalized))
        v = draw_point(.83+.60*4.88, -.34, "0.60", HEAD_PLUM)
        play(2, .85, FadeIn(v, shift=DOWN*.16))
        n = make_token_pill("n", QUERY_BLUE).next_to(prefix[-1], RIGHT, buff=.12)
        play(2, 1, FadeOut(bond), FadeOut(strike), TransformFromCopy(sampled[1][0], n))
        self.wait_until(scene_duration)
