"""Top-two retrieval normalization and prefix-conditioned BART probabilities."""
import json
from pathlib import Path

from manim import (
    ArcBetweenPoints, Arrow, Circle, Create, DashedVMobject, Dot, DOWN,
    FadeIn, FadeOut, LEFT, Line, MathTex, Rectangle, ReplacementTransform,
    RIGHT, RoundedRectangle, SurroundingRectangle, Text, Transform,
    TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene02RetrievalWeights(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_retrieval_weights")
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
        self.add_section_header("EP 27", "RAG")
        self.add(make_paper_badge("Lewis et al., 2020  ·  示例").shift(LEFT*.20 + UP*.10))

        def math(s, color=INK, size=35):
            return MathTex(s, font_size=size, color=color)

        def label(s, color=MUTED, size=25):
            return Text(s, font=SANS_FONT, font_size=size, color=color)

        def card(content, width, color, x, y, height=.78):
            frame = RoundedRectangle(width=width, height=height, corner_radius=.08,
                                     color=color, stroke_width=1.6,
                                     fill_color=CARD_BG, fill_opacity=1)
            return VGroup(frame, content).move_to((x, y, 0))

        ys = (1.15, -.65)
        docs, scales, slots = VGroup(), VGroup(), VGroup()
        for i, y in enumerate(ys):
            marker = Circle(radius=.074, color=KEY_AMBER, stroke_width=2,
                            fill_opacity=1-i, fill_color=KEY_AMBER)
            identity = VGroup(marker, math(("z_A", "z_B")[i], KEY_AMBER)).arrange(RIGHT, buff=.15)
            docs.add(card(identity, 1.45, KEY_AMBER, -3.65, y))
            ticks = VGroup(Line(LEFT*.88, RIGHT*.88, color=MUTED),
                           *(Line(DOWN*.08, UP*.08, color=MUTED).set_x(k*.40)
                             for k in range(-2, 3)), Dot(RIGHT*(.56 if i == 0 else 0),
                                                         color=KEY_AMBER, radius=.085))
            scales.add(ticks.move_to((-.70, y, 0)))
            slots.add(Rectangle(width=3.4, height=.31, color=RULE_LINE, stroke_width=2,
                                fill_color=CARD_BG, fill_opacity=1).move_to((2.60, y, 0)))
        heading = math(r"s_z=\mathbf d_z^\top\mathbf q", size=33).move_to((-.70, 2.38, 0))
        self.add(docs, scales, heading)
        begin(0)
        scores = VGroup(*(card(math(s), 2.25, MUTED, -.70, y)
                          for s, y in zip((r"\ln(3/2)", "0"), ys)))
        play(0, .78, ReplacementTransform(scales, scores), FadeIn(slots))

        def bar(width, left, y, color):
            return Rectangle(width=width, height=.28, stroke_width=0, fill_color=color,
                             fill_opacity=.92).move_to((left+width/2, y, 0))

        begin(1)
        shades = (KEY_AMBER, "#D79C57")
        bars = VGroup(*(bar(w, .90, y, c) for w, y, c in zip((2.04, 1.36), ys, shades)))
        exps = VGroup(*(card(math(s, KEY_AMBER), 2.67, KEY_AMBER, -.70, y)
                        for s, y in zip((r"e^{\ln(3/2)}=1.50", r"e^0=1.00"), ys)))
        play(1, .80, ReplacementTransform(scores, exps), FadeIn(bars),
             Transform(heading, math(r"\exp(s_z)").move_to(heading)))

        begin(2)
        node = Circle(radius=.40, color=HEAD_PLUM, fill_opacity=1, fill_color=PAPER_BG)
        node.move_to((5.18, .25, 0))
        plus = math("+", HEAD_PLUM).move_to(node)
        wires = VGroup(*(Line(b.get_right(), node.get_left(), color=MUTED, stroke_width=1.6)
                         for b in bars))
        total = math("2.50", HEAD_PLUM, 28).move_to(node)
        play(2, .32, Create(wires), FadeIn(node), FadeIn(plus))
        play(2, .49, ReplacementTransform(plus, total))
        fractions = VGroup()
        for num, y in zip(("1.50", "1.00"), ys):
            fractions.add(VGroup(math(num, KEY_AMBER, 29), Line(LEFT*.46, RIGHT*.46, color=INK),
                                 math("2.50", HEAD_PLUM, 29)).arrange(DOWN, buff=.06).move_to((-.70, y, 0)))
        play(2, .93, *(ReplacementTransform(e, f[:2]) for e, f in zip(exps, fractions)),
             *(TransformFromCopy(total, f[2]) for f in fractions))

        begin(3)
        weights = VGroup(*(card(math(s, KEY_AMBER), 1.42, KEY_AMBER, -.70, y)
                           for s, y in zip(("0.60", "0.40"), ys)))
        combined = VGroup(bar(2.04, .90, .25, shades[0]), bar(1.36, 2.94, .25, shades[1]))
        softmax = math(r"\mathrm{softmax}", size=32).next_to(combined, UP, buff=.22)
        play(3, .83, ReplacementTransform(fractions, weights), ReplacementTransform(bars, combined),
             Transform(slots, VGroup(slots[0].copy().set_y(.25))), FadeIn(softmax),
             FadeOut(VGroup(node, wires, total)),
             Transform(heading, math(r"p_\eta(z\mid x)", KEY_AMBER).move_to(heading)))

        begin(4)
        query = card(math("x", QUERY_BLUE), .76, QUERY_BLUE, -5.70, .25)
        copies = VGroup(*(query.copy().next_to(doc, LEFT, buff=.09) for doc in docs))
        play(4, .31, FadeIn(query), weights.animate.set_x(4.85), heading.animate.set_x(4.85),
             FadeOut(VGroup(slots, combined, softmax)))
        play(4, .85, *(TransformFromCopy(query, q) for q in copies))

        begin(5)
        generators = VGroup(*(card(label("BART", INK), 1.62, INK, -.70, y) for y in ys))
        links = VGroup(*(Arrow(d.get_right(), g.get_left(), buff=.10, color=MUTED,
                               stroke_width=2, tip_length=.13) for d, g in zip(docs, generators)))
        enclosure = DashedVMobject(SurroundingRectangle(generators, buff=.20, color=MUTED,
                                                        stroke_width=1.6), num_dashes=55)
        theta = math(r"\theta", HEAD_PLUM).next_to(enclosure, UP, buff=.12)
        play(5, .53, Create(links), FadeIn(generators))
        play(5, .88, Create(enclosure), FadeIn(theta))

        begin(6)
        shared = math(r"\mathrm{BART}_{\theta}", size=31).move_to((-3.65, 2.36, 0))
        play(6, .18, FadeOut(links), FadeOut(enclosure), FadeOut(theta), FadeOut(query),
             ReplacementTransform(generators, shared), FadeOut(copies))

        def vocabulary(word, values):
            rows = VGroup()
            for v, y in zip(values, ys):
                target = VGroup(label(word, VALUE_GREEN), math(v, VALUE_GREEN, 32)).arrange(RIGHT, buff=.15)
                hit = card(target, 2.05, VALUE_GREEN, 2.28, y)
                rest = card(math(r"\cdots", MUTED), .68, RULE_LINE, 3.72, y)
                rows.add(VGroup(hit, rest))
            return rows

        starts = VGroup(*(card(math(r"\mathrm{BOS}", QUERY_BLUE, 25), 1.0, QUERY_BLUE, -5.14, y)
                          for y in ys))
        vocab = vocabulary("柯南", ("0.90", "0.30"))
        def column(x, word, values):
            return VGroup(label(word, INK).move_to((x, 2.38, 0)),
                          *(card(math(v, VALUE_GREEN), 1.48, VALUE_GREEN, x, y)
                            for v, y in zip(values, ys)))

        first = column(-.90, "柯南", ("0.90", "0.30"))
        play(6, .46, FadeIn(starts), FadeIn(vocab))
        marks = VGroup(*(SurroundingRectangle(row[0], color=ACCENT_RED, buff=.045, stroke_width=1.5)
                         for row in vocab))
        play(6, .58, Create(marks))
        play(6, .86, FadeIn(first[0]), *(TransformFromCopy(row[0], cell)
                                        for row, cell in zip(vocab, first[1:])))
        play(6, .98, FadeOut(marks), FadeOut(vocab))

        begin(7)
        prefixes = VGroup(*(card(label("柯南", QUERY_BLUE), 1.0, QUERY_BLUE, -5.14, y) for y in ys))
        play(7, .27, FadeOut(starts), *(TransformFromCopy(first[0], p) for p in prefixes))
        refreshed = vocabulary("道尔", ("0.20", "0.80"))
        second = column(1.35, "道尔", ("0.20", "0.80"))
        play(7, .48, FadeIn(refreshed))
        arc = ArcBetweenPoints(first[0].get_right()+RIGHT*.10, second[0].get_left()+LEFT*.10,
                               angle=-.50, color=QUERY_BLUE, stroke_width=1.6).add_tip(tip_length=.12)
        final_weights = weights.copy().set_x(-4.90)
        final_heading = heading.copy().set_x(-4.90)
        play(7, .76, FadeIn(second[0]), Create(arc), FadeOut(prefixes), FadeOut(weights), FadeOut(heading),
             *(ReplacementTransform(row[0], cell) for row, cell in zip(refreshed, second[1:])),
             *(FadeOut(row[1]) for row in refreshed))
        play(7, .98, FadeOut(shared), docs.animate.set_x(-3.25),
             FadeIn(final_weights), FadeIn(final_heading))
        self.wait_until(scene_duration)

