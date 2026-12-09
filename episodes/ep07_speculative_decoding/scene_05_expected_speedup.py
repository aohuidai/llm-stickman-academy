"""Tail probabilities, per-round costs and measured speculative decoding speed."""
import json
from pathlib import Path

from manim import (
    Brace, Create, DOWN, FadeIn, FadeOut, GrowFromEdge, LaggedStart, LEFT,
    Line, MathTex, Rectangle, ReplacementTransform, RIGHT, Text, TransformFromCopy,
    UP, VGroup,
)
from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene05ExpectedSpeedup(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_expected_speedup")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        def label(value, size=27, color=INK):
            return Text(value, font=SANS_FONT, font_size=size, color=color)

        def math(tex, size=38, color=INK):
            return MathTex(tex, font_size=size, color=color)

        def bar(width, height, color, x, y):
            return Rectangle(width=width, height=height, stroke_width=0,
                             fill_color=color, fill_opacity=.92).move_to((x, y, 0), aligned_edge=LEFT)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())

        self.add_section_header("EP 07", "期望加速")
        badge = make_paper_badge("Leviathan et al., 2023").shift(LEFT*.25 + UP*.10)
        prefix = VGroup(*(make_token_pill(word, accent=VALUE_GREEN, font_size=26)
                          for word in ("japan", "'", "s", "benchmark", "nikkei")))
        prefix.arrange(RIGHT, buff=.13).move_to((-5.95, 2.40, 0), aligned_edge=LEFT)
        example = label("示例", 23, KEY_AMBER).move_to((5.65, 2.4, 0))
        overlap = label("前缀重叠").move_to((-4.45, 1.42, 0))
        pieces = VGroup(*(bar(.60, .27, VALUE_GREEN, -5.7+i*.62, .70) for i in range(4)))
        begin(0)
        self.add(badge, prefix, example, overlap, pieces)
        rows = VGroup()
        for index, mass in enumerate((.80, .57, .88)):
            y = .70-index*.69
            fill = bar(3*mass, .27, VALUE_GREEN, -5.7, y)
            track = Rectangle(width=3, height=.27, color=RULE_LINE, stroke_width=1.6)
            track.move_to((-5.7, y, 0), aligned_edge=LEFT)
            rows.add(VGroup(track, fill))
        beta = math(r"\beta", color=VALUE_GREEN).next_to(rows[0], RIGHT, buff=.15)
        play(0, .19, ReplacementTransform(pieces, rows[0]), FadeIn(beta), FadeOut(example))
        brace = Brace(rows, RIGHT, color=MUTED, buff=.14)
        average = math(r"\alpha=\mathbb E[\beta]", 34, VALUE_GREEN).next_to(brace, RIGHT, buff=.16)
        play(0, .40, TransformFromCopy(rows[0], rows[1]), TransformFromCopy(rows[0], rows[2]),
             FadeOut(beta), Create(brace), FadeIn(average))

        axis_title = VGroup(label("逐步接受", 24), math(r"\beta_i\ \mathrm{i.i.d.}", 30),
                            label("尾概率", 24, VALUE_GREEN)).arrange(RIGHT, buff=.22).move_to((3.15, 1.45, 0))
        axis = Line((1.05, -1.36, 0), (1.05, 1.00, 0), color=MUTED, stroke_width=2)
        play(0, .56, FadeIn(axis_title), Create(axis))
        tails = VGroup()
        growth = []
        for i, (power, tex) in enumerate(((0, "1"), (1, r"\alpha"), (2, r"\alpha^2"),
                                          (None, r"\vdots"), (5, r"\alpha^\gamma"))):
            y = .81-i*.48
            if power is None:
                dots = math(tex, 25, MUTED).move_to((1.36, y, 0))
                tails.add(dots)
                growth.append(FadeIn(dots))
                continue
            rod = bar(3.9*.75**power, .23, VALUE_GREEN, 1.06, y)
            value = math(tex, 30).next_to(rod, RIGHT, buff=.18)
            tails.add(rod, value)
            growth.extend([GrowFromEdge(rod, LEFT), FadeIn(value)])
        play(0, 1, LaggedStart(*growth, lag_ratio=.20))

        begin(1)
        expected = math(r"\mathbb E[N]=\sum_{k=0}^{\gamma}\alpha^k", 35).set_y(-2.05)
        play(1, .24, ReplacementTransform(tails, expected), FadeOut(axis_title), FadeOut(axis))
        verification = VGroup(label("并行验证"), math(r"T_{\rm verify}=T_p", 32, QUERY_BLUE))
        verification.arrange(RIGHT, buff=.25).move_to((3.2, 1.43, 0))
        target = bar(2.45, .42, QUERY_BLUE, .70, .40)
        unit = math("1", 30, PAPER_BG).move_to(target)
        cost_axis = label("相对耗时", 21, MUTED).move_to((1.50, -.26, 0))
        play(1, .53, FadeIn(verification), GrowFromEdge(target, LEFT), FadeIn(unit), FadeIn(cost_axis))
        drafts = VGroup(*(bar(.50, .42, KEY_AMBER, 3.15+i*.50, .40)
                          .set_stroke(PAPER_BG, width=1.2) for i in range(5)))
        cost = math(r"\gamma\,c,\quad c=T_q/T_p", 30, KEY_AMBER).next_to(drafts, DOWN, buff=.29)
        play(1, .75, LaggedStart(*(GrowFromEdge(d, LEFT) for d in drafts), lag_ratio=.23), FadeIn(cost))
        speed = VGroup(label("长期加速", 25), math(r"S=\frac{\mathbb E[N]}{1+\gamma c}", 37))
        speed.arrange(RIGHT, buff=.36).move_to(expected)
        play(1, .95, ReplacementTransform(expected, speed))
        self.wait_until(beats[1]["end"])

        begin(2)
        lm = VGroup(label("Table 3", 24, MUTED), label("语言建模", 32),
                    math(r"t=1,\quad \alpha=.89", 35, VALUE_GREEN))
        lm.arrange(DOWN, buff=.23).move_to((-3.55, .12, 0))
        figure = VGroup(label("Figure 1", 24, MUTED), label("九轮", 32),
                        VGroup(math("38", 40), label("词元")).arrange(RIGHT, buff=.16))
        figure.arrange(DOWN, buff=.23).move_to((3.45, .12, 0))
        ticks = VGroup(*(Line(DOWN*.14, UP*.14, stroke_width=3, color=MUTED)
                         for _ in range(38))).arrange(RIGHT, buff=.245).set_y(2.45)
        play(2, .07, ReplacementTransform(prefix, ticks),
             ReplacementTransform(VGroup(overlap, rows, brace, average), lm),
             ReplacementTransform(VGroup(verification, target, unit, drafts, cost_axis, cost), figure),
             FadeOut(speed))
        # Figure 1 includes [START] in the sentence strip. Each colored span
        # below covers only the new tokens from one serial target call.
        spans = VGroup()
        offset = 1
        for length in (5, 5, 4, 3, 3, 9, 3, 1, 4):
            left, right = ticks[offset].get_x()-.08, ticks[offset+length-1].get_x()+.08
            spans.add(Line((left, 2.18, 0), (right, 2.18, 0), color=QUERY_BLUE, stroke_width=4))
            offset += length
        start = label("输入", 16, MUTED).next_to(ticks[0], UP, buff=.10)
        play(2, .19, FadeIn(start), LaggedStart(*(Create(s) for s in spans), lag_ratio=.1))
        translation = VGroup(label("Table 2", 24, MUTED), label("英德翻译", 32),
                             math(r"\gamma=7,\quad\alpha=.62", 32),
                             label("TPU-v4  /  batch 1", 21, MUTED))
        translation.arrange(DOWN, buff=.20).move_to(lm)
        heading = label("实测耗时").move_to((3.0, 1.45, 0))
        bars = VGroup()
        for name, ratio, tex, y, color in (("基线", 1, "1", .65, MUTED),
                                          ("投机", 1/2.6, "1/2.6", -.20, VALUE_GREEN)):
            rod = bar(3.80*ratio, .31, color, 1.61, y)
            bars.add(VGroup(label(name, 23).next_to(rod, LEFT, buff=.20), rod,
                            math(tex, 29).next_to(rod, RIGHT, buff=.14)))
        measured = VGroup(math(r"2.6\times", 47, VALUE_GREEN), label("加速", 25))
        measured.arrange(RIGHT, buff=.20).move_to((3.3, -1.0, 0))
        play(2, .31, FadeOut(VGroup(ticks, spans, start)), ReplacementTransform(lm, translation),
             ReplacementTransform(figure, heading), FadeIn(bars[0]))
        play(2, .49, TransformFromCopy(bars[0], bars[1]), FadeIn(measured))
        preserved = math(r"p_{\rm out}(x\mid h)=p(x\mid h)", 37, QUERY_BLUE).set_y(-1.94)
        play(2, .69, FadeIn(preserved))

        prompt = make_token_pill("同一提示", accent=INK, font_size=30).set_x(-3.75)
        answers = VGroup(*(make_token_pill(s, accent=c, font_size=28) for s, c in
                           (("回答甲", VALUE_GREEN), ("回答乙", MUTED))))
        answers.arrange(DOWN, buff=.54).set_x(.3)
        links = VGroup(*(Line(prompt.get_right()+RIGHT*.12, a.get_left()+LEFT*.12,
                              color=RULE_LINE, stroke_width=2.5) for a in answers))
        comparison = Brace(answers, RIGHT, color=HEAD_PLUM)
        preference = math(r"y_A\succ y_B", 37, HEAD_PLUM).next_to(comparison, RIGHT, buff=.26)
        next_ep = label("EP 08 · DPO", 31, HEAD_PLUM).set_y(-1.94)
        play(2, .83, ReplacementTransform(translation, prompt), FadeOut(VGroup(heading, bars, measured)),
             FadeIn(answers), Create(links), FadeOut(preserved))
        play(2, 1, Create(comparison), FadeIn(preference), FadeIn(next_ep))
        self.wait_until(scene_duration)
