"""BERT MLM sampling, conditional corruption, and selected-position loss."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, Line, MathTex,
    Rectangle, ReplacementTransform, RIGHT, RoundedRectangle, Square,
    SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED, QUERY_BLUE, RULE_LINE,
    SANS_FONT, VALUE_GREEN,
)


def label(word, size=23, color=INK):
    return Text(word, font=SANS_FONT, font_size=size, color=color)


def card(word, color=MUTED, width=1.52):
    box = RoundedRectangle(width=width, height=.55, corner_radius=.09,
                           stroke_color=color, stroke_width=1.6,
                           fill_color=CARD_BG, fill_opacity=1)
    return VGroup(box, label(word, 24, color))


class Scene03MaskedTargets(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_masked_targets")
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

        self.add_section_header("EP 16 / MLM", "选中与遮住")
        badge = make_paper_badge("Devlin et al. · BERT · §3.1").shift(LEFT*.22 + UP*.14)
        example = label("示例", 20, MUTED).move_to((5.85, 2.65, 0))
        cells = VGroup(*(Square(side_length=.148, stroke_color=RULE_LINE, stroke_width=1,
                                fill_color=CARD_BG, fill_opacity=1) for _ in range(100)))
        cells.arrange_in_grid(rows=10, cols=10, buff=.019).move_to((-5.15, .4, 0))
        selected = VGroup(*(cells[k] for k in (2, 9, 15, 21, 28, 34, 40, 47, 55, 61, 68, 74, 82, 89, 96)))
        frac = MathTex(r"15/100", font_size=29, color=KEY_AMBER).next_to(cells, DOWN, buff=.14)
        row = VGroup(*(card(w, QUERY_BLUE if i == 2 else MUTED)
                       for i, w in enumerate(("他", "在", "银行", "存入", "现金"))))
        row.arrange(RIGHT, buff=.38).move_to((0, 1.86, 0))
        ordinary = VGroup(row[0], row[1], row[3], row[4])
        begin(0)
        play(0, .35, FadeIn(cells), FadeIn(ordinary), FadeIn(example), FadeIn(badge))
        play(0, .68, LaggedStart(*(c.animate.set_fill(KEY_AMBER, 1).set_stroke(KEY_AMBER)
                                   for c in selected), lag_ratio=.05), FadeIn(frac))
        play(0, .96, TransformFromCopy(selected[4], row[2]))

        target = card("银行", KEY_AMBER).move_to((0, 2.70, 0))
        tag = label("原词标签", 20, KEY_AMBER).next_to(target, LEFT, buff=.20)
        begin(1)
        play(1, .65, TransformFromCopy(row[2], target), FadeIn(tag))

        colors = (QUERY_BLUE, VALUE_GREEN, KEY_AMBER)
        bars = VGroup(*(Rectangle(width=w, height=.27, stroke_color=c, stroke_width=1,
                                   fill_color=c, fill_opacity=.24)
                        for w, c in zip((5.6, .7, .7), colors)))
        bars.arrange(RIGHT, buff=0).move_to((1.1, .66, 0))
        lead = Line(cells.get_right(), bars.get_left(), color=RULE_LINE, stroke_width=1.8)
        cond = label("已选位置", 20, KEY_AMBER).next_to(lead, UP, buff=.12)
        rates = VGroup(*(MathTex(rate, font_size=25, color=c).next_to(seg, UP, buff=.09)
                         for rate, c, seg in zip((r"80\%", r"10\%", r"10\%"), colors, bars)))
        cards = VGroup(*(card(w, c).move_to((x, -.76, 0)) for w, c, x in
                         zip(("[MASK]", "车站", "银行"), colors, (-1.25, 2.15, 5.1))))
        stems = VGroup(*(Line(seg.get_bottom(), box.get_top(), color=c, stroke_width=1.6)
                         for seg, box, c in zip(bars, cards, colors)))
        begin(2)
        play(2, .47, TransformFromCopy(selected, bars), Create(lead), FadeIn(cond), FadeIn(rates))
        play(2, .94, bars[0].animate.set_fill(opacity=.75), Create(stems[0]),
             TransformFromCopy(row[2], cards[0]))
        begin(3)
        play(3, .48, bars[1].animate.set_fill(opacity=.75), Create(stems[1]),
             TransformFromCopy(row[2], cards[1]))
        begin(4)
        play(4, .62, bars[2].animate.set_fill(opacity=.75), Create(stems[2]),
             TransformFromCopy(row[2], cards[2]))

        begin(5)
        play(5, .22, FadeOut(VGroup(lead, cond, rates, bars, stems)))
        # Each alternative lands at the same input slot beneath the saved label.
        for i, j in enumerate((1, 2, 0)):
            play(5, .39 + .17*i, Transform(row[2], cards[j].copy().move_to(row[2])),
                 cards[j].animate.set_opacity(.35))
        head = MathTex(r"h_3", r"\longrightarrow", r"\mathrm{softmax}_{V}",
                       font_size=34, color=INK).move_to((0, .49, 0))
        head[0].set_color(QUERY_BLUE)
        play(5, .97, FadeOut(cards), TransformFromCopy(row[2], head))
        begin(6)
        probs = VGroup(*(Rectangle(width=w, height=.39, stroke_width=0, fill_color=c,
                                    fill_opacity=.65) for w, c in ((3.6, KEY_AMBER), (2.4, RULE_LINE))))
        probs.arrange(RIGHT, buff=0).move_to((0, -.93, 0))
        names = VGroup(*(VGroup(label(word, 21), MathTex(p, font_size=27, color=INK))
                         .arrange(RIGHT, buff=.13).next_to(seg, UP, buff=.12)
                         for word, p, seg in zip(("银行", "其余"), ("0.60", "0.40"), probs)))
        frame = SurroundingRectangle(probs[0], color=KEY_AMBER, buff=.04, stroke_width=2)
        loss = MathTex(r"\ell_3=-\ln(0.60)\approx0.51", font_size=36,
                       color=KEY_AMBER).next_to(probs, DOWN, buff=.28)
        play(6, .54, TransformFromCopy(head, probs), FadeIn(names))
        play(6, .93, Create(frame), TransformFromCopy(probs[0], loss))

        begin(7)
        play(7, .21, FadeOut(VGroup(probs, frame, names, head)))
        ticks = VGroup(*(Line((0, 0, 0), (0, .20+.045*(i%4), 0), color=KEY_AMBER,
                              stroke_width=3) for i in range(15)))
        ticks.arrange(RIGHT, buff=.16, aligned_edge=DOWN).move_to((-2.4, -.74, 0))
        mean = MathTex(r"\mathcal L_{\rm MLM}=\frac{1}{|M|}\sum_{(b,i)\in M}\ell_{b,i}",
                       font_size=36, color=INK).move_to((0, -1.77, 0))
        edges = VGroup()
        for src in ordinary:
            side = 1 if src.get_x() > 0 else -1
            # Route each context edge below the cards, with its tip at position three.
            a = src.get_bottom()
            b = row[2].get_bottom() + RIGHT*side*(.48 if abs(src.get_x())<3 else .18)
            knee = (a[0], .92 if abs(src.get_x())<3 else .28, 0)
            edges.add(VGroup(Line(a, knee, color=MUTED, stroke_width=1.4),
                             Arrow(knee, b, buff=0, color=MUTED, stroke_width=1.4,
                                   tip_length=.10)))
        play(7, .58, LaggedStart(*(TransformFromCopy(c, tick) for c, tick in zip(selected, ticks)),
                                 lag_ratio=.04), Create(edges), FadeOut(loss))
        play(7, .94, ReplacementTransform(ticks, mean))
        self.wait_until(scene_duration)
