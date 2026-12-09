"""The KL-regularized optimum on the two-answer Table 6 example."""
import json
from math import log
from pathlib import Path

from manim import (
    BraceBetweenPoints, Create, DashedVMobject, Dot, DOWN, FadeIn, FadeOut,
    LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT,
    SurroundingRectangle, Text, Transform, UP, ValueTracker, VGroup, always_redraw,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene02OptimalPolicy(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_optimal_policy")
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

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 08", "最优策略")
        badge = make_paper_badge("Rafailov et al., 2023 · Eqs. (3–4)").shift(.23*LEFT + .10*UP)

        def math(tex, x, y, size=36, color=INK):
            return MathTex(tex, font_size=size, color=color).move_to((x, y, 0))

        def label(words, size, color):
            return Text(words, font=SANS_FONT, font_size=size, color=color)

        ys = (1.25, -.35)
        colors = (VALUE_GREEN, ACCENT_RED)
        reference = math(r"x", -5.9, 2.58, color=QUERY_BLUE)
        prompt = label("low-cal", 24, QUERY_BLUE).next_to(reference, RIGHT, buff=.20)
        indices = VGroup()
        for y, tex, quote, color in zip(ys, (r"y_w", r"y_l"),
                                      ("cut back on calories", "lose weight"), colors):
            index = math(tex, -5.78, y, color=color)
            words = label(quote, 20, MUTED).next_to(index, RIGHT, buff=.20)
            indices.add(VGroup(index, words))
        check = math(r"\checkmark", -6.21, ys[0], 23, VALUE_GREEN)
        divider = Line((-1.95, -2.23, 0), (-1.95, 2.82, 0), color=RULE_LINE, stroke_width=1)
        objective = MathTex("J=", r"\mathbb E_\pi[r]", "-", r"\beta D_{\rm KL}(\pi\Vert\pi_{\rm ref})",
                            font_size=41, color=INK).move_to((2.2, 2.55, 0))
        objective[1].set_color(VALUE_GREEN)
        objective[3].set_color(KEY_AMBER)
        slider = Line((.5, 1.25, 0), (4.9, 1.25, 0), color=RULE_LINE, stroke_width=4)
        p = ValueTracker(.50)
        knob = always_redraw(lambda: Dot(slider.point_from_proportion(p.get_value()),
                                         radius=.095, color=QUERY_BLUE))
        slider_label = math(r"\pi(y_w\mid x)", -.52, 1.25, 30, QUERY_BLUE)
        ticks = VGroup(*(math(str(i), end[0], .90, 23, MUTED)
                         for i, end in enumerate((slider.get_start(), slider.get_end()))))
        # Both gauges use the same scale and the same changing Bernoulli policy.
        def gauge(y, value, color):
            return Rectangle(width=max(.012, 4.4*value), height=.17, stroke_width=0,
                             fill_color=color, fill_opacity=.85).move_to((.5, y, 0), aligned_edge=LEFT)

        def kl_ref():
            a = p.get_value()
            return a*log(2*a) + (1-a)*log(2*(1-a))

        meters = VGroup(always_redraw(lambda: gauge(-.08, p.get_value()*log(3), VALUE_GREEN)),
                        always_redraw(lambda: gauge(-.80, kl_ref(), KEY_AMBER)))
        meter_labels = VGroup(math(r"\mathbb E_\pi[r]", -.54, -.08, 29, VALUE_GREEN),
                              math(r"\beta D_{\rm KL}", -.54, -.80, 29, KEY_AMBER))
        guides = VGroup(*(Line((.5, y, 0), (4.9, y, 0), color=RULE_LINE)
                          for y in (-.08, -.80)))
        begin(0)
        play(0, .23, FadeIn(VGroup(reference, prompt, indices, check, divider, badge)), FadeIn(objective))
        play(0, .43, FadeIn(VGroup(slider, ticks, slider_label, guides, meter_labels)), FadeIn(knob), FadeIn(meters))
        play(0, .92, p.animate.set_value(.84))

        begin(1)
        example = label("示例", 23, HEAD_PLUM).move_to((-5.83, 2.55, 0))
        support = math(r"\mathcal Y(x)=\{y_w,y_l\}", -4.33, -1.62, 32)
        beta = math(r"\beta=1.00", -4.42, 2.55, 32)
        weight_rule = math(r"w(y)=\pi_{\rm ref}(y\mid x)\exp(r(x,y)/\beta)", 2.2, 2.56, 37)
        play(1, .18, ReplacementTransform(reference, example), ReplacementTransform(prompt, beta),
             FadeIn(support), ReplacementTransform(objective, weight_rule),
             FadeOut(VGroup(slider, ticks, slider_label, guides, meter_labels, knob, meters)))

        left, span = -.02, 3.38

        def track(y, width, color, fill=0, h=.26):
            return Rectangle(width=width, height=h, stroke_width=1.7, color=color,
                             fill_color=color, fill_opacity=fill).move_to((left, y, 0), aligned_edge=LEFT)

        def bar(i, width):
            rect = track(ys[i], width, colors[i], .76)
            strokes = VGroup()
            if i == 1:
                # Each diagonal stays inside the red bar, including its end caps.
                x = .12
                while x < width-.05:
                    strokes.add(Line((left+x-.07, ys[i]-.11, 0),
                                     (left+x+.05, ys[i]+.11, 0), color=CARD_BG, stroke_width=1.4))
                    x += .16
            return VGroup(rect, strokes)

        rails = VGroup(*(track(y, span, RULE_LINE) for y in ys))
        ends = VGroup(*(math("2", left+span, y-.33, 23, MUTED) for y in ys))
        zeros = VGroup(*(math("0", left, y-.33, 23, MUTED) for y in ys))
        refs = VGroup(*(DashedVMobject(track(y, span/4, KEY_AMBER, h=.36), num_dashes=18) for y in ys))
        factors = VGroup(*(math(tex, -.85, y, 29) for y, tex in zip(ys, (r"e^{\log 3}", "e^0"))))
        values = VGroup(*(math("0.50", 3.96, y, color=KEY_AMBER) for y in ys))
        bars = VGroup(*(bar(i, span/4) for i in range(2)))
        play(1, .41, FadeIn(rails), FadeIn(ends), FadeIn(zeros), Create(refs), FadeIn(values))
        play(1, .58, FadeIn(factors), FadeIn(bars))
        play(1, .78, Transform(bars[0], bar(0, .75*span)),
             Transform(values[0], math("1.50", 3.96, ys[0], color=colors[0])),
             values[1].animate.set_color(colors[1]))
        brace = BraceBetweenPoints((4.61, 1.51, 0), (4.61, -.61, 0), direction=RIGHT, color=HEAD_PLUM)
        total = math("Z=2.00", 5.55, .45, 30, HEAD_PLUM)
        play(1, .97, Create(brace), FadeIn(total))

        begin(2)
        # Build the fraction from separate objects so the brace becomes its denominator.
        numerator = math(r"\pi_{\rm ref}(y\mid x)e^{r(x,y)/\beta}", 3.05, 2.76, 31)
        rule = Line(numerator.get_left()+DOWN*.23, numerator.get_right()+DOWN*.23, color=INK, stroke_width=1.5)
        denom = math("Z(x)", rule.get_x(), rule.get_y()-.20, 27, HEAD_PLUM)
        lhs = math(r"q(y\mid x)=", 0, 0, 33).next_to(rule, LEFT, buff=.14)
        play(2, .36, ReplacementTransform(weight_rule, VGroup(lhs, numerator, rule)),
             ReplacementTransform(VGroup(brace, total), denom))
        identity = MathTex("J=", r"\beta\log Z", "-", r"\beta D_{\rm KL}(\pi\Vert q)",
                           font_size=39, color=INK).move_to((2.18, -1.64, 0))
        identity[1].set_color(HEAD_PLUM)
        play(2, .72, FadeIn(identity))
        box = SurroundingRectangle(identity[3], color=HEAD_PLUM, buff=.10, stroke_width=1.7)
        play(2, .94, Create(box))

        begin(3)
        divides = VGroup(*(math(r"\div 2.00", -.85, y, 28, HEAD_PLUM) for y in ys))
        probs = (.75, .25)
        play(3, .26, ReplacementTransform(factors, divides), FadeOut(refs),
             *(Transform(bars[i], bar(i, span*a/2)) for i, a in enumerate(probs)),
             *(Transform(values[i], math(f"{a:.2f}", 3.96, ys[i], color=colors[i])) for i,a in enumerate(probs)))
        outlines = VGroup(*(track(y, span/2, HEAD_PLUM, h=.37) for y in ys))
        policy = VGroup(*(math(r"\pi", -.71, y, 30, HEAD_PLUM) for y in ys))
        play(3, .47, ReplacementTransform(divides, policy), FadeIn(outlines),
             *(Transform(ends[i], math("1", left+span, y-.33, 23, MUTED)) for i,y in enumerate(ys)),
             *(Transform(bars[i], bar(i, span*a)) for i,a in enumerate(probs)))
        play(3, .70, *(Transform(outlines[i], track(ys[i], span*a, HEAD_PLUM, h=.37))
                        for i,a in enumerate(probs)))
        optimum = math(r"\pi_r=q=(0.75,0.25)", 2.22, -1.11, 31, HEAD_PLUM)
        zero = math("0", identity[3].get_left()[0]+.12, -1.64, 39, HEAD_PLUM)
        residual = math(r"D_{\rm KL}(q\Vert\pi_{\rm ref})\approx0.13>0", -4.24, -2.26, 27, KEY_AMBER)
        play(3, .94, FadeIn(optimum), FadeIn(residual), ReplacementTransform(VGroup(box, identity[3]), zero))
        self.wait_until(scene_duration)
