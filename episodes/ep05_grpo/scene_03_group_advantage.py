"""Outcome supervision on four continuations of one prompt."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DOWN, Dot, FadeIn, FadeOut, GrowArrow, LaggedStart, LEFT,
    Line, MathTex, Polygon, RIGHT, RoundedRectangle, SurroundingRectangle,
    Text, Transform, TransformFromCopy, UP, VGroup, Write,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene03GroupAdvantage(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_group_advantage")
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
        self.add_section_header("EP 05 / 03", "四条回答共用一把数值尺")
        badge = make_paper_badge("DeepSeekMath · §4.1.2").shift(LEFT * .25 + UP * .12)

        def math(tex, size=32, color=INK):
            return MathTex(tex, font_size=size, color=color)

        def tag(words, color):
            return Text(words, font=SANS_FONT, font_size=21, color=color)

        title = VGroup(tag("示例", MUTED), math(r"q", color=QUERY_BLUE),
                       math(r"o_i\sim\pi_{\mathrm{old}}(\cdot\mid q)", color=QUERY_BLUE))
        title.arrange(RIGHT, buff=.32).move_to((-6.25, 2.67, 0), aligned_edge=LEFT)
        ys = (1.65, .70, -.25, -1.20)
        paths = [
            (("16", "-", "3", "-", "4", "=", "9"), ("9", r"\times", "2", "=", "18")),
            (("3", "+", "4", "=", "7"), ("(", "16", "-", "7", ")", r"\times", "2", "=", "18")),
            (("16", "-", "3", "=", "13"), ("13", r"\times", "2", "=", "26")),
            (("16", "-", "3", "-", "4", "=", "9"), ("9", "+", "2", "=", "11")),
        ]
        rows, scores, lanes = [], [], VGroup()
        reward_title = math(r"r_i", color=KEY_AMBER).move_to((3.48, 2.67, 0))
        for i, ((prefix, suffix), y) in enumerate(zip(paths, ys)):
            lanes.add(RoundedRectangle(width=12.5, height=.77, corner_radius=.08,
                      stroke_color=RULE_LINE, stroke_width=.8, fill_color=CARD_BG,
                      fill_opacity=.72).move_to((0, y, 0)))
            name = math(f"o_{i+1}", 26, QUERY_BLUE).move_to((-5.91, y, 0))
            first = MathTex(*prefix, font_size=32, color=INK).move_to((-5.43, y, 0), aligned_edge=LEFT)
            link = math(r"\to", 27, MUTED).move_to((-3.19, y, 0))
            last = MathTex(*suffix, font_size=32, color=INK).move_to((-2.82, y, 0), aligned_edge=LEFT)
            rows.append(VGroup(name, first, link, last))
            scores.append(math(str(int(i < 2)), 33, KEY_AMBER).move_to((3.48, y, 0)))

        begin(0)
        self.add(lanes, title, reward_title, badge)
        for i, row in enumerate(rows):
            play(0, (.39, .57, .77, 1)[i], LaggedStart(
                FadeIn(row[0]), Write(row[1]), Write(row[2]), Write(row[3]),
                FadeIn(scores[i]), lag_ratio=.42))

        center, half = 3.48, 1.65
        axis_y = 2.16
        xs = (center-half, center, center+half)
        ruler = VGroup(Line((xs[0], axis_y, 0), (xs[-1], axis_y, 0), color=MUTED),
                       *(Line((x, axis_y-.05, 0), (x, axis_y+.05, 0), color=MUTED) for x in xs))

        def ticks(values):
            return VGroup(*(math(value, 24, MUTED).move_to((x, 2.44, 0))
                            for value, x in zip(values, xs)))

        labels = ticks(("0", "0.50", "1"))
        baseline = Line((center, axis_y, 0), (center, -1.58, 0), color=HEAD_PLUM, stroke_width=2)
        mean = math(r"\mu=\frac{1+1+0+0}{4}=0.50", 30, HEAD_PLUM).move_to((-3.6, -2.24, 0))
        points, bars, differences, advantages = [], [], [], []
        for i, y in enumerate(ys):
            positive = i < 2
            sign = 1 if positive else -1
            color = VALUE_GREEN if positive else ACCENT_RED
            end = (center + sign*half, y, 0)
            points.append(Dot(end, radius=.07, color=KEY_AMBER))
            bars.append(Arrow((center, y, 0), end, buff=0, color=color, stroke_width=4,
                              max_tip_length_to_length_ratio=.12))
            for group, value in ((differences, "0.50"), (advantages, "1")):
                label = math(("+" if positive else "-") + value, 29, color)
                group.append(label.next_to(points[-1], sign*RIGHT, buff=.09))

        begin(1)
        play(1, .25, FadeOut(reward_title), Create(ruler), FadeIn(labels),
             *(Transform(score, point) for score, point in zip(scores, points)))
        play(1, .55, Write(mean), Create(baseline))
        play(1, 1, Transform(labels, ticks(("-0.50", "0", "+0.50"))),
             *(GrowArrow(bar) for bar in bars), *(FadeIn(d) for d in differences))

        begin(2)
        sigma = math(r"\sigma=\sqrt{\frac{4\times0.50^2}{4}}=0.50", 30, HEAD_PLUM)
        sigma.scale_to_fit_height(.57).move_to(mean)
        formula = math(r"\hat A_i=\frac{r_i-\mu}{\sigma}", 31).move_to((.50, -2.24, 0))
        play(2, .50, Transform(mean, sigma), Write(formula))
        play(2, .94, Transform(labels, ticks(("-1", "0", "+1"))),
             *(Transform(d, a) for d, a in zip(differences, advantages)))

        begin(3)
        for positive, indices, fraction in ((True, (0, 1), .54), (False, (2, 3), .83)):
            color = VALUE_GREEN if positive else ACCENT_RED
            stamps = []
            for i in indices:
                tokens = [*rows[i][1], *rows[i][3]]
                for token in reversed(tokens):
                    arrow = Polygon(*[(x, y, 0) for x, y in
                                    ((-.022,-.075), (.022,-.075), (.022,.005), (.059,.005),
                                     (0,.08), (-.059,.005), (-.022,.005))],
                                    color=color, stroke_width=1,
                                    fill_color=color if positive else PAPER_BG, fill_opacity=1)
                    if not positive:
                        arrow.flip(axis=RIGHT)
                    arrow.move_to((token.get_x(), ys[i]-.26, 0))
                    stamps.append(TransformFromCopy(differences[i], arrow))
            play(3, fraction, LaggedStart(*stamps, lag_ratio=.055))
        play(3, 1, *(Create(SurroundingRectangle(rows[i][3][1], buff=.045,
                     color=VALUE_GREEN if i == 0 else ACCENT_RED, stroke_width=2))
                     for i in (0, 3)))
        self.wait_until(scene_duration)
