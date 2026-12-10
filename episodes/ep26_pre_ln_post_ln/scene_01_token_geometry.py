"""A single decoder token, centered and rescaled in feature space."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Circle, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, LaggedStart,
    LEFT, Line, MathTex, Polygon, Rectangle, ReplacementTransform, RIGHT,
    RoundedRectangle, SurroundingRectangle, Text, Transform, UP, ValueTracker,
    VGroup, VMobject, always_redraw,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT,
)


class Scene01TokenGeometry(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_token_geometry")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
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

        self.add_section_header("EP 26 / LAYER NORM", "词元落在什么地方")
        badge = make_paper_badge("Xiong et al., ICML 2020").shift(.28 * LEFT + .08 * UP)
        def math(tex, size=38, color=INK):
            return MathTex(tex, font_size=size, color=color)

        def label(s):
            return Text(s, font=SANS_FONT, font_size=22, color=MUTED)

        example = label("示例").move_to((1.63, 2.28, 0))
        rule = Line((1.12, 1.94, 0), (6.23, 1.94, 0), color=RULE_LINE, stroke_width=1)
        self.add(badge, example, rule)

        x = np.array([1., 2., 3.])
        c = x - x.mean()
        z = c / x.std()
        u = c / np.linalg.norm(c)
        n = np.ones(3) / np.sqrt(3)
        v = np.cross(n, u)
        angle = ValueTracker(.64)
        origin = np.array([-3.0, -.32, 0.])

        def project(p):
            vertical = np.cos(angle.get_value()) * v + np.sin(angle.get_value()) * n
            return origin + .96 * (np.dot(p, u) * RIGHT + np.dot(p, vertical) * UP)

        def plane_patch():
            corners = [project(a*u + b*v) for a, b in
                       [(-2.35, -1.85), (2.35, -1.85), (2.35, 1.85), (-2.35, 1.85)]]
            return Polygon(*corners, color="#8EA4B6", stroke_width=1.5,
                           fill_color="#CFDBDE", fill_opacity=.58).set_z_index(-2)

        colors = (QUERY_BLUE, KEY_AMBER, "#316978")
        basis = np.eye(3)
        axes, guides = VGroup(), VGroup()
        for k, (e, color) in enumerate(zip(basis, colors)):
            axis = Arrow(project(-1.05*e), project(3.35*e), buff=0,
                         color=color, stroke_width=2.4, tip_length=.12)
            tag = math(f"x_{k+1}", 26, color).next_to(axis.get_end(), .8*e[2]*RIGHT +
                                                       (LEFT if k == 0 else DOWN if k == 1 else UP), buff=.08)
            axes.add(VGroup(axis, tag))
            guides.add(DashedLine(project(x[k]*e), project(x), color=color,
                                  stroke_width=1.5, dash_length=.08))
        point = Dot(project(x), radius=.095, color=QUERY_BLUE).set_z_index(4)
        row = VGroup(*(Rectangle(width=.66, height=.61, color=RULE_LINE, stroke_width=2)
                       for _ in range(7))).arrange(RIGHT, buff=.12).move_to((-2.9, .35, 0))
        index = math("i", 38, QUERY_BLUE).move_to(row[3])
        ring = Circle(radius=.43, color=QUERY_BLUE, stroke_width=2).move_to(index)

        cells, entries = VGroup(), VGroup()
        for k in range(3):
            box = RoundedRectangle(width=1.40, height=.74, corner_radius=.07,
                                   color=RULE_LINE, stroke_width=1.6,
                                   fill_color=CARD_BG, fill_opacity=1).move_to((3.95, .89-.86*k, 0))
            cells.add(box)
            entries.add(math(str(k+1)).move_to(box))
        lhs = math("x=").next_to(cells, LEFT, buff=.28)
        threads = VGroup(*(DashedLine(box.get_left(), point.get_center(), dash_length=.09,
                                      stroke_width=1.2, color=MUTED) for box in cells))
        begin(0)
        play(0, .27, FadeIn(row), FadeIn(index))
        play(0, .43, Create(ring))
        play(0, .73, ReplacementTransform(VGroup(row, index, ring), cells), FadeIn(entries), FadeIn(lhs))
        play(0, 1, Create(threads), FadeIn(point))
        begin(1)
        play(1, .18, FadeOut(threads))
        for k, color in enumerate(colors):
            play(1, .42+.27*k, Create(axes[k]), Create(guides[k]), entries[k].animate.set_color(color))

        begin(2)
        mean = math(r"\mu=(1+2+3)/3=2", 32).move_to((3.72, -1.72, 0))
        minus = VGroup(*(math("-2", 34, KEY_AMBER).next_to(box, RIGHT, buff=.17) for box in cells))
        ghost = Circle(radius=.12, color=QUERY_BLUE, stroke_width=2).move_to(point)
        play(2, .40, FadeOut(guides), FadeIn(mean), FadeIn(minus), Create(ghost))
        centered = math(r"x-\mu\mathbf1=", 34).next_to(cells, LEFT, buff=.18)
        play(2, .92, Transform(lhs, centered), FadeOut(minus),
             *(Transform(entry, math(str(int(value)), color=color).move_to(entry))
               for entry, value, color in zip(entries, c, colors)))

        begin(3)
        plane = always_redraw(plane_patch)
        plane_eq = math(r"x_1+x_2+x_3=0", 29, MUTED).move_to((-3, -2.16, 0))
        normal = Line(project(x), project(c), color=KEY_AMBER, stroke_width=2)
        dashed = DashedLine(project(x), project(c), color=KEY_AMBER, dash_length=.10)
        corner = VMobject(color=KEY_AMBER, stroke_width=2).set_points_as_corners(
            [project(c+.23*n), project(c+.23*(n-u)), project(c-.23*u)])
        play(3, .32, FadeIn(plane), FadeIn(plane_eq), axes.animate.set_opacity(.40))
        play(3, .78, Create(normal), point.animate.move_to(project(c)))
        play(3, 1, ReplacementTransform(normal, dashed), Create(corner))

        begin(4)
        ray = Line(origin, project(c), color=QUERY_BLUE, stroke_width=4)
        zero = Dot(origin, radius=.054, color=INK).set_z_index(4)
        sigma = math(r"\sigma=\sqrt{\frac{(-1)^2+0^2+1^2}{3}}=\sqrt{\frac23}", 36)
        sigma.move_to((3.68, -1.68, 0))
        play(4, .87, FadeIn(zero), Create(ray), Transform(mean, sigma))

        begin(5)
        normalized = math(r"z=\frac{x-\mu\mathbf1}{\sigma}\approx", 32).next_to(cells, LEFT, buff=.16)
        play(5, .43, Transform(lhs, normalized), Transform(ray, Line(origin, project(z),
             color=QUERY_BLUE, stroke_width=4)), point.animate.move_to(project(z)), FadeOut(corner))
        for k, value in enumerate(z):
            play(5, .58+.19*k, Transform(entries[k], math(f"{value:.2f}", color=colors[k]).move_to(cells[k])))

        begin(6)
        norm = math(r"\|z\|_2=\sqrt{3}", 52, QUERY_BLUE).move_to((3.67, .45, 0))
        cond = math(r"\sigma>0,\quad\varepsilon=0", 34, MUTED).next_to(norm, DOWN, buff=.38)
        play(6, .25, FadeOut(axes), FadeOut(dashed), FadeOut(ghost), FadeOut(mean),
             ReplacementTransform(VGroup(cells, entries, lhs), norm), FadeIn(cond), FadeOut(plane_eq))
        # The horizontal camera basis is parallel to z, so its radius stays fixed during rotation.
        play(6, .54, angle.animate.set_value(0))
        plane.clear_updaters()
        circle = Circle(radius=np.linalg.norm(z)*.96, color=QUERY_BLUE, stroke_width=3).move_to(origin)
        spokes = VGroup()
        for sample in (np.roll(x, 1), np.roll(x, 2)):
            p = project((sample-sample.mean())/sample.std())
            spokes.add(VGroup(Line(origin, p, color=MUTED, stroke_width=2),
                              Dot(p, radius=.07, color=MUTED)))
        play(6, 1, Create(circle), LaggedStart(*(Create(s) for s in spokes), lag_ratio=.35))

        begin(7)
        affine = math(r"\mathrm{LN}(x)=\gamma\odot z+\beta", 42, HEAD_PLUM).move_to(norm)
        identity = math(r"\gamma=\mathbf1,\quad\beta=\mathbf0", 34).move_to(cond)
        play(7, .46, Transform(norm, affine), Transform(cond, identity))
        ln = math(r"\mathrm{LN}", 52, HEAD_PLUM)
        frame = SurroundingRectangle(ln, buff=.25, color=HEAD_PLUM, stroke_width=3,
                                     fill_color=PAPER_BG, fill_opacity=1)
        block = VGroup(frame, ln)
        play(7, .93, ReplacementTransform(VGroup(circle, ray, zero, point, spokes, norm, cond), block),
             FadeOut(plane), FadeOut(example), FadeOut(rule))
        self.wait_until(scene_duration)
