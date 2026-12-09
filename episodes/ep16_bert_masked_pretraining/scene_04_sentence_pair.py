"""Sentence-pair sampling, input embeddings and the two pretraining losses."""
import json
from math import log
from pathlib import Path

from manim import (
    Create, DashedLine, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, Line, MathTex,
    Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle, Text,
    TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene04SentencePair(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_sentence_pair")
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
        self.add_section_header("EP 16 / FIG. 2", "句对的监督")
        self.add(make_paper_badge("Devlin et al., 2018 · Fig. 2").shift(LEFT*.2 + UP*.15))

        def label(word, color=INK, size=24):
            return Text(word, font=SANS_FONT, font_size=size, color=color)

        def box(w, h, color, opacity=.12):
            return Rectangle(width=w, height=h, stroke_color=color, stroke_width=1.4,
                             fill_color=color, fill_opacity=opacity)

        words = "[CLS] 他 在 [MASK] 存入 现金 [SEP] 他 随后 取走 回执 [SEP]".split()
        row = VGroup(*(make_token_pill(word, accent=KEY_AMBER if i == 3 else
                       QUERY_BLUE if i < 7 else VALUE_GREEN, font_size=26)
                       for i, word in enumerate(words)))
        row.arrange(RIGHT, buff=.10).scale_to_fit_width(11.95).set_y(.79)
        a, b = row[1:6], row[7:11]
        mother = a.copy().scale(1.34).set_x(0)
        b_frame = SurroundingRectangle(b, color=VALUE_GREEN, buff=.10, stroke_width=1.5)
        a_tag = label("句段 A", QUERY_BLUE).next_to(a, DOWN, buff=.20)
        b_tag = label("句段 B", VALUE_GREEN).next_to(b, DOWN, buff=.20)
        begin(0)
        self.add(mother)
        play(0, .52, ReplacementTransform(mother, a), FadeIn(a_tag))
        play(0, .91, FadeIn(row[6]), FadeIn(b_frame, shift=LEFT*.24), FadeIn(b_tag))

        def source(title, parts, x):
            cells = VGroup(*(VGroup(box(1.25, .52, color), label(name, color, 20))
                             for name, color in parts)).arrange(RIGHT, buff=.045)
            return VGroup(label(title, MUTED, 22), cells).arrange(RIGHT, buff=.23).move_to((x, 2.18, 0))

        doc = source("文档一", [("A", QUERY_BLUE), ("B", VALUE_GREEN)], -2.8)
        other = source("文档二", [("雨", HEAD_PLUM), ("停了", HEAD_PLUM)], 3.15)
        begin(1)
        play(1, .38, FadeIn(doc))
        play(1, .93, LaggedStart(*(TransformFromCopy(doc[1][1], card) for card in b), lag_ratio=.22))

        def branch(name, color, x):
            content = VGroup(label(name, color, 23), MathTex(r"50\%", color=color, font_size=31))
            return VGroup(box(3.2, .65, color), content.arrange(RIGHT, buff=.42)).move_to((x, -1.35, 0))

        yes, no = branch("IsNext", VALUE_GREEN, -2.1), branch("NotNext", HEAD_PLUM, 2.8)
        random_b = VGroup(*(make_token_pill(w, HEAD_PLUM) for w in ("雨", "停了")))
        random_b.arrange(RIGHT, buff=.12).move_to(b)
        link = DashedLine(b_tag.get_bottom()+DOWN*.08, no.get_top(), color=HEAD_PLUM)
        begin(2)
        play(2, .28, FadeIn(other), FadeIn(yes), FadeIn(no))
        play(2, .62, FadeOut(b), TransformFromCopy(other[1], random_b), Create(link))
        play(2, .95, FadeOut(link), ReplacementTransform(random_b, b), yes[0].animate.set_fill(opacity=.28))

        begin(3)
        play(3, .45, FadeOut(VGroup(doc, other, yes, no, b_frame, a_tag, b_tag)))
        play(3, .85, FadeIn(row[0], shift=RIGHT*.2), FadeIn(row[-1], shift=LEFT*.2))

        # At the mask, the wider token leaves space for the three component names.
        columns, sums = VGroup(), VGroup()
        colors = (KEY_AMBER, QUERY_BLUE, HEAD_PLUM)
        for i, token in enumerate(row):
            column = VGroup(*(box(.27, .25, color if j != 1 or i < 7 else VALUE_GREEN, .32)
                              for j, color in enumerate(colors))).arrange(DOWN, buff=.16)
            column.move_to((token.get_x() - (.30 if i == 3 else 0), -1.05, 0))
            columns.add(column)
            sums.add(box(.44, .30, INK, .24).move_to((token.get_x(), -.59, 0)))
        names = VGroup(*(label(name, color, 17).next_to(cell, RIGHT, buff=.08)
                         for name, color, cell in zip(("词元", "句段", "位置"), colors, columns[3])))
        begin(4)
        play(4, .43, LaggedStart(*(TransformFromCopy(t, c) for t, c in zip(row, columns)),
                                  lag_ratio=.045), FadeIn(names))
        play(4, .69, ReplacementTransform(columns[3], sums[3]), FadeOut(names))
        play(4, .94, *(ReplacementTransform(columns[i], sums[i]) for i in range(len(row)) if i != 3))

        encoder = VGroup(box(11.95, .46, MUTED), label("BERT 编码器", INK, 21)).set_y(-1.12)
        c = MathTex("C", color=QUERY_BLUE, font_size=36).move_to((row[0].get_x(), -1.78, 0))
        outputs = VGroup(make_token_pill("IsNext", VALUE_GREEN), make_token_pill("NotNext", MUTED))
        outputs.arrange(RIGHT, buff=.16).move_to((1.8, -1.78, 0))
        wire = Line(c.get_right()+RIGHT*.13, outputs.get_left()-RIGHT*.12, color=MUTED, stroke_width=2)
        begin(5)
        play(5, .32, FadeIn(encoder))
        play(5, .58, sums.animate.set_y(-1.78))
        play(5, .93, ReplacementTransform(sums[0], c), FadeOut(sums[1:]), Create(wire), FadeIn(outputs))

        probs = VGroup(*(VGroup(box(w, .60, color, .20),
                         VGroup(label(name, color, 21), MathTex(p, color=color, font_size=28))
                         .arrange(RIGHT, buff=.13))
                         for w, name, p, color in [(6.4, "IsNext", "0.80", VALUE_GREEN),
                                                   (1.6, "NotNext", "0.20", MUTED)]))
        probs[1][1].scale_to_fit_width(1.43)
        probs.arrange(RIGHT, buff=0).set_y(-.58)
        outline = SurroundingRectangle(probs[0], color=VALUE_GREEN, buff=.055, stroke_width=2.5)
        nsp = MathTex(r"-\ln(0.80)\approx %.2f" % -log(.8), color=VALUE_GREEN, font_size=38)
        nsp.next_to(probs[0], DOWN, buff=.38)
        stem = Line(outline.get_bottom(), nsp.get_top()+UP*.04, color=VALUE_GREEN, stroke_width=2)
        begin(6)
        play(6, .35, FadeOut(VGroup(c, encoder, wire)), ReplacementTransform(outputs, probs))
        play(6, .84, Create(outline), Create(stem), FadeIn(nsp))

        mlm = MathTex(r"-\ln(0.60)", color=KEY_AMBER, font_size=34)
        pair = MathTex(r"-\ln(0.80)", color=VALUE_GREEN, font_size=34)
        heads = [VGroup(label(name, color, 21), loss).arrange(RIGHT, buff=.18).move_to((x, -.43, 0))
                 for name, color, loss, x in [("地点头", KEY_AMBER, mlm, -2.7),
                                              ("句对头", VALUE_GREEN, pair, 2.7)]]
        plus = MathTex("+", color=INK, font_size=40).set_y(-1.18)
        lines = VGroup(*(Line(h.get_bottom()+DOWN*.06, plus.get_center()+side*.23,
                              color=color, stroke_width=2)
                         for h, side, color in zip(heads, (LEFT, RIGHT), (KEY_AMBER, VALUE_GREEN))))
        total = MathTex(r"-\ln(0.60\times0.80)\approx %.2f" % (-log(.6)-log(.8)),
                        color=INK, font_size=42).set_y(-1.97)
        begin(7)
        play(7, .38, FadeOut(VGroup(probs, stem, outline)), ReplacementTransform(nsp, heads[1]),
             TransformFromCopy(row[3], heads[0]))
        play(7, .64, Create(lines), FadeIn(plus))
        play(7, .90, TransformFromCopy(plus, total))
        self.wait_until(scene_duration)
