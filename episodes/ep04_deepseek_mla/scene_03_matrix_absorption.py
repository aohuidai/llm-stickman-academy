"""DeepSeek-V2: absorb the per-head content projections at inference."""
import json
from pathlib import Path

from manim import (
    Arrow, Brace, Create, DOWN, FadeIn, FadeOut, LEFT, Line, MathTex,
    Rectangle, ReplacementTransform, RIGHT, Text, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE, SANS_FONT,
    VALUE_GREEN,
)


class Scene03MatrixAbsorption(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_matrix_absorption")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        def math(tex, color=INK, size=42):
            return MathTex(tex, font_size=size, color=color)

        def formula(*terms):
            return VGroup(*terms).arrange(RIGHT, buff=.14).move_to((0, 1.85, 0))

        def cells(color, count, width, height):
            return VGroup(*(Rectangle(width=width, height=height, stroke_width=1.2,
                                      color=color, fill_color=color, fill_opacity=.14)
                            for _ in range(count))).arrange(RIGHT, buff=.035)

        def arrow(a, b, color):
            return Arrow(a, b, buff=.10, color=color, stroke_width=2.5, tip_length=.15)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 04", "矩阵吸收")
        badge = make_paper_badge("DeepSeek-V2 · §2.1.2 · App. C").shift(LEFT*.22 + UP*.08)

        positions = ("n", "n+1", "m")
        rows = VGroup()
        for pos, y in zip(positions, (-.33, -1.15, -1.97)):
            strip = cells(HEAD_PLUM, 6, .29, .31).move_to((-3.84, y, 0))
            label = math(rf"c_{{{pos}}}^{{KV}}", HEAD_PLUM, 29).next_to(strip, LEFT, buff=.22)
            rows.add(VGroup(label, strip))

        query = math(r"c_m^Q", QUERY_BLUE)
        prior = formula(math("h_m"), math(r"\to"), query, math(r"\to"),
                        math(r"q_{m,i}^C", QUERY_BLUE))
        dim = math("1536", MUTED, 25).next_to(query, DOWN, buff=.12)
        self.add(badge, rows[0], prior, dim)
        begin(0)
        dot = formula(math(r"(q_{m,i}^C)^T", QUERY_BLUE), math(r"k_{n,i}^C", KEY_AMBER))
        key = cells(KEY_AMBER, 8, .25, .30).rotate(1.57079632679).move_to((4.7, -.99, 0))
        key_label = math(r"k_{n,i}^C", KEY_AMBER, 32).next_to(key, RIGHT, buff=.18)
        play(0, .27, ReplacementTransform(prior, dot), FadeOut(dim), FadeIn(key), FadeIn(key_label))
        expanded = formula(math(r"(c_m^Q)^T", QUERY_BLUE), math(r"(W_i^{UQ})^T", QUERY_BLUE),
                           math(r"W_i^{UK}", KEY_AMBER), math(r"c_n^{KV}", HEAD_PLUM))
        play(0, .62, ReplacementTransform(dot[0], expanded[:2]),
             ReplacementTransform(dot[1], expanded[2:]))
        braces = VGroup(*(Brace(term, DOWN, color=term.get_color(), buff=.09)
                          for term in expanded[1:3]))
        play(0, .96, Create(braces))

        begin(1)
        combined = Brace(expanded[1:3], DOWN, color=INK, buff=.09)
        play(1, .20, ReplacementTransform(braces, combined))
        absorbed = formula(math(r"(c_m^Q)^T", QUERY_BLUE), math("A_i"), math(r"c_n^{KV}", HEAD_PLUM))
        shape_a = math(r"A_i\in\mathbb R^{1536\times512}", MUTED, 30).next_to(absorbed, DOWN, buff=.24)
        play(1, .45, FadeOut(combined), ReplacementTransform(expanded[1:3], absorbed[1]),
             ReplacementTransform(expanded[0], absorbed[0]), ReplacementTransform(expanded[3], absorbed[2]),
             FadeIn(shape_a))
        current = math(r"c_m^Q", QUERY_BLUE).move_to((4.3, -1.15, 0))
        transport = math(r"A_i^T", QUERY_BLUE).move_to((.55, -1.15, 0))
        entry = arrow(current.get_left(), transport.get_right(), QUERY_BLUE)
        links = VGroup(*(arrow(transport.get_left(), row.get_right(), QUERY_BLUE) for row in rows))
        play(1, .64, FadeOut(key), FadeOut(key_label), FadeIn(current), FadeIn(rows[1:]))
        play(1, .80, Create(entry), TransformFromCopy(absorbed[1], transport))
        play(1, .99, Create(links))

        begin(2)
        sigma = r"\sum_{n=1}^{m}"
        alpha = r"\alpha_{min}"
        inner = formula(math(r"o_{m,i}="), math(sigma), math(alpha, HEAD_PLUM),
                        math(r"W_i^{UV}", VALUE_GREEN), math(r"c_n^{KV}", HEAD_PLUM))
        play(2, .24, FadeOut(VGroup(absorbed, shape_a, current, transport, entry, links)), FadeIn(inner))
        weights = VGroup()
        for row, pos, width in zip(rows, positions, (4.4, 1.6, 2.8)):
            start = row.get_right()+RIGHT*.15
            segment = Line(start, start+RIGHT*2.4, color=HEAD_PLUM, stroke_width=width)
            weight = math(rf"\alpha_{{mi,{pos}}}", HEAD_PLUM, 29).next_to(segment, RIGHT, buff=.17)
            weights.add(VGroup(segment, weight))
        note = VGroup(Text("完整分数", font=SANS_FONT, color=MUTED, font_size=21),
                      math(r"\to\mathrm{softmax}\to\alpha_{min}", HEAD_PLUM, 30)).arrange(RIGHT, buff=.16)
        note.move_to((3.48, -1.15, 0))
        play(2, .60, Create(weights), FadeIn(note))
        outer = formula(*(inner[j].copy() for j in (0, 3, 1, 2, 4)))
        play(2, .97, *(ReplacementTransform(inner[j], term)
                       for j, term in zip((0, 3, 1, 2, 4), outer)))

        begin(3)
        z = math(r"z_{m,i}", HEAD_PLUM, 33)
        column = cells(HEAD_PLUM, 6, .18, .35).rotate(1.57079632679)
        summary = VGroup(column, z).arrange(RIGHT, buff=.16).move_to((2.7, -1.10, 0))
        definition = formula(math(r"z_{m,i}=", HEAD_PLUM), *[t.copy() for t in outer[2:]])
        play(3, .19, FadeOut(note), ReplacementTransform(outer, definition), FadeOut(weights),
             TransformFromCopy(rows[0][1], summary))
        product = formula(math(r"W_i^O"), math(r"W_i^{UV}", VALUE_GREEN), z.copy().scale(1.27))
        play(3, .37, ReplacementTransform(definition, product), FadeOut(rows[1:]))
        output = formula(math(r"u_m="), math(r"\cdots+"), math("B_i"), math(r"z_{m,i}", HEAD_PLUM),
                         math(r"+\cdots"), math(r"=\sum_i B_i z_{m,i}"))
        shape_b = math(r"B_i\in\mathbb R^{5120\times512}", MUTED, 30).next_to(output, DOWN, buff=.25)
        play(3, .54, ReplacementTransform(product[:2], output[2]), ReplacementTransform(product[2], output[3]),
             FadeIn(shape_b))
        play(3, .78, FadeIn(output[:2]), FadeIn(output[4:]), FadeOut(summary))
        play(3, .89, FadeOut(output), FadeOut(shape_b))
        factors = formula(math(r"(W_i^{UQ})^T", QUERY_BLUE), math(r"W_i^{UK}", KEY_AMBER))
        play(3, .99, FadeIn(factors), Create(Brace(factors, DOWN, buff=.10, color=INK)))
        self.wait_until(scene_duration)
