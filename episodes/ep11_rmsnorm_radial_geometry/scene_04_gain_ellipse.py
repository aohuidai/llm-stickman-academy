"""Learned coordinate gains deform the normalized locus."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arc, Arrow, Circle, Create, DashedLine, DashedVMobject, Dot, DOWN,
    FadeIn, FadeOut, LEFT, Line, MathTex, Rectangle, RIGHT, RoundedRectangle,
    Text, Transform, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene04GainEllipse(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_gain_ellipse")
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
        self.add_section_header("EP 11 / RMSNorm", "增益如何改变轨迹")
        badge = make_paper_badge("Zhang & Sennrich, 2019").shift(.42*LEFT + .5*UP)

        def tex(value, x, y, color=INK, size=36):
            return MathTex(value, color=color, font_size=size).move_to((x, y, 0))

        for left, right, title in [(-6.35, .65, "示例"), (1, 6.35, "逐维增益")]:
            panel = RoundedRectangle(width=right-left, height=4.9, corner_radius=.09,
                                     color=RULE_LINE, stroke_width=1.2).set_x((left+right)/2)
            tag = Text(title, font=SANS_FONT, font_size=21, color=MUTED)
            self.add_to_stage(panel, tag.move_to((left, 2.74, 0), aligned_edge=LEFT))
        self.add_to_stage(badge)

        origin = np.array([-3.30, .05, 0])
        radius = .55*np.sqrt(2)
        a = .55*np.array([3., 1., 0])
        u = a/np.sqrt(5)
        stretched = u*np.array([2, 1, 1])
        z = stretched*np.array([1, .5, 1])

        axes = VGroup(Line((-6.1, .05, 0), (.35, .05, 0)),
                      Line((-3.3, -2.18, 0), (-3.3, 2.16, 0)))
        for axis, normal, marks in [(RIGHT, UP, range(-5, 7)), (UP, RIGHT, range(-3, 4))]:
            for i in marks:
                p = origin + .55*i*axis
                axes.add(Line(p-.045*normal, p+.045*normal))
        axes.set_stroke(MUTED, 1.3)
        axes.add(tex("O", -3.5, -.16, MUTED, 25))
        curve = Circle(radius=radius, color=VALUE_GREEN, stroke_width=3.5).move_to(origin)
        ghost = DashedVMobject(curve.copy(), num_dashes=38).set_stroke(VALUE_GREEN, 1.5, .65)
        point = Dot(origin+u, radius=.06, color=VALUE_GREEN).set_z_index(3)
        u_label = tex("U", *(origin+u+.22*UP+.13*RIGHT)[:2], VALUE_GREEN, 27)
        self.add(axes, curve, point, u_label)

        # Both controls share the same linear scale, so knob positions are comparable.
        def knob_x(g):
            return 2.55 + 1.55*(g-.5)

        def slider(index, y):
            rail = Line((knob_x(.5), y, 0), (knob_x(2), y, 0), color=RULE_LINE, stroke_width=4)
            ticks = VGroup(*(Line((knob_x(g), y-.08, 0), (knob_x(g), y+.08, 0),
                                  color=MUTED, stroke_width=1.3) for g in (.5, 1, 2)))
            knob = Dot((knob_x(1), y, 0), radius=.095, color=HEAD_PLUM)
            value = tex("1", 5.55, y, HEAD_PLUM)
            return VGroup(tex(fr"g_{index}", 1.88, y, HEAD_PLUM), rail, ticks, knob, value)

        sx, sy = slider(1, .65), slider(2, -.43)
        rule = tex(r"z_i=g_i u_i", 3.68, 1.65)
        begin(0)
        play(0, .95, FadeIn(rule), FadeIn(sx), FadeIn(sy))

        def projection(v):
            p = origin+v
            return VGroup(Line(origin, origin+v[0]*RIGHT, color=HEAD_PLUM, stroke_width=4),
                          DashedLine(p, origin+v[0]*RIGHT, dash_length=.05,
                                     color=HEAD_PLUM, stroke_width=2))

        guide = projection(u)
        begin(1)
        play(1, .16, FadeOut(u_label), FadeIn(guide))
        play(1, 1, curve.animate.stretch(2, 0, about_point=origin).set_color(HEAD_PLUM),
             point.animate.move_to(origin+stretched).set_color(HEAD_PLUM),
             Transform(guide, projection(stretched)), sx[3].animate.set_x(knob_x(2)),
             Transform(sx[4], tex("2", 5.55, .65, HEAD_PLUM)))

        pins = VGroup(*(Dot(origin+sign*radius*UP, radius=.052, color=KEY_AMBER)
                        for sign in (-1, 1)))
        half_axis = Line(origin, origin+radius*LEFT, color=KEY_AMBER, stroke_width=4)
        measure = tex(r"\sqrt{2}", 3.68, -1.45, KEY_AMBER, 30)
        begin(2)
        play(2, .36, FadeOut(guide), FadeIn(pins), Create(half_axis), FadeIn(measure))
        play(2, 1, half_axis.animate.stretch(2, 0, about_point=origin),
             Transform(measure, tex(r"\sqrt{2}\;\longrightarrow\;2\sqrt{2}", 3.68, -1.45, KEY_AMBER, 30)))
        begin(3)
        play(3, .18, FadeOut(half_axis), FadeOut(measure), FadeIn(ghost))
        play(3, 1, curve.animate.stretch(.5, 1, about_point=origin), point.animate.move_to(origin+z),
             *(pin.animate.set_y(origin[1]+sign*radius/2) for pin, sign in zip(pins, (-1, 1))),
             sy[3].animate.set_x(knob_x(.5)), Transform(sy[4], tex(r"\tfrac12", 5.55, -.43, HEAD_PLUM)))

        equation = tex(r"\frac{z_1^2}{8}+2z_2^2=1", 3.68, .76, HEAD_PLUM, 40)
        coords = tex(r"z=(6,\,1/2)/\sqrt5", 3.68, -.62)
        halo = Circle(radius=.125, color=HEAD_PLUM, stroke_width=2).move_to(origin+z)
        begin(4)
        play(4, .42, FadeOut(sx), FadeOut(sy), FadeOut(rule), FadeOut(pins))
        play(4, 1, FadeIn(equation), Create(halo), FadeIn(coords))

        rays = VGroup(Line(origin, origin+u, color=VALUE_GREEN, stroke_width=3),
                      Line(origin, origin+z, color=HEAD_PLUM, stroke_width=2))
        theta_u, theta_z = np.arctan2(u[1], u[0]), np.arctan2(z[1], z[0])
        angle = Arc(radius=.60, start_angle=theta_z, angle=theta_u-theta_z,
                    arc_center=origin, color=KEY_AMBER, stroke_width=3)
        travelers = VGroup(*(Dot(origin+k*a, radius=.064, color=QUERY_BLUE) for k in (1, 2)))
        names = VGroup(*(tex(name, *(origin+k*a+.22*UP)[:2], QUERY_BLUE, 27)
                         for k, name in [(1, "A"), (2, "B")]))
        trail = DashedLine(origin+2*a, origin+u, color=QUERY_BLUE, stroke_width=1.8)
        begin(5)
        play(5, .28, FadeOut(halo), FadeIn(rays), Create(angle), FadeIn(travelers), FadeIn(names), Create(trail))
        play(5, .66, *(p.animate.move_to(origin+u) for p in travelers))
        self.remove(travelers)
        shared = Dot(origin+u, radius=.067, color=VALUE_GREEN).set_z_index(4)
        shift = Line(origin+u, origin+z, color=HEAD_PLUM, stroke_width=2)
        self.add(shared)
        play(5, 1, FadeOut(names), FadeOut(trail), Create(shift),
             shared.animate.move_to(origin+z).set_color(HEAD_PLUM))

        def fraction(factor):
            rows = []
            for symbol in [r"\mathbf a", r"\mathrm{RMS}(\mathbf a)"]:
                parts = ["2", symbol] if factor else [symbol]
                rows.append(MathTex(*parts, color=INK, font_size=39))
            bar = Line(LEFT, RIGHT, color=INK, stroke_width=1.8).set_width(max(r.width for r in rows)+.2)
            return VGroup(rows[0], bar, rows[1]).arrange(DOWN, buff=.09).move_to((3.68, .63, 0))

        ratio = fraction(True)
        condition = tex(r"\mathrm{RMS}(c\mathbf a)=c\,\mathrm{RMS}(\mathbf a),\quad c>0",
                        3.68, -.84, KEY_AMBER, 30)
        begin(6)
        play(6, .3, FadeOut(equation), FadeOut(coords), FadeIn(ratio), FadeIn(condition))
        play(6, .61, ratio[0][0].animate.set_color(KEY_AMBER), ratio[2][0].animate.set_color(KEY_AMBER))
        play(6, 1, Transform(ratio, fraction(False)))

        def node(name, x, y, color):
            shape = Circle(radius=.32, color=color, stroke_width=2, fill_color=PAPER_BG, fill_opacity=1)
            return VGroup(shape, tex(name, 0, 0, color, 34)).move_to((x, y, 0))

        def link(start, end):
            return Arrow(start, end, buff=.35, color=MUTED, stroke_width=2.5, tip_length=.14)

        inputs = VGroup(node("A", -5.4, .87, QUERY_BLUE), node("B", -5.4, -.87, QUERY_BLUE))
        merge, output = node("U", -3.18, 0, VALUE_GREEN), node("z", -.42, 0, HEAD_PLUM)
        incoming = VGroup(*(link(n.get_center(), merge.get_center()) for n in inputs))
        outgoing = link(merge.get_center(), output.get_center())
        gain_label = tex(r"\odot\,g", outgoing.get_x(), .35, HEAD_PLUM, 31)
        cells = VGroup()
        for index, value in [(1, "2"), (2, r"\tfrac12")]:
            box = Rectangle(width=1.52, height=.95, color=HEAD_PLUM, stroke_width=1.5,
                            fill_color=CARD_BG, fill_opacity=1)
            cell = VGroup(box, tex(value, 0, 0, HEAD_PLUM, 40))
            cell.add(tex(fr"g_{index}", 0, .84, HEAD_PLUM, 29))
            cells.add(cell)
        cells.arrange(RIGHT, buff=.14).move_to((3.68, .16, 0))
        begin(7)
        play(7, .24, FadeOut(VGroup(axes, curve, ghost, rays, angle, point, shared, shift)),
             FadeOut(ratio), FadeOut(condition))
        play(7, .62, FadeIn(inputs), Create(incoming), FadeIn(merge), FadeIn(cells))
        play(7, 1, Create(outgoing), FadeIn(gain_label), FadeIn(output))
        self.wait_until(scene_duration)
