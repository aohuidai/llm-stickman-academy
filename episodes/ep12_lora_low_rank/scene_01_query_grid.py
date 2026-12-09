"""查询落点：同一冻结投影与三个教学目标。"""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Create, DashedLine, DOWN, FadeIn, FadeOut, GrowArrow, LaggedStart,
    LEFT, Line, MathTex, Polygon, Rectangle, RIGHT, Text, Transform,
    TransformFromCopy, UP, VGroup, there_and_back,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, MUTED, QUERY_BLUE,
    RULE_LINE, SANS_FONT,
)
from episodes.ep12_lora_low_rank.lora_stage import (
    BASE, EXAMPLE, SAMPLES, TARGET, ZERO, formula, marker, matrix,
)


class Scene01QueryGrid(AcademicScene):
    scene_id = "scene_01_query_grid"

    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        record = next(s for s in timings["scenes"] if s["scene_id"] == self.scene_id)
        beats, scene_duration = record["beats"], record["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        paper = self.add_paper_backdrop(show_grid=True)
        for line in paper:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 12", "查询落点")
        badge = make_paper_badge("Hu et al., 2021 · LoRA").shift(.23 * LEFT + .10 * UP)

        def label(value, size=23, color=MUTED):
            return Text(value, font=SANS_FONT, font_size=size, color=color)

        def source(x, y):
            return np.array([-4.48 + 1.12*x, -.20 + 1.12*y, 0])

        def project(v):
            x, y, z = v
            return np.array([3.48 + 1.12*(x - .55*y), -.60 + 1.12*(.35*y + z), 0])

        def lattice(point, tint):
            lo, hi = -1.25, 1.25
            face = Polygon(*(point(x, y) for x, y in
                             [(lo, lo), (hi, lo), (hi, hi), (lo, hi)]),
                           stroke_color=tint, stroke_width=1.5, fill_color=tint, fill_opacity=.10)
            lines = VGroup()
            for t in np.arange(-1, 1.1, .5):
                for a, b in [((t, lo), (t, hi)), ((lo, t), (hi, t))]:
                    lines.add(Line(point(*a), point(*b), color=tint,
                                   stroke_width=2 if t == 0 else 1, stroke_opacity=.60))
            return VGroup(face, lines).set_z_index(-1)

        def vector(start, end, color):
            return Arrow(start, end, buff=0, color=color, stroke_width=3.4,
                         max_tip_length_to_length_ratio=.26, tip_length=.15)

        sheet = lattice(source, QUERY_BLUE)
        inputs = VGroup(*(marker(i, source(*s["x"]), QUERY_BLUE) for i, s in enumerate(SAMPLES)))
        names = VGroup(*(MathTex(fr"x_{i+1}", color=QUERY_BLUE, font_size=28)
                         .next_to(dot, DOWN + LEFT, buff=.06) for i, dot in enumerate(inputs)))
        origin = project(ZERO)
        axes = VGroup(*(vector(origin, project(end), MUTED) for end in
                        [(2.4, 0, 0), (0, 2.6, 0), (0, 0, 2.05)]))
        example = label("示例").move_to((3.65, 2.72, 0))
        begin(0)
        play(0, .40, FadeIn(sheet), Create(axes), FadeIn(example), FadeIn(badge))
        play(0, 1, LaggedStart(*(FadeIn(VGroup(dot, name)) for dot, name in zip(inputs, names)),
                               lag_ratio=.30))

        w = np.array(EXAMPLE["W_0"])
        weight = matrix("W_0", EXAMPLE["W_0"], -.75, .38)
        basis = VGroup()
        begin(1)
        for j, e in enumerate(np.eye(2)):
            edge = vector(source(0, 0), source(*e), QUERY_BLUE)
            result = vector(origin, project(w @ e), INK)
            basis.add(result)
            play(1, .25 + .49*j, GrowArrow(edge), *([FadeIn(weight)] if j == 0 else []))
            play(1, .50 + .50*j, TransformFromCopy(edge, result), FadeOut(edge))

        mapped = lattice(lambda x, y: project(w @ [x, y]), MUTED)
        outputs = VGroup(*(marker(i, project(v), INK) for i, v in enumerate(BASE)))
        begin(2)
        play(2, .18, FadeOut(weight), FadeOut(basis))
        play(2, 1, TransformFromCopy(sheet, mapped), TransformFromCopy(inputs, outputs))

        targets = VGroup(*(marker(i, project(v), ACCENT_RED, hollow=True).scale(1.28)
                           for i, v in enumerate(TARGET)))
        drops = VGroup()
        reveals = []
        for target, (x, y, z) in zip(targets, TARGET):
            if z:
                drop = DashedLine(project((x, y, 0)), project((x, y, z)),
                                  dash_length=.065, stroke_width=1.8, color=ACCENT_RED)
                drops.add(drop)
                reveals.append(Create(drop))
            reveals.append(Create(target))
        begin(3)
        play(3, 1, LaggedStart(*reveals, lag_ratio=.42))

        corrections = VGroup(*(vector(project(a), project(b), ACCENT_RED)
                               for a, b in zip(BASE, TARGET)))
        outputs.set_z_index(2)
        targets.set_z_index(2)
        begin(4)
        play(4, 1, LaggedStart(*(GrowArrow(a) for a in corrections), lag_ratio=.45))

        translated = VGroup(*(a.copy().shift(origin - a.get_start()) for a in corrections))
        delta = formula(r"\Delta h_i=h_i^*-W_0x_i")
        begin(5)
        play(5, .72, TransformFromCopy(corrections, translated),
             corrections.animate.set_opacity(.35))
        play(5, 1, FadeIn(delta))

        card = Rectangle(width=3.1, height=1.4, color=MUTED, stroke_width=2,
                         fill_color=CARD_BG, fill_opacity=1).move_to((-4.48, .15, 0))
        model = label("GPT-3 175B").next_to(card, UP, buff=.21)
        query = MathTex("W_q", color=INK).move_to(card)
        task = label("WikiSQL").next_to(card, DOWN, buff=.19)
        begin(6)
        play(6, .55, Transform(sheet, card), FadeOut(inputs), FadeOut(names), FadeOut(delta))
        play(6, 1, FadeIn(query), FadeIn(model), FadeIn(task))

        base_box = card.copy().stretch_to_fit_width(2.10).align_to(card, LEFT)
        branch = card.copy().stretch_to_fit_width(.77).align_to(card, RIGHT).set_color(HEAD_PLUM)
        branch.set_fill(HEAD_PLUM, opacity=.12)
        rank = MathTex("r=1", color=HEAD_PLUM, font_size=24).move_to(branch)
        direction = TARGET[0] - BASE[0]
        guide = Line(project(-1.4*direction), project(3.7*direction), color=HEAD_PLUM,
                     stroke_width=3.6)
        begin(7)
        play(7, .56, Transform(sheet, base_box), query.animate.move_to(base_box),
             FadeIn(branch), FadeIn(rank), FadeOut(translated), FadeOut(corrections), FadeOut(drops))
        play(7, 1, Create(guide), targets[1:].animate.set_stroke(opacity=.48),
             mapped.animate.set_opacity(.08))
        self.wait_until(scene_duration)
