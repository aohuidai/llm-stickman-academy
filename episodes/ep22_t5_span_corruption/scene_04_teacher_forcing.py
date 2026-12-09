"""Teacher forcing, causal visibility and the sentence negative log-likelihood."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Axes, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, LaggedStart, LEFT,
    Line, MathTex, Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle,
    Text, Transform, TransformFromCopy, UP, VGroup, linear,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)
from episodes.ep22_t5_span_corruption.scene_03_sentinel_target import card, strip


def label(text, x, y, size=21):
    return Text(text, font=SANS_FONT, font_size=size, color=INK).move_to((x, y, 0))


def rect(width, height, color, opacity=0, stroke=1):
    return Rectangle(width=width, height=height, stroke_color=color, stroke_width=stroke,
                     fill_color=color, fill_opacity=opacity)


def lattice(rows, cols, cell, x):
    w, h = cols * cell, rows * cell
    left, top = x - w / 2, 1.15 + h / 2
    lines = VGroup()
    for j in range(cols + 1):
        a = (left + j * cell, top, 0)
        lines.add(Line(a, np.array(a) + DOWN*h))
    for i in range(rows + 1):
        a = (left, top - i * cell, 0)
        lines.add(Line(a, np.array(a) + RIGHT*w))
    return lines.set_stroke(MUTED, .85)


class Scene04TeacherForcing(AcademicScene):
    def construct(self):
        episode = Path(__file__).parent
        audio_dir = episode / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_teacher_forcing")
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
        self.add_section_header("EP 22 / FIG. 3", "在正确前缀下读取概率")
        badge = make_paper_badge("Raffel et al., 2020 · Fig. 3").shift(LEFT*.25 + UP*.10)
        brief = json.loads((episode / "paper_brief.json").read_text("utf-8-sig"))
        example = brief["running_example"]
        words = example["target"]
        probs = brief["teaching_values"]["target_probabilities"]
        colors = dict(zip(words, [QUERY_BLUE]*3 + [KEY_AMBER]*3 + [HEAD_PLUM, MUTED]))
        xs = [-5.60 + 1.60*j for j in range(8)]

        def tokens(seq, y):
            return VGroup(*(card(w, colors.get(w, MUTED), 1.46, .50, 25).move_to((x, y, 0))
                            for x, w in zip(xs, seq)))

        begin(0)
        source = strip(example["encoder"], colors, 1.90)
        target = tokens(words, -.85)
        self.add(badge, source, target)
        encoder = lattice(20, 20, .13, -4.35)
        edge = VGroup(*(rect(.13, .075, QUERY_BLUE, .35).move_to(
            (-5.65 + (i+.5)*.13, 2.50, 0)) for i in range(20)))
        enc_title = label("编码自注意力", -4.35, 2.83)
        rows = VGroup(*(rect(2.60, .13, QUERY_BLUE, .19, 0).move_to(
            (-4.35, 2.45-(i+.5)*.13, 0)) for i in range(20)))
        play(0, .42, ReplacementTransform(source, edge), FadeIn(enc_title))
        play(0, 1, Create(encoder), LaggedStart(*(FadeIn(r) for r in rows), lag_ratio=.15))
        enc = VGroup(edge, enc_title, encoder, rows)

        begin(1)
        cross = lattice(8, 20, .15, 0)
        tint = rect(3, 1.2, VALUE_GREEN, .13, 0).move_to(cross)
        cross_title = label("交叉注意力", 0, 2.83)
        scan = VGroup(*(rect(.15, .15, VALUE_GREEN, .6, 0).move_to(
            (-1.5+(j+.5)*.15, 1.75-3.5*.15, 0)) for j in range(20)))
        indices = VGroup(*(label(str(i+1), 0, 0, 17) for i in range(8))).arrange(RIGHT, buff=.20).set_y(-.85)
        play(1, .50, FadeIn(cross_title), Create(cross), FadeIn(tint),
             ReplacementTransform(target, indices))
        play(1, 1, LaggedStart(*(FadeIn(c) for c in scan), lag_ratio=.20))
        middle = VGroup(cross, tint, scan, cross_title)

        begin(2)
        target = tokens(words, 1.30)
        shifted = tokens(example["decoder_input"], -.85)
        captions = VGroup(label("监督目标", -5.70, 1.97), label("右移输入", -5.70, -.18))
        play(2, .42, FadeOut(enc), FadeOut(middle), ReplacementTransform(indices, target), FadeIn(captions))
        play(2, .81, *(TransformFromCopy(target[i], shifted[i+1]) for i in range(7)))
        play(2, 1, FadeIn(shifted[0]))

        begin(3)
        causal = lattice(8, 8, .30, 4.35)
        col = VGroup(*(label(str(j+1), 3.30+.30*j, 2.49, 15) for j in range(8)))
        row = VGroup(*(label(str(i+1), 2.96, 2.20-.30*i, 15) for i in range(8)))
        names = VGroup(label("解码自注意力", 4.35, 2.83), label("预测步", 2.57, 2.54, 16),
                       label("右移输入", 4.35, -.29, 16))
        mask = VGroup()
        hatch = VGroup()
        for i in range(8):
            mask.add(rect(.30*(i+1), .30, KEY_AMBER, .36, 0).move_to(
                (3.15+.15*(i+1), 2.20-.30*i, 0)))
            for j in range(i+1, 8):
                center = np.array([3.30+.30*j, 2.20-.30*i, 0])
                hatch.add(Line(center-.11*(UP+RIGHT), center+.11*(UP+RIGHT), color=RULE_LINE, stroke_width=1.4))
        play(3, .50, FadeOut(target), FadeOut(captions), ReplacementTransform(shifted, col),
             FadeIn(enc), FadeIn(middle), FadeIn(names), FadeIn(row), Create(causal), FadeIn(hatch))
        play(3, 1, LaggedStart(*(FadeIn(r) for r in mask), lag_ratio=.25))
        matrices = VGroup(enc, middle, col, row, causal, names, hatch, mask)

        begin(4)
        target = tokens(words, -.85)
        slots, fills, values = VGroup(), VGroup(), VGroup()
        for x, w, p in zip(xs, words, probs):
            slot = rect(1.44, .21, MUTED).move_to((x, -1.46, 0))
            fill = rect(1.44*p, .21, colors[w], .74, 0).move_to(slot.get_left(), aligned_edge=LEFT)
            slots.add(slot)
            fills.add(fill)
            values.add(MathTex(f"{p:.2f}", font_size=29, color=INK).move_to((x, -1.95, 0)))
        tag = label("示例", -5.98, -.40, 17)
        frame = rect(2.45, .30, QUERY_BLUE, stroke=2.4).move_to((4.35, 2.20, 0))
        play(4, .50, FadeIn(target), FadeIn(tag), FadeIn(slots), Create(frame))
        play(4, 1, TransformFromCopy(target[0], fills[0]), FadeIn(values[0]))
        begin(5)
        given = SurroundingRectangle(col[1], buff=.04, color=QUERY_BLUE, stroke_width=2)
        play(5, .36, frame.animate.shift(DOWN*.30), Create(given),
             TransformFromCopy(target[1], fills[1]), FadeIn(values[1]))
        play(5, 1, LaggedStart(*(FadeIn(VGroup(fills[j], values[j])) for j in range(2, 8)), lag_ratio=.25))

        begin(6)
        bars = VGroup(slots, fills)
        play(6, .24, FadeOut(matrices), FadeOut(frame), FadeOut(given), FadeOut(tag),
             FadeOut(target), FadeOut(values), bars.animate.scale(.73).set_y(-1.80))
        axes = Axes(x_range=[0, 1.02, .2], y_range=[0, 2.4, .5], x_length=6.0, y_length=3.1,
                    tips=False, axis_config={"include_ticks": False, "color": MUTED, "stroke_width": 2})
        axes.move_to((0, .70, 0))
        curve = axes.plot(lambda p: -np.log(p), x_range=[.1, 1, .01], color=QUERY_BLUE)
        chart = VGroup(axes, curve, MathTex("p", color=INK, font_size=32).next_to(axes.x_axis, RIGHT),
                       MathTex(r"-\ln p", color=INK, font_size=32).next_to(axes.y_axis, UP, buff=.10))
        play(6, .54, Create(axes), Create(curve), FadeIn(chart[2:]))
        guides = VGroup()
        for p, color in [(.8, QUERY_BLUE), (.4, KEY_AMBER)]:
            loss = -np.log(p)
            point = axes.c2p(p, loss)
            guides.add(VGroup(Dot(point, radius=.065, color=color),
                DashedLine(axes.c2p(p, 0), point, color=color, stroke_width=2),
                DashedLine(point, axes.c2p(0, loss), color=color, stroke_width=2),
                MathTex(f"{p:.2f}", color=color, font_size=27).next_to(axes.c2p(p, 0), DOWN, buff=.10),
                MathTex(f"{loss:.2f}", color=color, font_size=27).next_to(axes.c2p(0, loss), LEFT, buff=.12)))
        play(6, 1, LaggedStart(*(Create(g) for g in guides), lag_ratio=.45))

        begin(7)
        losses = -np.log(probs)
        pieces, numbers = VGroup(), VGroup()
        left = -5.25
        for j, (w, loss) in enumerate(zip(words, losses)):
            width = 10.5 * loss / losses.sum()
            pieces.add(rect(width-.018, .29, colors[w], .85, 0).move_to((left+width/2, .55, 0)))
            numbers.add(MathTex(f"{loss:.2f}", color=INK, font_size=23).move_to(
                (left+width/2, 1.13 if j%2==0 else .04, 0)))
            left += width
        total = MathTex(f"{losses.sum():.2f}", color=INK, font_size=39).next_to(pieces, RIGHT, buff=.12)
        formula = MathTex(r"L=-\sum_{t=1}^{8}\ln p_t", color=INK).scale_to_fit_height(.63).set_y(-1.95)
        condition = MathTex(r"p_t=P(y_t\mid x,y_{<t})", color=MUTED, font_size=33).set_y(-.92)
        play(7, .27, FadeOut(chart), FadeOut(guides), FadeOut(slots))
        play(7, .75, LaggedStart(*(ReplacementTransform(fills[j], pieces[j]) for j in range(8)), lag_ratio=.22),
             FadeIn(numbers))
        play(7, 1, FadeIn(total), FadeIn(condition), FadeIn(formula))
        self.wait_until(scene_duration)
