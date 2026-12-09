"""Joint encoding, two boundary readouts, and constrained span decoding."""
import json
from pathlib import Path

from manim import (
    Arrow, Brace, Circle, Create, DashedLine, DOWN, FadeIn, FadeOut, GrowFromEdge,
    LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT,
    Square, SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def label(word, color=INK, size=23):
    return Text(word, font=SANS_FONT, font_size=size, color=color)


def formula(tex, color=INK, size=31):
    return MathTex(tex, color=color, font_size=size)


def panel(word, width, color=INK):
    box = Rectangle(width=width, height=.65, color=color, stroke_width=1.7,
                    fill_color=CARD_BG, fill_opacity=1)
    return VGroup(box, label(word, color))


class Scene05SpanReadout(AcademicScene):
    def construct(self):
        episode = Path(__file__).parent
        audio_dir = episode / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_span_readout")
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
        self.add_section_header("EP 16 / BERT", "原文的两个边界")
        badge = make_paper_badge("Devlin et al., 2018").shift(LEFT*.25 + UP*.18)
        example = label("示例", MUTED, 19).move_to((5.9, 2.7, 0))
        sample = json.loads((episode / "paper_brief.json").read_text("utf-8"))["running_example"]
        starts, ends = sample["qa_start_logits"], sample["qa_end_logits"]
        xs = [-2.5 + i*1.92 for i in range(5)]

        def token_row(words, color, y):
            return VGroup(*(panel(w, 1.42, color).move_to((x, y, 0))
                            for w, x in zip(words, xs)))

        source = token_row(sample["tokens"], INK, 1.60)
        question = token_row(["他", "在", "银行", "做了", "什么"], QUERY_BLUE, .45)
        tags = VGroup(label("问题", QUERY_BLUE).next_to(question, LEFT, buff=.42),
                      label("原文").next_to(source, LEFT, buff=.42))
        encoder = panel("共享编码器", 4.3, VALUE_GREEN).set_y(-1.05)
        old = VGroup(*(make_token_pill(w, MUTED, font_size=18) for w in ("MLM", "NSP")))
        old.arrange(RIGHT, buff=.24).next_to(encoder, DOWN, buff=.15)
        begin(0)
        play(0, .9, FadeIn(tags), FadeIn(example), FadeIn(badge),
             LaggedStart(*(FadeIn(w) for w in question), lag_ratio=.2),
             LaggedStart(*(FadeIn(w) for w in source), lag_ratio=.2))

        vectors = VGroup(*(formula(f"T_{i+1}", VALUE_GREEN).move_to((x, 2.30, 0))
                           for i, x in enumerate(xs)))
        ids = VGroup(*(formula(str(i+1), MUTED, 21).move_to((x, 1.08, 0))
                       for i, x in enumerate(xs)))
        begin(1)
        play(1, .33, FadeIn(encoder), FadeIn(old), FadeOut(tags),
             TransformFromCopy(VGroup(question, source), encoder[0].copy().set_opacity(0)))
        play(1, .95, FadeOut(question, scale=.72), TransformFromCopy(source, vectors),
             FadeIn(ids))

        head_names = VGroup(label("起点", QUERY_BLUE), label("终点", HEAD_PLUM))
        equations = VGroup(formula(r"s_i=S^\top T_i", QUERY_BLUE),
                           formula(r"e_i=E^\top T_i", HEAD_PLUM))
        for name, eq, y in zip(head_names, equations, (.59, -1.10)):
            eq.move_to((-4.94, y, 0))
            name.next_to(eq, UP, buff=.15)
        begin(2)
        play(2, .36, FadeOut(old), FadeOut(encoder), FadeIn(head_names))
        for k, (letter, color, y) in enumerate((("S", QUERY_BLUE, .55), ("E", HEAD_PLUM, -1.15))):
            dots = VGroup(*(formula(rf"{letter}^\top T_{i+1}", color, 27).move_to((x, y, 0))
                            for i, x in enumerate(xs)))
            play(2, .66 + k*.34, FadeIn(equations[k]), TransformFromCopy(vectors, dots))
            if k == 0:
                start_dots = dots
            else:
                end_dots = dots

        def chart(values, y, color, maximum):
            axis = Line((xs[0]-.65, y, 0), (xs[-1]+.65, y, 0), color=MUTED, stroke_width=1.5)
            bars, scores = VGroup(), VGroup()
            for x, value in zip(xs, values):
                height = max(.025, .36*value)
                bars.add(Rectangle(width=.56, height=height, color=color, stroke_width=1,
                                   fill_color=color, fill_opacity=.78 if value==3 else .32)
                         .move_to((x, y+height/2, 0)))
                scores.add(formula(str(value), color, 24).move_to((x, y-.20, 0)))
            ring = SurroundingRectangle(bars[maximum], buff=.055, color=color, stroke_width=2.4)
            return axis, bars, scores, ring

        charts = VGroup()
        for i, (values, y, color, maximum, dots) in enumerate((
                (starts, .05, QUERY_BLUE, 3, start_dots),
                (ends, -1.65, HEAD_PLUM, 4, end_dots)), start=3):
            axis, bars, scores, ring = chart(values, y, color, maximum)
            begin(i)
            play(i, .67, ReplacementTransform(dots, scores), Create(axis),
                 LaggedStart(*(GrowFromEdge(bar, DOWN) for bar in bars), lag_ratio=.13),
                 *([FadeOut(ids)] if i==3 else []))
            play(i, .92, Create(ring))
            charts.add(VGroup(axis, bars, scores, ring))

        def pos(r, c):
            return RIGHT*(-4.32 + .67*c) + UP*(1.24 - .67*r)

        cells, numbers, axes = VGroup(), VGroup(), VGroup()
        for r in range(5):
            axes.add(formula(str(r+1), QUERY_BLUE, 24).move_to(pos(r, 0)+LEFT*.57),
                     formula(str(r+1), HEAD_PLUM, 24).move_to(pos(0, r)+UP*.57))
            for c in range(5):
                sq = Square(.67, color=RULE_LINE, stroke_width=1.5, fill_opacity=1,
                            fill_color=CARD_BG if c>=r else "#D7D4CE").move_to(pos(r, c))
                cells.add(sq)
                if c >= r:
                    numbers.add(formula(f"{starts[r]+ends[c]:.2f}", INK, 23).move_to(sq))
                else:
                    cells.add(Line(sq.get_corner(DOWN+LEFT), sq.get_corner(UP+RIGHT),
                                   color=RULE_LINE, stroke_width=1.3))
        axes.add(label("起点", QUERY_BLUE, 20).move_to((-5.67, -.1, 0)),
                 label("终点", HEAD_PLUM, 20).move_to((-2.98, 2.30, 0)))
        readout = formula(r"\max_{1\le i\le j\le 5}\;(s_i+e_j)", size=36).move_to((2.65, -.3, 0))
        compact = source.copy().scale(.61).arrange(RIGHT, buff=.13).move_to((2.65, 1.60, 0))
        begin(5)
        play(5, .53, FadeOut(vectors), FadeOut(head_names), FadeOut(equations),
             Transform(source, compact), ReplacementTransform(charts, cells), FadeIn(axes))
        play(5, 1, FadeIn(numbers), FadeIn(readout))

        winner = SurroundingRectangle(numbers[-2], color=KEY_AMBER, buff=.095)
        bracket = Brace(source[3:5], DOWN, color=KEY_AMBER, buff=.09)
        answer = label("存入现金", KEY_AMBER, 27).next_to(bracket, DOWN, buff=.14)
        gold = VGroup(*(SurroundingRectangle(source[i], color=KEY_AMBER, buff=.035)
                        for i in (3, 4)))
        losses = VGroup(formula(r"-\log [\mathrm{softmax}(s)]_4", QUERY_BLUE, 29),
                        formula(r"-\log [\mathrm{softmax}(e)]_5", HEAD_PLUM, 29))
        losses.arrange(RIGHT, buff=.78).set_y(-.3)
        encoder.move_to((0, -1.82, 0))
        arrows = VGroup(*(Arrow(loss.get_bottom(), encoder.get_top()+RIGHT*dx, buff=.10,
                                color=loss.get_color(), stroke_width=2.3)
                          for loss, dx in zip(losses, (-.57, .57))))
        begin(6)
        play(6, .38, Create(winner), FadeOut(readout), Create(bracket),
             TransformFromCopy(source[3:5], answer))
        play(6, .68, FadeOut(VGroup(cells, axes, numbers, winner)), Create(gold), FadeIn(losses))
        play(6, .96, FadeIn(encoder), Create(arrows))

        pre = panel("预训练", 3.1).move_to((-3.6, .37, 0))
        fine = panel("微调", 3.1).move_to((2.65, .0, 0))
        fine_enc = panel("编码器", 2.60, VALUE_GREEN).next_to(fine, DOWN, buff=.22)
        pre_enc = fine_enc.copy().next_to(pre, DOWN, buff=.22)
        outlines = VGroup(*(SurroundingRectangle(VGroup(*pair), color=MUTED, buff=.16,
                                                       stroke_width=1.5)
                            for pair in ((pre, pre_enc), (fine, fine_enc))))
        transfer = Arrow(outlines[0].get_right(), outlines[1].get_left(), color=MUTED)
        begin(7)
        play(7, .31, FadeOut(losses), FadeOut(arrows), FadeOut(example), FadeOut(gold),
             ReplacementTransform(encoder, fine_enc), FadeIn(pre), FadeIn(fine), FadeIn(pre_enc),
             Create(outlines), Create(transfer))

        dense, extra = VGroup(), VGroup()
        for r in range(8):
            for c in range(8):
                p = RIGHT*(-3.92+.49*c)+UP*(2.05-.49*r)
                tile = Square(.49, color=RULE_LINE, stroke_width=1.5,
                              fill_color=CARD_BG, fill_opacity=1).move_to(p)
                marker = Circle(.065, color=MUTED, stroke_width=1.6).move_to(p)
                (dense if max(r,c)<5 else extra).add(VGroup(tile, marker))
        axis_tags = VGroup(label("读取", QUERY_BLUE, 21).move_to((-4.85, .36, 0)),
                           label("来源", KEY_AMBER, 21).move_to((-2.2, 2.62, 0)))
        teaser = make_token_pill("下集 Longformer", HEAD_PLUM).move_to((2.80, .42, 0))
        band = VGroup(*(DashedLine((-4.15+dx, 2.29-dy, 0), (-.23-dy, -1.63+dx, 0),
                                   dash_length=.10, color=HEAD_PLUM, stroke_width=2.4)
                        for dx, dy in ((.74, 0), (0, .74))))
        play(7, .58, FadeOut(VGroup(source, bracket, answer, pre, fine, pre_enc, fine_enc,
                                    transfer, outlines)), FadeIn(dense), FadeIn(axis_tags))
        play(7, .79, FadeIn(extra), FadeIn(teaser))
        play(7, 1, Create(band))
        self.wait_until(scene_duration)
