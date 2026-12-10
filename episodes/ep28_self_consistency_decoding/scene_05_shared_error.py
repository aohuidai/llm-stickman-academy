"""Show how two distinct arithmetic paths inherit one scope error."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Brace, Circle, Create, CubicBezier, DashedLine, Dot, DOWN, FadeIn, FadeOut,
    LaggedStart, LEFT, Line, MathTex, Polygon, Rectangle, ReplacementTransform,
    RIGHT, RoundedRectangle, SurroundingRectangle, Text, Transform,
    TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def p(x, y):
    return np.array([x, y, 0.])


def label(s, size=24, color=INK):
    return Text(s, font=SANS_FONT, font_size=size, color=color)


def math(s, size=40, color=INK):
    return MathTex(s, font_size=size, color=color)


class Scene05SharedError(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timing = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timing["scenes"] if s["scene_id"] == "scene_05_shared_error")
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
        self.add_section_header("EP 28", "共同误读")
        badge = make_paper_badge("Wang et al. (2022) · Fig. 2").shift(LEFT*.25 + UP*.10)
        red, green, blue = ACCENT_RED, VALUE_GREEN, QUERY_BLUE

        pencil = Polygon(p(-.04, 0), p(.04, 0), p(.04, .49), p(0, .59), p(-.04, .49),
                         color=KEY_AMBER, stroke_width=1, fill_opacity=.55)
        pack = VGroup(*(pencil.copy() for _ in range(8))).arrange(RIGHT, buff=.016)
        sleeve = Rectangle(width=pack.width+.08, height=.28, color=MUTED, stroke_width=1.5,
                           fill_color=CARD_BG, fill_opacity=1).align_to(pack, DOWN)
        box = VGroup(pack, sleeve)
        boxes = VGroup(*(box.copy() for _ in range(3))).arrange(RIGHT, buff=.17)
        loose = VGroup(*(pencil.copy() for _ in range(5))).arrange(RIGHT, buff=.027)
        drawing = VGroup(boxes, math("-"), loose).arrange(RIGHT, buff=.22)
        drawing.move_to(p(-6.18, 1.05), aligned_edge=LEFT)
        example = label("示例", 23, MUTED).next_to(boxes, UP, buff=.28).align_to(boxes, LEFT)
        total = Brace(loose, DOWN, buff=.08, color=MUTED)
        five = math("5", 30).next_to(total, DOWN, buff=.07)
        source = VGroup(total, five)
        copies = VGroup()
        for crate in boxes:
            brace = Brace(crate, DOWN, buff=.08, color=red)
            copies.add(VGroup(brace, math("-5", 30, red).next_to(brace, DOWN, buff=.07)))
        old = VGroup(*(Dot(radius=.095, color=c) for c in (red, green, green, red, green)))
        old.arrange(RIGHT, buff=.28).move_to(p(3, .4))
        self.add(badge, example, drawing, old)
        begin(0)
        play(0, .42, FadeOut(old), Create(total), FadeIn(five))
        play(0, .93, LaggedStart(*(TransformFromCopy(source, obj) for obj in copies), lag_ratio=.28))

        rows = [
            MathTex("3", "(8", "-5", ")", color=INK),
            MathTex(r"3\times8", "-", r"3\times5", color=INK),
        ]
        boxes_red = VGroup()
        for row, y in zip(rows, (1.12, -.68)):
            row.move_to(p(1.4, y))
            boxes_red.add(SurroundingRectangle(row[2], buff=.08, color=red, stroke_width=2))
        begin(1)
        play(1, .63, LaggedStart(*(TransformFromCopy(copies, row) for row in rows), lag_ratio=.4))
        play(1, .94, *(Create(r) for r in boxes_red))

        nines = [math("9", 47, red).move_to(row) for row in rows]
        winner = math("9", 42, red).move_to(p(4.72, .22))
        slot = RoundedRectangle(width=1.16, height=.81, corner_radius=.12, color=red,
                                stroke_width=2).move_to(winner)
        routes = VGroup(*(CubicBezier(n.get_right()+RIGHT*.12, n.get_right()+RIGHT*1.35,
                                      slot.get_left()-RIGHT*.85, slot.get_left(),
                                      color=red, stroke_width=3) for n in nines))
        begin(2)
        play(2, .49, FadeOut(copies), FadeOut(boxes_red),
             *(ReplacementTransform(row, n) for row, n in zip(rows, nines)))
        play(2, .93, *(Create(route) for route in routes), Create(slot), FadeIn(winner))

        # Replay A, D, B, C, A. Each bar uses the current number of draws as denominator.
        begin(3)
        keys = [winner, math("19", 42, green).move_to(p(1.55, -.90))]
        play(3, .15, FadeOut(VGroup(routes, *nines, slot)), winner.animate.move_to(p(1.55, .90)),
             FadeIn(keys[1]))
        base_x, unit = 2.05, 2.53
        ys = [.90, -.90]
        tracks = VGroup(*(Line(p(base_x, y), p(base_x+unit, y), color=RULE_LINE,
                               stroke_width=4) for y in ys))
        self.add(tracks)
        fractions, bars = VGroup(), VGroup()
        dots = VGroup()
        expr = None
        counts = [0, 0]
        for i, (tex, bucket) in enumerate(zip(
                [r"3(8-5)", r"3\times8-3\times5", r"3\times8-5", "8+8+(8-5)", "3(8-5)"],
                [0, 0, 1, 1, 0])):
            counts[bucket] += 1
            color = [red, green][bucket]
            term = math(tex, 35, color).move_to(p(-3.9, -.59))
            dot = Dot(p(-5.0+i*.55, -1.47), radius=.10, color=color)
            new_bars, new_text = VGroup(), VGroup()
            for count, y, c in zip(counts, ys, [red, green]):
                end = p(base_x + unit*count/(i+1), y)
                new_bars.add(Line(p(base_x-.001, y), end, color=c, stroke_width=10))
                new_text.add(math(f"{count}/{i+1}", 32, c).move_to(p(5.25, y)))
            change = ([Transform(bars, new_bars), Transform(fractions, new_text)] if i else
                      [FadeIn(new_bars), FadeIn(new_text)])
            play(3, .29+i*.145, Transform(expr, term) if i else FadeIn(term),
                 TransformFromCopy(term, dot), *change)
            if i == 0:
                bars, fractions, expr = new_bars, new_text, term
            dots.add(dot)
        ring = Circle(.34, color=red, stroke_width=2.5).move_to(winner)
        play(3, .99, Create(ring))

        def coord(paths, acc):
            return p(.16 + (paths-1)*5.86/39, -1.68 + (acc-45)*3.56/35)

        axes = VGroup(Line(coord(1,45), coord(40,45), color=MUTED, stroke_width=2),
                      Line(coord(1,45), coord(1,80), color=MUTED, stroke_width=2))
        samples = [1, 5, 10, 20, 40]
        for x in samples:
            at = coord(x,45)
            axes.add(Line(at, at+DOWN*.08, color=MUTED),
                     math(str(x), 24, MUTED).next_to(at, DOWN, buff=.13))
        for y in [45, 55, 65, 75, 80]:
            at = coord(1,y)
            axes.add(math(str(y), 23, MUTED).next_to(at, LEFT, buff=.12))
            if y != 45:
                axes.add(Line(at, coord(40,y), color=RULE_LINE, stroke_width=1))
        axes.add(label("采样条数", 20).move_to(p(3.05, -2.28)),
                 label("Accuracy (%)", 20, MUTED).move_to(p(.76, 2.14)),
                 label("LaMDA-137B · MultiArith", 30).move_to(p(3.16, 2.73)))
        begin(4)
        play(4, .29, FadeOut(VGroup(*keys, expr, ring, bars, fractions, tracks)))
        play(4, .92, Create(axes))
        points = [coord(x,y) for x,y in zip(samples, [48.5,63.1,69.6,73.2,76.0])]
        markers = VGroup(*(Dot(at, radius=.075, color=blue) for at in points))
        baseline = Line(coord(1,51.8), coord(40,51.8), color=KEY_AMBER, stroke_width=2.5)
        base_label = VGroup(label("贪心", 20, KEY_AMBER), math(r"51.8\%", 25, KEY_AMBER))
        base_label.arrange(RIGHT, buff=.12).next_to(baseline, UP, buff=.08).align_to(baseline, RIGHT)
        begin(5)
        play(5, .45, FadeIn(markers[0], scale=2))
        play(5, .92, Create(baseline), FadeIn(base_label))
        segments = VGroup()
        begin(6)
        for i in range(1, len(points)):
            segment = Line(points[i-1], points[i], color=blue, stroke_width=3.5)
            segments.add(segment)
            play(6, .16*i, Create(segment), FadeIn(markers[i]))
        guide = DashedLine(points[-1], coord(1,76), color=blue, stroke_width=1.3)
        estimate = math(r"\approx76\%", 28, blue).next_to(points[-1], UP+LEFT, buff=.08)
        play(6, .94, Create(guide), FadeIn(estimate))
        chart = VGroup(axes, segments, markers, baseline, base_label, guide, estimate)
        begin(7)
        play(7, .23, chart.animate.scale(.61).move_to(p(4.15,.30)), FadeOut(dots))
        topics = VGroup(label("算术"), label("常识")).arrange(RIGHT, buff=.34)
        topics.next_to(chart, DOWN, buff=.20)
        fork = five.get_bottom()+DOWN*.07
        shared = math("9", 44, red).move_to(p(-4.28,-1.62))
        end = shared.get_top()+UP*.08
        paths = VGroup(*(CubicBezier(fork, fork+offset, end+offset, end,
                                     color=red, stroke_width=2.4)
                         for offset in (p(-2.9,.05), p(.70,-.60))))
        play(7, .51, Create(paths[0]), FadeIn(shared), FadeIn(topics[0]))
        play(7, .70, Create(paths[1]), FadeIn(topics[1]))
        retraced = VGroup(*(path.copy().reverse_points().set_stroke(KEY_AMBER, 4) for path in paths))
        question = math("?", 43, red).next_to(five, RIGHT, buff=.13)
        play(7, .90, LaggedStart(*(Create(path) for path in retraced), lag_ratio=.22))
        play(7, 1., FadeIn(question), total.animate.set_color(red))
        self.wait_until(scene_duration)
