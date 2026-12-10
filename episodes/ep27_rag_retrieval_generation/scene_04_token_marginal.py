"""Token marginalization for the same fixed two-token prefix as Scene 3."""
import json
from pathlib import Path

from manim import (
    ArcBetweenPoints, Circle, Create, DOWN, FadeIn, FadeOut, Indicate, LEFT,
    Line, MathTex, Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle,
    Text, Transform, TransformFromCopy, Uncreate, UP, VGroup, VMobject,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    RULE_LINE, SERIF_FONT, VALUE_GREEN,
)


class Scene04TokenMarginal(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_token_marginal")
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

        self.add_section_header("EP 27", "RAG-Token")
        self.add(Text("示例", font=SERIF_FONT, font_size=22, color=KEY_AMBER)
                 .move_to((6.4, 3.59, 0), aligned_edge=RIGHT))
        badge = make_paper_badge("Lewis et al., 2020 · §2.1").shift(LEFT*.2 + UP*.12)

        def math(tex, color=INK, size=33):
            return MathTex(tex, color=color, font_size=size)

        def node(tex, color, x, y):
            ring = Circle(radius=.245, color=color, stroke_width=2,
                          fill_color=PAPER_BG, fill_opacity=1)
            return VGroup(ring, math(tex, color)).move_to((x, y, 0))

        def wire(points, color, width):
            return VMobject(color=color, stroke_width=width).set_points_as_corners(
                [(x, y, 0) for x, y in points])

        xs, ys = (-.90, 1.35), (1.15, -.65)
        weights, probs = (.6, .4), ((.9, .2), (.3, .8))
        priors, columns = [], [VGroup(), VGroup()]
        self.add(badge, math(r"p_\eta(z\mid x)", KEY_AMBER).move_to((-4.9, 2.5, 0)))
        for j, word in enumerate(("柯南", "道尔")):
            head = VGroup(math(f"y_{j+1}", MUTED, 27),
                          Text(word, font=SERIF_FONT, font_size=28, color=INK))
            self.add(head.arrange(RIGHT, buff=.14).move_to((xs[j], 2.5, 0)))

        row_ops, branches, readings = VGroup(), VGroup(), VGroup()
        for i, y in enumerate(ys):
            doc = math("AB"[i], KEY_AMBER).move_to((-5.96, y, 0))
            ring = Circle(radius=.30, color=KEY_AMBER, stroke_width=2).move_to(doc)
            prior = math(f"{weights[i]:.2f}", KEY_AMBER).move_to((-4.9, y, 0))
            priors.append(prior)
            self.add(ring, doc, prior)
            for j, x in enumerate(xs):
                box = Rectangle(width=1.38, height=.72, color=VALUE_GREEN, stroke_width=1.6,
                                fill_color="#D8E8DE", fill_opacity=1)
                cell = VGroup(box, math(f"{probs[i][j]:.2f}", VALUE_GREEN, 40))
                columns[j].add(cell.move_to((x, y, 0)))
            row_ops.add(node(r"\times", VALUE_GREEN, 2.75, y))
            branches.add(Line((2.04, y, 0), (2.5, y, 0), color=RULE_LINE))
            readings.add(math(f"{weights[i]*probs[i][0]*probs[i][1]:.3f}", MUTED, 28)
                         .next_to(row_ops[i], RIGHT, buff=.32))

        sums = [node(r"\sum", HEAD_PLUM, 5.65, .25), node(r"\sum", HEAD_PLUM, xs[1], -1.70)]
        begin(0)
        self.add(*columns, row_ops, branches, readings, sums[0])
        play(0, .86, FadeOut(readings), FadeOut(row_ops))
        begin(1)
        play(1, .53, Uncreate(branches), sums[0].animate.move_to((xs[0], -1.70, 0)))
        play(1, .88, TransformFromCopy(sums[0], sums[1]))

        def focus(j):
            return SurroundingRectangle(columns[j], buff=.09, color=ACCENT_RED, stroke_width=2)

        # Route the upper cell outside the lower cell. Both paths meet at the sum.
        def inputs(j):
            x = xs[j]
            return VGroup(
                wire([(x-.69, ys[0]), (x-.95, ys[0]), (x-.95, -1.32),
                      (x-.18, -1.52)], VALUE_GREEN, 2),
                wire([(x, -1.01), (x, -1.455)], VALUE_GREEN, 2),
            ).set_z_index(-1)

        def factors(j):
            return [math(rf"{weights[i]:.2f}\times", KEY_AMBER, 25)
                    .next_to(columns[j][i], UP, buff=.18) for i in range(2)]

        colors = ("#74AA90", VALUE_GREEN)
        totals, bars = [], []
        def mix(j, beat, labels):
            values = [weights[i]*probs[i][j] for i in range(2)]
            pieces, numbers = VGroup(), VGroup()
            for i, value in enumerate(values):
                strip = Rectangle(width=2.6*value, height=.14 if j == 1 and i == 1 else .11,
                                  stroke_width=0, fill_color=colors[i], fill_opacity=1)
                strip.next_to(columns[j][i], UP, buff=.12)
                pieces.add(strip)
                numbers.add(math(f"{value:.2f}", VALUE_GREEN, 25).next_to(strip, UP, buff=.06))
            play(beat, .39, *(ReplacementTransform(labels[i], numbers[i]) for i in range(2)),
                 *(TransformFromCopy(columns[j][i][1], pieces[i]) for i in range(2)))
            joined = pieces.copy().arrange(RIGHT, buff=.012).move_to((xs[j], -2.13, 0))
            total = math(f"{sum(values):.2f}", VALUE_GREEN, 30).next_to(sums[j], RIGHT, buff=.10)
            play(beat, .88, Transform(pieces, joined), ReplacementTransform(numbers, total))
            totals.append(sum(values))
            bars.append(pieces)

        begin(2)
        frame = focus(0)
        first = factors(0)
        play(2, .48, Create(frame), *(TransformFromCopy(p, f) for p, f in zip(priors, first)))
        play(2, .89, Create(inputs(0)))
        begin(3)
        mix(0, 3, first)

        begin(4)
        arcs = VGroup()
        for i in range(2):
            arc = ArcBetweenPoints(columns[0][i].get_right(), columns[1][i].get_left(),
                                   angle=-.35, color=KEY_AMBER, stroke_width=2)
            arcs.add(arc.add_tip(tip_length=.12))
        play(4, .50, Transform(frame, focus(1)), Create(arcs))
        second = factors(1)
        play(4, .91, *(TransformFromCopy(p, f) for p, f in zip(priors, second)),
             Indicate(arcs, color=ACCENT_RED, scale_factor=1))
        begin(5)
        play(5, .15, FadeOut(arcs), Create(inputs(1)))
        mix(1, 5, second)

        begin(6)
        product = node(r"\times", HEAD_PLUM, 4.75, -1.70)
        a, b = (bar.get_right() for bar in bars)
        links = VGroup(
            wire([(a[0], a[1]), (a[0]+.24, -2.42), (3.2, -2.42), (4.54, -1.84)], HEAD_PLUM, 1.7),
            wire([(b[0], b[1]), (3.0, b[1]), (4.51, -1.72)], HEAD_PLUM, 1.7),
        )
        equation = math(rf"{totals[0]:.2f}\times {totals[1]:.2f}", INK).next_to(product, UP, buff=.36)
        play(6, .45, FadeOut(frame), Create(links), FadeIn(product))
        play(6, .86, TransformFromCopy(VGroup(*bars), equation))
        begin(7)
        number = math(rf"{100*totals[0]*totals[1]:.2f}\%", HEAD_PLUM, 37).move_to(product)
        card = SurroundingRectangle(number, buff=.13, color=HEAD_PLUM, stroke_width=2,
                                   fill_color=PAPER_BG, fill_opacity=1)
        play(7, .67, ReplacementTransform(product, VGroup(card, number)))
        self.wait_until(scene_duration)
