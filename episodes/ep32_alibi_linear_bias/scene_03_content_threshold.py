"""A fixed ALiBi penalty and a continuously varying content score."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Brace, Circle, Create, DashedLine, DecimalNumber, DOWN, FadeIn, FadeOut,
    GrowFromEdge, LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT,
    SurroundingRectangle, Text, TransformFromCopy, UP, ValueTracker, VGroup,
    Write, always_redraw,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SERIF_FONT, VALUE_GREEN,
)


class Scene03ContentThreshold(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_content_threshold")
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
        self.add_section_header("EP 32 / 03", "远处的词何时反超")
        badge = make_paper_badge("示例").shift(LEFT * .32 + UP * .12)
        self.add(badge)

        def tex(expression, color=INK, size=30):
            return MathTex(expression, color=color, font_size=size)

        words = ("The", "big", "gray", "cat")
        xs = (-5.18, -3.88, -2.58, -1.28)
        ys = (1.13, .34, -.45, -1.24)
        base, unit, origin = -1.29, .78, 1.78
        penalties = np.array([1.5, 1., .5, 0.])
        far = ValueTracker(2.)

        def content():
            return np.array([far.get_value(), 1., 2., 0.])

        def weights():
            exps = np.exp(content() - penalties)
            return exps / exps.sum()

        def token(i):
            label = Text(words[i], font="Georgia", font_size=24, color=INK)
            if i in (0, 2):
                mark = Circle(radius=.052, color=QUERY_BLUE, stroke_width=1.7,
                              fill_color=QUERY_BLUE, fill_opacity=float(i == 0))
                return VGroup(mark, label).arrange(RIGHT, buff=.09)
            return label

        labels = VGroup(*(token(i).move_to((x, base-.34, 0)) for i, x in enumerate(xs)))
        row_labels = VGroup(*(token(i).move_to((origin-.18, y, 0), aligned_edge=RIGHT)
                              for i, y in enumerate(ys)))
        baseline = Line((-5.92, base, 0), (-.53, base, 0), color=MUTED, stroke_width=1.4)
        divider = Line((0, -1.83, 0), (0, 2.76, 0), color=RULE_LINE, stroke_width=1)
        slots = VGroup(*(Rectangle(width=3.2, height=.22, color=RULE_LINE,
                                   fill_color=CARD_BG, fill_opacity=1, stroke_width=1)
                         .move_to((origin+1.6, y, 0)) for y in ys))
        zero = Line((origin, ys[-1]-.22, 0), (origin, ys[0]+.22, 0),
                    color=MUTED, stroke_width=1.1)

        def bars():
            result = VGroup()
            for x, z in zip(xs, content() - penalties):
                if z == 0:
                    shape = Line((x-.29, base, 0), (x+.29, base, 0),
                                 color=QUERY_BLUE, stroke_width=3)
                else:
                    shape = Rectangle(width=.58, height=abs(z)*unit, color=QUERY_BLUE,
                                      fill_color=QUERY_BLUE, fill_opacity=.65, stroke_width=1.5)
                    shape.move_to((x, base+z*unit/2, 0))
                result.add(shape)
            return result

        initial = bars()
        bias = VGroup(*(tex(v, ACCENT_RED).move_to((x, .62, 0)) for x, v in
                        zip(xs, ("-1.5", "-1", "-0.5", "0"))))
        frame = SurroundingRectangle(bias, buff=.13, color=QUERY_BLUE, stroke_width=1.5)
        raw = VGroup(*(tex(v, KEY_AMBER).move_to((x, 1.34, 0))
                       for x, v in zip(xs, ("2", "1", "2", "0"))))
        plus = tex("+").next_to(frame, LEFT, buff=.12)
        sums = VGroup(*(tex(v, QUERY_BLUE).move_to((x, -.12, 0))
                        for x, v in zip(xs, ("0.5", "0", "1.5", "0"))))
        equation = MathTex("z_j", "=", "c_j", "+", "b_j", font_size=35, color=INK)
        for i, color in ((0, QUERY_BLUE), (2, KEY_AMBER), (4, ACCENT_RED)):
            equation[i].set_color(color)
        equation.move_to((-3.25, 2.45, 0))
        begin(0)
        play(0, .24, FadeIn(raw), FadeIn(bias), Create(frame), FadeIn(plus), FadeIn(equation))
        play(0, .52, *(TransformFromCopy(VGroup(a, b), s) for a, b, s in zip(raw, bias, sums)))
        play(0, .97, FadeOut(VGroup(raw, bias, frame, plus)),
             *(ReplacementTransform(s, b) for s, b in zip(sums, initial)),
             FadeIn(labels), Create(baseline), Create(divider), FadeIn(slots), FadeIn(row_labels), Create(zero))

        def fills():
            return VGroup(*(Rectangle(width=3.2*p, height=.20, stroke_width=0,
                                      fill_color=VALUE_GREEN, fill_opacity=.87)
                            .move_to((origin+1.6*p, y, 0)) for y, p in zip(ys, weights())))

        begin(1)
        formula = tex(r"a_j=\frac{e^{z_j}}{\sum_k e^{z_k}}", size=35).move_to((3.27, 2.41, 0))
        fill = fills()
        play(1, .91, Write(formula), *(GrowFromEdge(f, LEFT) for f in fill))

        def readout(i):
            number = DecimalNumber(weights()[i], num_decimal_places=2,
                                   font_size=30, color=VALUE_GREEN)
            def update(m):
                p = weights()[i]
                m.set_value(p).move_to((origin+3.2*p, ys[i]+.33, 0))
            update(number)
            return number.add_updater(update)

        begin(2)
        for i in (2, 0):
            marker = Circle(radius=.086, stroke_width=2, color=VALUE_GREEN,
                            fill_color=PAPER_BG, fill_opacity=1)
            marker.add_updater(lambda m, idx=i: m.move_to((origin+3.2*weights()[idx], ys[idx], 0)))
            marker.update()
            play(2, .43 if i == 2 else .88, FadeIn(marker, scale=.2), FadeIn(readout(i)))

        def outlines():
            result = VGroup()
            for x, c, p in zip(xs, content(), penalties):
                if c:
                    result.add(Rectangle(width=.73, height=c*unit, color=KEY_AMBER, stroke_width=1.7)
                               .move_to((x, base+c*unit/2, 0)))
                if p:
                    result.add(Line((x+.28, base+(c-p)*unit, 0), (x+.28, base+c*unit, 0),
                                    color=ACCENT_RED, stroke_width=4))
            return result

        def far_value(m):
            c = far.get_value()
            m.set_value(c).move_to((xs[0], base+c*unit+.23, 0))

        begin(3)
        self.remove(*initial, *fill)
        self.add(always_redraw(bars), always_redraw(fills))
        contour = always_redraw(outlines)
        value = DecimalNumber(2, num_decimal_places=2, font_size=25, color=KEY_AMBER)
        value.add_updater(far_value)
        value.update()
        play(3, .38, FadeIn(contour), FadeIn(value))
        play(3, .92, far.animate.set_value(2.25))

        def difference():
            top = base + far.get_value()*unit
            edge = Line((xs[0]+.46, top-1.5*unit, 0), (xs[0]+.46, top-.5*unit, 0))
            return Brace(edge, RIGHT, buff=.03, color=ACCENT_RED)

        begin(4)
        bracket = always_redraw(difference)
        delta = tex("1.00", ACCENT_RED, 23)
        delta.add_updater(lambda m: m.next_to(bracket, RIGHT, buff=.05))
        delta.update()
        play(4, .32, FadeIn(bracket), FadeIn(delta))
        play(4, .92, far.animate.set_value(2.63))
        begin(5)
        play(5, .53, far.animate.set_value(3.))
        tie_y = base+1.5*unit
        tie = DashedLine((xs[0], tie_y, 0), (xs[2], tie_y, 0), color=QUERY_BLUE, stroke_width=2)
        score = tex("1.50", QUERY_BLUE, 25).next_to(tie, DOWN, buff=.14)
        play(5, .88, FadeOut(bracket), FadeOut(delta), Create(tie), FadeIn(score))
        begin(6)
        play(6, .23, FadeOut(tie), FadeOut(score))
        play(6, .72, far.animate.set_value(3.5))
        high = tex("2.00", PAPER_BG, 24).move_to((xs[0], base+2*unit-.19, 0))
        play(6, .94, FadeIn(high))
        begin(7)
        summary = VGroup()
        for name, val, color in (("内容差", "1.50", KEY_AMBER), ("惩罚差", "1.00", ACCENT_RED),
                                 ("校正差", "0.50", QUERY_BLUE)):
            number = tex(val, color, 28)
            brace = Brace(number, DOWN, buff=.035, color=color).stretch_to_fit_height(.09)
            caption = Text(name, font=SERIF_FONT, font_size=17, color=MUTED).next_to(brace, DOWN, buff=.06)
            summary.add(VGroup(number, brace, caption))
        summary.arrange(RIGHT, buff=.73).move_to((-3.25, -2.24, 0))
        operators = VGroup(*(tex(sign, size=27).move_to((.5*(a.get_x()+b.get_x()), a[0].get_y(), 0))
                             for sign, a, b in zip(("-", "="), summary, summary[1:])))
        play(7, .48, FadeIn(summary[0]), FadeIn(summary[1]), FadeIn(operators[0]))
        play(7, .84, TransformFromCopy(high, summary[2][0]), FadeIn(summary[2][1:]), FadeIn(operators[1]))
        self.wait_until(scene_duration)
