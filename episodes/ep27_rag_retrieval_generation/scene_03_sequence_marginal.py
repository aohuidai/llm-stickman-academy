"""Sequence marginalization for a fixed two-token prefix."""
import json
from pathlib import Path

from manim import (
    ArcBetweenPoints, Circle, Create, DOWN, FadeIn, FadeOut, GrowFromEdge,
    Indicate, LEFT, Line, MathTex, ShowPassingFlash, Rectangle, ReplacementTransform,
    RIGHT, SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, RULE_LINE, SERIF_FONT, VALUE_GREEN,
)


class Scene03SequenceMarginal(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_sequence_marginal")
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
        self.add_section_header("EP 27", "RAG-Sequence")
        self.add(Text("示例", font=SERIF_FONT, font_size=22, color=KEY_AMBER)
                 .move_to((6.4, 3.59, 0), aligned_edge=RIGHT))
        badge = make_paper_badge("Lewis et al., 2020 · §2.1").shift(LEFT*.2 + UP*.12)

        def math(tex, color=INK, size=33):
            return MathTex(tex, color=color, font_size=size)

        def node(tex, color, x, y):
            ring = Circle(radius=.245, color=color, stroke_width=2,
                          fill_color=PAPER_BG, fill_opacity=1)
            return VGroup(ring, math(tex, color)).move_to((x, y, 0))

        ys = (1.15, -.65)
        xs = (-.90, 1.35)
        weights = (.6, .4)
        probs = ((.9, .2), (.3, .8))
        heads = VGroup(math(r"p_\eta(z\mid x)", KEY_AMBER).move_to((-4.9, 2.5, 0)))
        for j, word in enumerate(("柯南", "道尔")):
            head = VGroup(math(f"y_{j+1}", MUTED, 27),
                          Text(word, font=SERIF_FONT, font_size=28, color=INK))
            heads.add(head.arrange(RIGHT, buff=.14).move_to((xs[j], 2.5, 0)))
        rows, docs, priors, ops = [], [], [], []
        for i, y in enumerate(ys):
            docs.append(math("AB"[i], KEY_AMBER).move_to((-5.96, y, 0)))
            priors.append(math(f"{weights[i]:.2f}", KEY_AMBER).move_to((-4.9, y, 0)))
            row = VGroup()
            for x, p in zip(xs, probs[i]):
                box = Rectangle(width=1.38, height=.72, color=VALUE_GREEN, stroke_width=1.6,
                                fill_color="#D8E8DE", fill_opacity=1)
                row.add(VGroup(box, math(f"{p:.2f}", VALUE_GREEN, 40)).move_to((x, y, 0)))
            rows.append(row)
            ops.append(node(r"\times", VALUE_GREEN, 2.75, y))

        def focus(obj):
            return SurroundingRectangle(obj, buff=.095, color=ACCENT_RED, stroke_width=2.3)

        begin(0)
        self.add(heads, badge)
        frame = focus(rows[0])
        play(0, .48, FadeIn(VGroup(*rows, *docs, *priors), shift=RIGHT*.48))
        play(0, .85, Create(frame))

        begin(1)
        prefix = ArcBetweenPoints(rows[0][1].get_top()+UP*.13, heads[1].get_bottom()+DOWN*.09,
                                  angle=-.30, color=MUTED, stroke_width=1.5)
        prefix.add_tip(tip_length=.12)
        play(1, .42, Indicate(rows[0][0][1], color=ACCENT_RED))
        play(1, .9, Create(prefix), Indicate(rows[0][1][1], color=ACCENT_RED))

        def bar(value, x, y, color=VALUE_GREEN):
            return Rectangle(width=4.0*value, height=.15, stroke_width=0,
                             fill_color=color, fill_opacity=1).move_to((x, y, 0), aligned_edge=LEFT)

        def percent(value, x, y, color=VALUE_GREEN):
            return math(rf"{100*value:.2f}\%", color, 31).move_to((x, y, 0))

        products = [a*b for a, b in probs]
        weighted = [p*w for p, w in zip(products, weights)]
        bars, readings = [], []
        for i, y in enumerate(ys):
            begin(2+i)
            if i:
                play(3, .27, Transform(frame, focus(rows[1])))
            play(2+i, .64, TransformFromCopy(rows[i], ops[i]))
            bars.append(bar(products[i], 3.57, y-.17))
            readings.append(percent(products[i], 4.10, y+.17))
            play(2+i, .93, GrowFromEdge(bars[i], LEFT), FadeIn(readings[i]))

        begin(4)
        rings = VGroup(*(Circle(radius=.30, color=KEY_AMBER, stroke_width=2,
                                fill_color=CARD_BG, fill_opacity=1-i).move_to(d).set_z_index(-1)
                         for i, d in enumerate(docs)))
        play(4, .30, FadeOut(frame), FadeOut(prefix), Create(rings))
        play(4, .92, *(ShowPassingFlash(Line((-5.96, y-.42, 0), (4.47, y-.42, 0),
                                         color=VALUE_GREEN, stroke_width=4), time_width=.17)
                      for y in ys))

        begin(5)
        factors = [math(rf"\times {w:.2f}", KEY_AMBER, 26)
                   .move_to((4.1, ys[i]+(.66 if i == 0 else -.66), 0))
                   for i, w in enumerate(weights)]
        play(5, .53, *(TransformFromCopy(priors[i], factors[i], path_arc=(-.40, .40)[i])
                       for i in range(2)))
        play(5, .94, *(Transform(bars[i], bar(p, 3.57, ys[i]-.17)) for i, p in enumerate(weighted)),
             *(Transform(readings[i], percent(p, 4.1, ys[i]+.17)) for i, p in enumerate(weighted)))

        begin(6)
        total = node(r"\sum", HEAD_PLUM, 5.65, .25)
        joined = VGroup(*(bar(p, 0, 0) for p in weighted)).arrange(RIGHT, buff=.015)
        joined.next_to(total, LEFT, buff=.10)
        formula = math(r"\sum_{z\in\{A,B\}}p_\eta(z\mid x)"
                       r"\left(\prod_{i=1}^{2}p_\theta(y_i\mid x,z,y_{<i})\right)", INK, 33)
        formula.move_to((-1.75, -2.03, 0))
        play(6, .55, FadeIn(total), FadeIn(formula),
             *(TransformFromCopy(bars[i], joined[i]) for i in range(2)))
        result = percent(sum(weighted), 5.65, .25, HEAD_PLUM)
        result = VGroup(SurroundingRectangle(result, color=HEAD_PLUM, buff=.10), result)
        play(6, .92, ReplacementTransform(total, result), FadeOut(joined, shift=RIGHT*.28))

        begin(7)
        frame = focus(rows[0][0])
        demo = bar(.90, -3.40, -1.93)
        label = percent(.90, 1.04, -1.93)
        play(7, .33, FadeOut(formula), Create(frame), GrowFromEdge(demo, LEFT), FadeIn(label))
        play(7, .72, Transform(frame, focus(rows[0][1])), Transform(demo, bar(.18, -3.40, -1.93)),
             Transform(label, percent(.18, -2.01, -1.93)))
        play(7, .96, ReplacementTransform(result, total), FadeOut(frame),
             FadeOut(VGroup(demo, label, *bars, *readings, *factors)))
        self.wait_until(scene_duration)
