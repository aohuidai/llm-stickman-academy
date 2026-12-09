"""Recover the next-token law by accounting for both sampling branches."""
import json
from pathlib import Path

from manim import (
    Create, DOWN, FadeIn, FadeOut, GrowFromEdge, LEFT, Line, MathTex,
    Rectangle, ReplacementTransform, RIGHT, Text, TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SERIF_FONT, VALUE_GREEN,
)


class Scene04DistributionProof(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_distribution_proof")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        def formula(tex, x, y, color=INK, size=36):
            return MathTex(tex, color=color, font_size=size).move_to((x, y, 0))

        def block(x, y, width, height, color, opacity):
            return Rectangle(width=width, height=height, stroke_color=color, stroke_width=1.8,
                             fill_color=color, fill_opacity=opacity).move_to((x, y, 0))

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 07", "分布等价")
        badge = make_paper_badge("Leviathan et al., 2023 · App. A.1").shift(LEFT*.22 + UP*.09)
        prefix = VGroup(*(make_token_pill(w, VALUE_GREEN) for w in ("japan", "'", "s", "benchmark")),
                        make_token_pill("n", QUERY_BLUE))
        prefix.arrange(RIGHT, buff=.12).move_to((-6.16, 2.39, 0), aligned_edge=LEFT)
        example = Text("示例", font=SERIF_FONT, font_size=24, color=MUTED).move_to((5.65, 2.39, 0))
        panels = VGroup(*(Rectangle(width=6.02, height=3.10, stroke_color=RULE_LINE, stroke_width=1,
                                    fill_color=CARD_BG, fill_opacity=.48).move_to((cx, .16, 0))
                          for cx in (-3.27, 3.27)))
        self.add(panels, prefix, example, badge)

        words = ("bond", "n", "index", "rate")
        xs = [3.27 + (i-1.5)*1.34 for i in range(4)]
        target = (.20, .35, .25, .20)
        draft = (.40, .20, .20, .20)
        base, unit = -.77, 2.10
        labels = VGroup(*(make_token_pill(w, QUERY_BLUE, font_size=18).move_to((x, -1.09, 0))
                          for w, x in zip(words, xs)))
        axis = Line((.54, base, 0), (6, base, 0), color=MUTED, stroke_width=1.4)
        frames, greens, q_bars = VGroup(), VGroup(), VGroup()
        for x, p, q in zip(xs, target, draft):
            h = unit*min(p, q)
            frames.add(block(x, base+unit*p/2, .79, unit*p, QUERY_BLUE, 0).set_z_index(2))
            greens.add(block(x, base+h/2, .79, h, VALUE_GREEN, .83))
            q_bars.add(block(x-6.54, base+unit*q/2, .79, unit*q, KEY_AMBER, .32))
        q_chart = VGroup(q_bars, labels.copy().shift(LEFT*6.54), axis.copy().shift(LEFT*6.54),
                         formula("q", -5.82, 1.30, KEY_AMBER))
        sampled = VGroup(block(2.66, -.34, 3.66, .16, HEAD_PLUM, .75),
                         block(5.10, -.34, 1.22, .16, QUERY_BLUE, .75),
                         make_token_pill("n", HEAD_PLUM, font_size=18).move_to((2.66, -.98, 0)),
                         make_token_pill("index", QUERY_BLUE, font_size=18).move_to((5.10, -.98, 0)))
        self.add(q_chart, sampled)
        begin(0)
        play(0, .19, ReplacementTransform(sampled, VGroup(axis, labels)), FadeIn(frames),
             FadeIn(formula("p", .79, 1.30, QUERY_BLUE)))
        direct = formula(r"q(x)a(x)=\min(p(x),q(x))=m(x)", -2.35, -2.06)
        play(0, .53, *(GrowFromEdge(g, DOWN) for g in greens), FadeIn(direct))
        # A unit of horizontal probability spans five scene units.
        band = VGroup(*(block(-5.77+i+.5, .06, 1, .40, VALUE_GREEN, .83) for i in range(4)))
        for b in band:
            b.set_stroke(PAPER_BG, width=1.6)
        values = VGroup(*(formula(".20", b.get_x(), -.41, VALUE_GREEN, 30) for b in band))
        beta = formula(r"\beta=\sum_x m(x)=.80", -3.27, .99, VALUE_GREEN)
        play(0, .66, FadeOut(q_chart))
        play(0, 1, *(TransformFromCopy(g, b) for g, b in zip(greens, band)),
             FadeIn(values), FadeIn(beta))

        begin(1)
        reject = block(-1.27, .06, 1, .40, HEAD_PLUM, .10)
        hatch = VGroup()
        for j in range(-1, 7):
            offset = j*.16
            lo, hi = max(0, -offset), min(.30, 1-offset)
            if hi > lo:
                hatch.add(Line((-1.77+offset+lo, -.14+lo*4/3, 0),
                               (-1.77+offset+hi, -.14+hi*4/3, 0), color=HEAD_PLUM, stroke_width=1))
        reject_note = formula(r"1-\beta=.20", -2.05, -.82, HEAD_PLUM, 32)
        play(1, .26, FadeIn(reject), Create(hatch), FadeIn(reject_note))
        condition = formula(r"p'(\mathrm{n})=.75", xs[1], 1.27, HEAD_PLUM)
        track = block(xs[1], .71, 1.80, .16, MUTED, 0)
        conditional = block(xs[1]-.225, .71, 1.35, .16, HEAD_PLUM, .78)
        play(1, .62, FadeIn(condition), FadeIn(track), GrowFromEdge(conditional, LEFT))
        weight = formula(r".20\times.75=.15", xs[1], 1.27, HEAD_PLUM)
        play(1, .83, ReplacementTransform(condition, weight), FadeOut(track))

        def cap(i):
            h = (target[i]-min(target[i], draft[i]))*unit
            return block(xs[i], greens[i].get_top()[1]+h/2, .79, h, HEAD_PLUM, .73)

        play(1, 1, ReplacementTransform(conditional, cap(1)))

        begin(2)
        single = formula(r"m(x)+(1-\beta)p'(x)=p(x)", -2.35, -2.06)
        totals = VGroup(*(formula(f"{p:.2f}", x, base+unit*p+.26, QUERY_BLUE, 30)
                          for x, p in zip(xs, target)))
        play(2, .34, FadeOut(weight), GrowFromEdge(cap(2), DOWN), FadeIn(totals),
             ReplacementTransform(direct, single))
        sequence = formula(r"P_{\mathrm{out}}(x_{1:T})=\prod_{t=1}^{T}p(x_t\mid x_{<t})", -2.35, -2.04)
        sequence.scale_to_fit_height(.78)
        nikkei = make_token_pill("nikkei", QUERY_BLUE).next_to(prefix[-1], RIGHT, buff=.88)
        link = Line(prefix[-1].get_right()+RIGHT*.06, nikkei.get_left()-RIGHT*.06,
                    color=QUERY_BLUE, stroke_width=1.8)
        play(2, .78, ReplacementTransform(single, sequence), Create(link))
        play(2, 1, TransformFromCopy(prefix[-1], nikkei))
        self.wait_until(scene_duration)
