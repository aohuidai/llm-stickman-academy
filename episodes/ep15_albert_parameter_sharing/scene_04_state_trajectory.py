"""Two calls to a shared operator, followed by the Figure 1(a) observation."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arc, Arrow, Circle, Create, DashedVMobject, Dot, DOWN, FadeIn, FadeOut,
    Indicate, LEFT, Line, MathTex, MoveAlongPath, PI, RIGHT, RoundedRectangle,
    Sector, Succession, Text, Transform, TransformFromCopy, UP, VGroup, VMobject,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene04StateTrajectory(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_state_trajectory")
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
        self.add_section_header("EP 15 / 04", "Cross-layer parameter sharing")
        badge = make_paper_badge("Lan et al., ICLR 2020").shift(.24*LEFT + .12*UP)

        def tex(s, size=33, color=INK):
            return MathTex(s, font_size=size, color=color)

        def label(s, size, color=INK):
            return Text(s, font=SANS_FONT, font_size=size, color=color)

        def tile(symbol, width, fill):
            frame = RoundedRectangle(width=width, height=.70, corner_radius=.09,
                                     color=HEAD_PLUM, stroke_width=2.3,
                                     fill_color=fill, fill_opacity=1)
            return VGroup(frame, symbol)

        colors = (QUERY_BLUE, KEY_AMBER)
        layers = VGroup(*(tile(tex(rf"\mathrm{{Layer}}\ {i}"), 1.84, CARD_BG)
                          for i in (1, 2))).arrange(RIGHT, buff=1.42).move_to((-3.45, .64, 0))
        theta = tile(tex(r"\theta", 40, HEAD_PLUM), .83, "#EBE3F8").move_to((-3.45, 2.20, 0))
        connections = VGroup(*(VMobject(color=HEAD_PLUM, stroke_width=2).set_points_as_corners(
            [theta.get_bottom(), [-3.45, 1.52, 0], [block.get_x(), 1.52, 0], block.get_top()])
            for block in layers))
        forward = Arrow(layers[0].get_right(), layers[1].get_left(), buff=.08, color=MUTED,
                        stroke_width=2, tip_length=.13)
        origin = np.array([3.05, .05, 0])
        unit = .83

        def point(x, y):
            return origin + unit * (x*RIGHT + y*UP)

        axes = VGroup(Arrow(point(-3.15, 0), point(3.48, 0), color=MUTED, buff=0,
                            stroke_width=2, tip_length=.13),
                      Arrow(point(0, -1.55), point(0, 2.96), color=MUTED, buff=0,
                            stroke_width=2, tip_length=.13))
        axes.add(tex("x", 28).next_to(axes[0].get_end(), RIGHT, buff=.11),
                 tex("y", 28).next_to(axes[1].get_end(), UP, buff=.06))
        for k in (-2, -1, 0, 1, 2):
            p = point(k, 0)
            axes.add(Line(p-.06*UP, p+.06*UP, color=MUTED),
                     tex(str(k), 23, MUTED).move_to(p-.29*UP + (.19*LEFT if k == 0 else 0)))
        for k in (1, 2):
            p = point(0, k)
            axes.add(Line(p-.06*RIGHT, p+.06*RIGHT, color=MUTED),
                     tex(str(k), 23, MUTED).move_to(p+.24*RIGHT+.12*UP))

        example = label("示例", 22, MUTED).move_to((.72, 2.56, 0))
        words = VGroup(*(label(w, 25, c) for w, c in zip(("model", "size"), colors)))
        for w, y in zip(words, (-.61, -1.29)):
            w.move_to((-5.97, y, 0), aligned_edge=LEFT)

        def state_rows(step):
            xy = ((1, 0), (0, 1), (-1, 0))[step]
            rows = VGroup()
            for n, (word, color) in enumerate(zip(words, colors), start=1):
                pair = rf"{n*xy[0]:.2f},\;{n*xy[1]:.2f}"
                row = MathTex("(", pair, rf",\;{n:.2f}", ")", font_size=31, color=MUTED)
                row[1].set_color(color)
                rows.add(row.move_to((-4.45, word.get_y(), 0), aligned_edge=LEFT))
            return rows

        rows = state_rows(0)
        starts = [point(n, 0) for n in (1, 2)]
        points = VGroup(*(Dot(p, radius=.095, color=c).set_z_index(3) for p, c in zip(starts, colors)))
        marks = VGroup(*(Line(p+.08*DOWN, p+.15*DOWN, color=c, stroke_width=3)
                         for p, c in zip(starts, colors)))
        begin(0)
        play(0, .46, FadeIn(layers), FadeIn(theta), Create(connections), Create(forward), FadeIn(badge))
        play(0, 1, FadeIn(axes), FadeIn(example), FadeIn(words), FadeIn(rows))
        begin(1)
        play(1, .78, *(TransformFromCopy(row[1], dot) for row, dot in zip(rows, points)), FadeIn(marks))

        rule = tex(r"F(x,y,z)=(-y,x,z)", 39, HEAD_PLUM).move_to((-3.52, -2.18, 0))
        angle = Arc(radius=.37, start_angle=0, angle=PI/2, arc_center=origin,
                    color=HEAD_PLUM, stroke_width=2).add_tip(tip_length=.09, tip_width=.08)
        begin(2)
        play(2, .88, FadeIn(rule), Create(angle), Indicate(theta, color=HEAD_PLUM))

        def quarter_paths(step):
            return VGroup(*(Arc(radius=n*unit, start_angle=step*PI/2, angle=PI/2,
                                arc_center=origin, color=c, stroke_width=2.1)
                            for n, c in enumerate(colors, start=1)))

        def trace(step, beat):
            arcs = quarter_paths(step)
            play(beat, .91, *(MoveAlongPath(dot, arc) for dot, arc in zip(points, arcs)),
                 *(Create(arc) for arc in arcs), Transform(rows, state_rows(step+1)))
            return arcs

        def ring(p, c):
            return Circle(radius=.095, stroke_width=2.6, color=c,
                          fill_color=PAPER_BG, fill_opacity=1).move_to(p).set_z_index(2)

        hollow = VGroup(*(ring(p, c) for p, c in zip(starts, colors)))
        begin(3)
        self.add(hollow)
        first = trace(0, 3)

        # Route the hypothetical direct input below the plot and above the state rows.
        guide = DashedVMobject(VMobject(color=RULE_LINE, stroke_width=1.6).set_points_as_corners(
            [starts[1]+.18*DOWN, [4.71, -.62, 0], [-1.82, -.62, 0], layers[1].get_bottom()]),
            num_dashes=41)
        output = VGroup(*(Dot(radius=.072, color=c) for c in colors)).arrange(DOWN, buff=.08)
        output.next_to(layers[0], RIGHT, buff=.12).shift(UP*.21)
        entry = output.copy().next_to(layers[1], LEFT, buff=.12).shift(UP*.21)
        begin(4)
        play(4, .36, FadeIn(guide), TransformFromCopy(points, output))
        play(4, .91, TransformFromCopy(output, entry), FadeOut(guide))

        halfway = VGroup()
        for n, c in enumerate(colors, start=1):
            p = point(0, n)
            half = Sector(radius=.091, start_angle=PI/2, angle=PI, color=c,
                          fill_opacity=1, stroke_width=0).shift(p).set_z_index(2.1)
            halfway.add(VGroup(ring(p, c), half))
        begin(5)
        self.add(halfway)
        second = trace(1, 5)
        nested = tex(r"h_2=F(F(h_0))", 40, HEAD_PLUM).move_to(rule)
        begin(6)
        play(6, .93, Transform(rule, nested), Succession(*(Indicate(group, scale_factor=1,
             color=VALUE_GREEN) for group in (points, halfway, hollow))))

        citation = VGroup(label("Figure 1(a)", 25, HEAD_PLUM), label("ALBERT-large", 29)
                          ).arrange(RIGHT, buff=.32).move_to((3.05, 1.94, 0))
        endpoints = VGroup(*(tex(s, 41) for s in (r"h_{23}", r"h_{24}"))
                           ).arrange(RIGHT, buff=2.2).move_to((3.05, .48, 0))
        edge = Arrow(endpoints[0].get_right(), endpoints[1].get_left(), buff=.17,
                     color=HEAD_PLUM, stroke_width=3, tip_length=.16)
        layer_number = tex(r"\mathrm{Layer}\ 24", 28, MUTED).next_to(edge, UP, buff=.15)
        distance = tex(r"\lVert h_{24}-h_{23}\rVert_2>0", 43, VALUE_GREEN).move_to((3.05, -.82, 0))
        begin(7)
        play(7, .23, FadeOut(VGroup(axes, example, first, second, angle, marks, hollow, halfway,
                                    points, words, rows, output, entry, rule)))
        play(7, .62, FadeIn(citation), FadeIn(endpoints), Create(edge), FadeIn(layer_number))
        play(7, .92, FadeIn(distance))
        self.wait_until(scene_duration)

