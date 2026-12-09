"""Follow the first token through projection, selection and output weighting."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, GrowArrow, LEFT,
    Line, MathTex, Rectangle, ReplacementTransform, RIGHT, Text, Transform,
    TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)
from episodes.ep18_switch_top_one_routing.switch_visuals import box, math


class Scene02TopOneGate(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_top_one_gate")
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
        self.add_section_header("EP 18", "单项门控")
        badge = make_paper_badge("Fedus et al., 2021").shift(LEFT*.24 + UP*.15)

        def label(word, x, y, color=MUTED):
            return Text(word, font=SANS_FONT, font_size=22, color=color).move_to((x, y, 0))

        self.add(badge, label("示例", 5.98, 2.77))
        rows = (1.30, -.10)
        x = math("x_1", -5.81, .60, QUERY_BLUE, 42)
        word = label("More", -5.81, .13)
        matrix = math(r"\begin{bmatrix}w_1^\top\\[4pt] w_2^\top\end{bmatrix}",
                      -4.68, .60, INK, 37)
        weights = math("W_r", -4.68, 1.60, MUTED)
        h = math("h=W_r x_1", -3.68, -.65, INK, 33)
        junction = Dot((-3.68, -.30, 0), radius=.045, color=QUERY_BLUE)
        products = VGroup(*(Line((-4.10, y, 0), junction.get_center(),
                                 color=QUERY_BLUE, stroke_width=2) for y in (.88, .32)))
        begin(0)
        play(0, .38, FadeIn(x), FadeIn(word), FadeIn(matrix), FadeIn(weights))
        play(0, .88, Create(products), FadeIn(junction), FadeIn(h))

        zero = -2.36
        experts = [box(3.00, y, 1.28, .74).set_fill(CARD_BG, 1) for y in rows]
        names = [math(fr"E_{i+1}", 3, y, size=38) for i, y in enumerate(rows)]
        scores = [math(s, zero+.45, y, KEY_AMBER, 37) for s, y in zip((r"\ln 4", "0"), rows)]
        candidate = [DashedLine((1.76, y, 0), e.get_left(), color=MUTED,
                                stroke_width=1.5) for y, e in zip(rows, experts)]
        heading = math("h_i", -.62, 2.06)
        begin(1)
        for i in range(2):
            play(1, .43+.48*i, TransformFromCopy(h, scores[i]), FadeIn(experts[i]),
                 FadeIn(names[i]), Create(candidate[i]), *([FadeIn(heading)] if i == 0 else []))

        def bar(width, y):
            return box(zero+width/2, y, width, .31, KEY_AMBER, .72)

        def endpoint(tex, rect):
            return MathTex(tex, font_size=33, color=KEY_AMBER).next_to(
                rect.get_corner(UP + RIGHT), UP, buff=.11)

        bars = [bar(width, y) for width, y in zip((3.90, .975), rows)]
        values = [endpoint(s, b) for s, b in zip(("4", "1"), bars)]
        begin(2)
        play(2, .24, Transform(heading, math("e^{h_i}", -.62, 2.06)))
        play(2, .90, *(ReplacementTransform(s, b) for s, b in zip(scores, bars)),
             *(FadeIn(v) for v in values))

        # Probability tracks use the same [0,1] scale on both expert rows.
        unit = 3.90
        normalized = [bar(unit*p, y) for p, y in zip((.8, .2), rows)]
        tracks = VGroup(*(Rectangle(width=unit, height=.31, color=RULE_LINE, stroke_width=1.4)
                          .move_to((zero+unit/2, y, 0)).set_z_index(-1) for y in rows))
        eq1 = math(r"(1)\quad p_i(x_1)=\frac{e^{h_i}}{\sum_{j=1}^{2}e^{h_j}}"
                   r"\qquad (p_1,p_2)=\frac{(4,1)}{4+1}", -.65, -1.90, size=35)
        begin(3)
        play(3, .54, Create(tracks), Transform(heading, math("p_i(x_1)", -.62, 2.06)),
             *(Transform(b, n) for b, n in zip(bars, normalized)),
             *(Transform(v, endpoint(s, n)) for v, s, n in zip(values, ("0.80", "0.20"), normalized)))
        play(3, .94, FadeIn(eq1))

        route = Line(bars[0].get_right(), experts[0].get_left(), color=HEAD_PLUM, stroke_width=3)
        begin(4)
        play(4, .45, bars[0].animate.set_stroke(HEAD_PLUM, 3), FadeOut(candidate[1]))
        play(4, .90, ReplacementTransform(candidate[0], route),
             experts[0].animate.set_stroke(HEAD_PLUM, 3), names[1].animate.set_color(MUTED))

        base = experts[0].get_right() + RIGHT*.20
        vector = Arrow(base, base+RIGHT*1.82+UP*.91, buff=0, color=VALUE_GREEN, stroke_width=5)
        original = vector.copy().set_fill(opacity=0).set_stroke(VALUE_GREEN, 1.5, .55)
        pulse = Dot(route.get_start(), color=QUERY_BLUE, radius=.082)
        coords = math("(2,1)", 5.32, 1.29, VALUE_GREEN)
        branch = label("专家分支", 5.32, .73, VALUE_GREEN)
        begin(5)
        play(5, .47, FadeIn(pulse), pulse.animate.move_to(base))
        play(5, .90, FadeOut(pulse), GrowArrow(vector), FadeIn(coords), FadeIn(branch))

        times = math(r"\times", base[0], .68, KEY_AMBER)
        corner = (bars[0].get_right()[0], .68, 0)
        gate = VGroup(DashedLine(bars[0].get_right()+DOWN*.04, corner),
                      DashedLine(corner, times.get_left()+LEFT*.06)).set_stroke(KEY_AMBER, 2)
        begin(6)
        play(6, .45, Create(gate), FadeIn(times))
        play(6, .92, vector.animate.scale(.8, about_point=base), FadeOut(coords))

        eq2 = math(r"(2)\quad y=p_1(x_1)E_1(x_1)=0.80\,(2,1)=(1.60,0.80)",
                   -.65, -1.90, size=35)
        begin(7)
        play(7, .48, FadeIn(original.set_z_index(-1)),
             FadeIn(math("(1.60,0.80)", 5.32, 1.29, VALUE_GREEN)))
        play(7, .92, ReplacementTransform(eq1, eq2))
        self.wait_until(scene_duration)
