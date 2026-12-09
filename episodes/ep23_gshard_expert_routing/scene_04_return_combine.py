"""Follow two expert slots back to the coordinates of their source tokens."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, Dot, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, Line,
    MathTex, Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle,
    Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, VALUE_GREEN,
)


def math(tex, color=INK, size=34):
    return MathTex(tex, color=color, font_size=size)


def frame(width, height, color=RULE_LINE):
    return Rectangle(width=width, height=height, stroke_color=color, stroke_width=1.5,
                     fill_color=CARD_BG, fill_opacity=.9)


def vector(values, active):
    cells = VGroup()
    for index, value in enumerate(values):
        color = HEAD_PLUM if index == active else RULE_LINE
        cells.add(VGroup(frame(.92, .55, color),
                         math(value, HEAD_PLUM if index == active else MUTED, 30)))
    return cells.arrange(RIGHT, buff=.04)


def link(a, b, color=HEAD_PLUM):
    return Arrow(a, b, buff=.08, color=color, stroke_width=2.3, tip_length=.16,
                 max_tip_length_to_length_ratio=.2)


class Scene04ReturnCombine(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timing = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timing["scenes"] if s["scene_id"] == "scene_04_return_combine")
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
        self.add_section_header("EP 23 / GShard", "带权返回")
        badge = make_paper_badge("Lepikhin et al., 2020").shift(LEFT*.22 + UP*.12)

        def equation(tex):
            return math(tex, size=36).move_to((-1.35, -2.12, 0))

        ys = (1.38, -.65)
        labels, flows, boxes = VGroup(), VGroup(), VGroup()
        for i, (active, idle, color, y) in enumerate(zip("AB", "CD", (QUERY_BLUE, KEY_AMBER), ys)):
            boxes.add(frame(5.58, 1.53).move_to((-3.35, y, 0)))
            labels.add(VGroup(math(f"D_{i}", MUTED, 24), math(active, color),
                              math(idle, MUTED, 26)).arrange(RIGHT, buff=.40)
                       .move_to((-4.78, y+.38, 0)))
            flows.add(math(r"w^i_e\quad\longrightarrow\quad\mathrm{ReLU}"
                           r"\quad\longrightarrow\quad w^o_e", size=32)
                      .move_to((-3.35, y-.27, 0)))
        rail = equation(r"\mathrm{FFN}_e(x)=w^o_e\,\mathrm{ReLU}(w^i_e x)")
        begin(0)
        play(0, .32, FadeIn(boxes), FadeIn(labels), FadeIn(badge))
        play(0, .85, LaggedStart(*(Create(f) for f in flows), lag_ratio=.18), FadeIn(rail))

        origin = RIGHT*3.17 + DOWN*.77
        unit = 1.48
        axes = VGroup(Line(origin+LEFT*2.12, origin+RIGHT*2.20),
                      Line(origin+DOWN*.40, origin+UP*2.78)).set_stroke(MUTED, 1.55)
        curve = VGroup(Line(origin+LEFT*2.0, origin), Line(origin, origin+(RIGHT+UP)*2.0))
        curve.set_stroke(VALUE_GREEN, 4)
        points = VGroup()
        for n in (0, 1):
            dot = Dot(origin+(RIGHT+UP)*unit*n, radius=.065, color=HEAD_PLUM)
            points.add(VGroup(dot, math(f"({n},{n})", size=26).next_to(dot, RIGHT+DOWN, buff=.09)))
        begin(1)
        play(1, .46, Create(axes), Create(curve),
             Transform(rail, equation(r"h=\max(0,w^i_e x)")))
        play(1, .84, FadeIn(points))

        tags, vectors, ties = VGroup(), VGroup(), VGroup()
        for slot, y in zip(("A_0", "B_1"), ys):
            tags.add(math(slot, HEAD_PLUM).move_to((1.12, y, 0)))
            vectors.add(vector(["1", "0", "0", "0"], 0).move_to((3.90, y, 0)))
            ties.add(link((-.55, y, 0), tags[-1].get_left()))
        begin(2)
        play(2, .26, FadeOut(VGroup(axes, curve, points)),
             Transform(rail, equation(r"x_{0,1}=(1,0,0,0)")))
        play(2, .86, *(TransformFromCopy(l[1], t) for l, t in zip(labels, tags)),
             Create(ties), FadeIn(vectors))

        begin(3)
        for i, scale in enumerate(("I", "2I")):
            target = math(r"w^i=I\qquad w^o="+scale, size=33).move_to(flows[i])
            play(3, (.43, .86)[i], Transform(flows[i], target),
                 Transform(vectors[i][0][1], math(f"{i+1:.2f}", HEAD_PLUM, 30)
                           .move_to(vectors[i][0])),
                 *([Transform(rail, equation(r"\mathrm{FFN}_A(x_1)=x_1,\quad"
                                             r"\mathrm{FFN}_B(x_1)=2x_1"))] if i == 0 else []))

        # Reuse the device frames as the two expert-side endpoints of AllToAll.
        source = VGroup(*(math(s, HEAD_PLUM).move_to((-1.40, y, 0))
                          for s, y in zip(("A_0", "B_1"), ys)))
        groups = VGroup(*(VGroup(frame(2.20, .76), math(f"D_{i}\\,/\\,G_{i}"))
                          .move_to((2.52, y, 0)) for i, y in enumerate(ys)))
        ends = [(source[i].get_right(), groups[j].get_left(),
                 HEAD_PLUM if j == 0 else RULE_LINE) for i in range(2) for j in range(2)]
        outbound = VGroup(*(link(b, a, c) for a, b, c in ends))
        inbound = VGroup(*(link(a, b, c) for a, b, c in ends))
        begin(4)
        play(4, .30, FadeOut(ties), FadeOut(vectors), FadeOut(flows),
             ReplacementTransform(tags, source), FadeIn(groups),
             Transform(rail, equation(r"\mathrm{AllToAll}:\ EGCM\longrightarrow GECM")))
        play(4, .52, Create(outbound))
        play(4, .73, Transform(outbound, inbound))
        landed = VGroup(*(math(s, HEAD_PLUM, 28).move_to((4.68, ys[0]+dy, 0))
                          for s, dy in zip(("A_0", "B_1"), (.23, -.23))))
        play(4, 1, *(TransformFromCopy(a, b) for a, b in zip(source, landed)))

        rows = VGroup()
        for i in range(4):
            row = VGroup(*(frame(.90, .55) for _ in range(4))).arrange(RIGHT, buff=.04)
            rows.add(row.move_to((3.65, 1.07-.74*i, 0)))
        row_names = VGroup(*(math(f"y_{i+1}", MUTED, 25).next_to(row, RIGHT, buff=.18)
                             for i, row in enumerate(rows)))
        focus = SurroundingRectangle(rows[0], buff=.055, color=HEAD_PLUM, stroke_width=2.4)
        arrows = VGroup(*(link(s.get_right(), rows[0].get_left()+UP*dy)
                          for s, dy in zip(source, (.15, -.15))))
        begin(5)
        play(5, .34, FadeOut(outbound), FadeOut(groups), FadeOut(landed),
             Transform(rail, equation(r"y_s=\sum_e\mathcal{G}_{s,e}\,\mathrm{FFN}_e(x_s)")))
        source_values = VGroup(*(math(v, size=31).move_to((-3.7, y-.22, 0))
                                 for v, y in zip((r"(1.00,0,0,0)", r"(2.00,0,0,0)"), ys)))
        play(5, .86, FadeIn(source_values), FadeIn(rows), FadeIn(row_names), Create(arrows),
             Create(focus))

        def numbers(row, values, active):
            return VGroup(*(math(v, VALUE_GREEN if i == active else MUTED, 29).move_to(cell)
                            for i, (v, cell) in enumerate(zip(values, row))))

        bars = VGroup()
        for value, color in ((.60, VALUE_GREEN), (.80, "#316978")):
            rect = Rectangle(width=value*2.30, height=.43, stroke_width=0,
                             fill_color=color, fill_opacity=1)
            bars.add(VGroup(rect, math(f"{value:.2f}", CARD_BG, 25)))
        bars.arrange(RIGHT, buff=.03).move_to((3.65, 1.99, 0))
        first = numbers(rows[0], ("1.40", "0", "0", "0"), 0)
        begin(6)
        play(6, .42, Transform(focus, SurroundingRectangle(rows[0][0], buff=.035,
                                                            color=HEAD_PLUM, stroke_width=2.4)),
             TransformFromCopy(source_values[0][0][:4], bars[0]),
             Transform(rail, equation(r"0.60\cdot1+0.40\cdot2=1.40")))
        play(6, .67, TransformFromCopy(source_values[1][0][:4], bars[1]))
        play(6, .93, TransformFromCopy(bars, first[0]), FadeIn(first[1:]))

        second = numbers(rows[1], ("0", "1.25", "0", "0"), 1)
        begin(7)
        play(7, .39, FadeOut(bars), FadeOut(arrows[0]),
             VGroup(boxes[0], labels[0], source[0], source_values[0]).animate.set_opacity(.32),
             Transform(source[1], math("B_0", HEAD_PLUM).move_to(source[1])),
             Transform(source_values[1], math(r"(0,2,0,0)", size=31).move_to(source_values[1])),
             Transform(arrows[1], link(source[1].get_right(), rows[1].get_left())),
             Transform(focus, SurroundingRectangle(rows[1][1], buff=.035, color=HEAD_PLUM,
                                                    stroke_width=2.4)))
        play(7, .85, Transform(rail, equation(r"\tfrac{5}{8}\cdot2=1.25")),
             TransformFromCopy(source_values[1], second))
        self.wait_until(scene_duration)
