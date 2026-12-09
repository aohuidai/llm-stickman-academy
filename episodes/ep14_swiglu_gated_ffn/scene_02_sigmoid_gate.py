"""Two projections of one moving point in a bias-free GLU channel."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Circle, Create, DashedLine, DecimalNumber, Dot, DOWN, FadeIn,
    FadeOut, GrowArrow, LEFT, Line, MathTex, NumberPlane, RIGHT, Text,
    ReplacementTransform, Transform, TransformFromCopy, UP, ValueTracker, VGroup, VMobject,
    always_redraw,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, INK, KEY_AMBER, MUTED, PAPER_BG, QUERY_BLUE, RULE_LINE,
    SANS_FONT, VALUE_GREEN,
)


def at(x, y):
    return np.array([x, y, 0.])


def formula(tex, x, y, color=INK, size=31):
    return MathTex(tex, color=color, font_size=size).move_to(at(x, y))


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


class Scene02SigmoidGate(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_sigmoid_gate")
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

        self.add_section_header("EP 14 / 02", "固定门值，移动第二路")
        self.add(make_paper_badge("Shazeer, 2020 · Eq. 4").shift(.28 * LEFT + .10 * UP))
        plane = NumberPlane(
            x_range=(-2.5, 2.5, 1), y_range=(-2.5, 2.5, 1), x_length=4.42, y_length=4.42,
            axis_config={"color": MUTED, "stroke_width": 2},
            background_line_style={"stroke_color": RULE_LINE, "stroke_width": 1.1},
            faded_line_ratio=0,
        ).move_to(at(-3.48, .03))
        p = plane.c2p
        value = ValueTracker(1)
        pos = lambda: p(2, value.get_value())
        marker = always_redraw(lambda: VGroup(
            Circle(radius=.135, color=INK, stroke_width=2),
            Dot(radius=.062, color=INK)).move_to(pos()).set_z_index(5))
        xfoot = Dot(p(2, 0), color=QUERY_BLUE, radius=.055)
        yfoot = always_redraw(lambda: Dot(p(0, value.get_value()), color=KEY_AMBER, radius=.055))
        horizontal = always_redraw(lambda: DashedLine(p(0, value.get_value()), pos(),
                                     color=KEY_AMBER, stroke_width=2, dash_length=.08))
        vertical = always_redraw(lambda: DashedLine(p(2, 0), pos()+UP*1e-6,
                                   color=QUERY_BLUE, stroke_width=2, dash_length=.08))
        self.add(plane, formula("x_1", -.95, -.17), formula("x_2", -3.78, 2.35),
                 Text("示例", font=SANS_FONT, color=MUTED, font_size=22).move_to(at(-5.81, 2.73)),
                 Arrow(p(0, 0), p(1, 0), buff=0, color=QUERY_BLUE),
                 vertical, xfoot, marker)

        def graph(z, g):
            return at(4.32 + .4*z, .88 + .95*g)

        def curve(zs, fn):
            return VMobject(color=QUERY_BLUE, stroke_width=3.4).set_points_as_corners(
                [graph(z, fn(z)) for z in zs])

        axes = VGroup(Line(graph(-4.4, 0), graph(4.4, 0)),
                      Line(graph(0, -.16), graph(0, 1.56))).set_stroke(MUTED, 1.3)
        relu = curve([-4.2, 0, 1.53], lambda z: max(0, z))
        branch = Arrow(at(.65, -.45), at(2.0, -.45), buff=0, color=MUTED)
        column = formula(r"V_{:,1}=(0,1)^{\mathsf T}", 2.05, -.45, KEY_AMBER)
        self.add(axes, relu, branch)
        begin(0)
        play(0, .45, ReplacementTransform(branch, column))
        play(0, .91, GrowArrow(Arrow(p(0, 0), p(0, 1), buff=0, color=KEY_AMBER)),
             FadeIn(horizontal), FadeIn(yfoot))

        zero, unit = 4.32, 1.32
        def ruler(y):
            return VGroup(Line(at(zero-unit*1.2, y), at(zero+unit*1.2, y)),
                          *(Line(at(zero+unit*k, y-.085), at(zero+unit*k, y+.085))
                            for k in (-1, 0, 1))).set_stroke(MUTED, 1.5)

        def bar(y, factor, color):
            def draw():
                end = zero + unit*factor*value.get_value()
                return VGroup(Line(at(zero,y), at(end,y), stroke_width=6, color=color),
                              Dot(at(end,y), radius=.053, color=color))
            return always_redraw(draw)

        def readout(symbol, y, factor, color):
            label = formula(symbol, .85, y, color)
            number = DecimalNumber(factor, num_decimal_places=2, color=color, font_size=31)
            number.next_to(label, RIGHT, buff=.09)
            anchor = number.get_left().copy()
            number.add_updater(lambda n: n.set_value(factor*value.get_value()).move_to(anchor, aligned_edge=LEFT))
            return VGroup(label, number)

        begin(1)
        z_label = formula("z=2.00", 1.32, 1.35, QUERY_BLUE)
        v_label = readout("v=", -.45, 1, KEY_AMBER)
        gold = bar(-.45, 1, KEY_AMBER)
        play(1, .94, FadeOut(column), TransformFromCopy(xfoot, z_label),
             TransformFromCopy(yfoot.copy().clear_updaters(), v_label.suspend_updating()), Create(ruler(-.45)), FadeIn(gold))

        v_label.resume_updating()
        begin(2)
        gate = sigmoid(2)
        cursor = ValueTracker(2)
        gate_dot = always_redraw(lambda: Dot(graph(cursor.get_value(), sigmoid(cursor.get_value())),
                                             radius=.065, color=QUERY_BLUE))
        guide = always_redraw(lambda: DashedLine(graph(cursor.get_value(),0),
                              gate_dot.get_center(), color=QUERY_BLUE, stroke_width=1.7))
        gate_label = formula(r"g\approx0.88", 1.38, .78, QUERY_BLUE)
        play(2, .55, Transform(relu, curve(np.linspace(-4.2, 4.2, 101), sigmoid)),
             FadeIn(formula(r"g=\sigma(z)=\frac{1}{1+e^{-z}}", 4.26, 2.69, QUERY_BLUE)))
        play(2, .95, Create(guide), FadeIn(gate_dot), FadeIn(gate_label))
        begin(3)
        bounds = VGroup(*(DashedLine(graph(-4.25,i), graph(4.25,i), color=MUTED,
                                     dash_length=.10, stroke_width=1.6) for i in (0,1)))
        bounds.set_z_index(-1)
        play(3, .20, Create(bounds), FadeIn(VGroup(*(formula(str(i), 6.22, graph(0,i)[1],
                                                             MUTED, 23) for i in (0,1)))),
             FadeOut(gate_label), FadeOut(z_label))
        play(3, .51, cursor.animate.set_value(-4.15))
        play(3, .83, cursor.animate.set_value(4.15))
        play(3, 1, cursor.animate.set_value(2), FadeIn(gate_label), FadeIn(z_label))

        begin(4)
        h_label = readout(r"h\approx", -1.75, gate, VALUE_GREEN)
        product = bar(-1.75, gate, VALUE_GREEN)
        # Two branches meet beside the rulers, leaving room for negative bars.
        junction = formula(r"\otimes", 2.42, -1.08, INK, 34)
        wires = VGroup(Line(at(2.24,.75), at(2.24,-.94), color=QUERY_BLUE),
                      Line(at(2.78,-.45), at(2.53,-.95), color=KEY_AMBER),
                      Line(at(2.45,-1.25), at(2.72,-1.70), color=VALUE_GREEN)).set_stroke(width=2)
        play(4, .45, Create(wires), FadeIn(junction), FadeIn(formula(r"\mathrm{GLU}", 1.31, 2.33)))
        play(4, .95, Create(ruler(-1.75)), TransformFromCopy(gold.copy().clear_updaters(), product.suspend_updating()), FadeIn(h_label),
             FadeIn(formula("0", zero, -2.02, MUTED, 22)))

        product.resume_updating()
        begin(5)
        contour = DashedLine(p(2,-2.5), p(2,2.5), color=QUERY_BLUE,
                             dash_length=.1, stroke_width=1.6).set_z_index(-1)
        play(5, .25, Create(contour), FadeIn(formula("x_1=2", -1.71, 2.45, QUERY_BLUE, 25)))
        play(5, .96, value.animate.set_value(0))
        begin(6)
        play(6, .95, value.animate.set_value(-1))
        begin(7)
        play(7, .58, value.animate.set_value(1))
        gate_y = .19
        gate_scale = ruler(gate_y)
        records = VGroup(*(Circle(radius=.102, color=MUTED, stroke_width=2.5)
                           .move_to(at(zero+unit*gate, y)) for y in (gate_y, -1.75)))
        play(7, .98, Create(gate_scale), FadeIn(formula("g", 2.59, gate_y, QUERY_BLUE, 24)),
             TransformFromCopy(gate_dot, records[0]), TransformFromCopy(product[1], records[1]))
        self.wait_until(scene_duration)


