"""Extract one terminal value per sampled arithmetic path."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Brace, Circle, Create, CubicBezier, Dot, DOWN, FadeIn, FadeOut, Indicate,
    LaggedStart, LEFT, Line, MathTex, MoveAlongPath, Polygon, Rectangle, RIGHT,
    RoundedRectangle, SurroundingRectangle, Text, Transform, UP, VGroup,
    VMobject, Write,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def point(x, y):
    return np.array([x, y, 0.])


def math(tex, size=40, color=INK):
    return MathTex(tex, font_size=size, color=color)


class Scene03AnswerBuckets(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        data = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in data["scenes"] if s["scene_id"] == "scene_03_answer_buckets")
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
        self.add_section_header("EP 28", "按末值归桶")
        badge = make_paper_badge("Wang et al. (2022)").shift(LEFT*.24 + UP*.13)
        example = Text("示例", font=SANS_FONT, font_size=24, color=MUTED)
        # Three boxes of eight pencils, with a single deduction outside the boxes.
        pencil = Polygon(point(-.04, 0), point(.04, 0), point(.04, .22),
                         point(0, .30), point(-.04, .22), color=KEY_AMBER,
                         stroke_width=1, fill_opacity=.45)
        box = VGroup(*[pencil.copy() for _ in range(8)]).arrange(RIGHT, buff=.018)
        sleeve = Rectangle(width=box.width+.05, height=.17, color=MUTED,
                           fill_color=CARD_BG, fill_opacity=1, stroke_width=1.2)
        sleeve.align_to(box, DOWN)
        crate = VGroup(box, sleeve)
        problem = VGroup(example, *[crate.copy() for _ in range(3)], math("-5", 33))
        problem.arrange(RIGHT, buff=.14).move_to(point(-6.32, 2.69), aligned_edge=LEFT)
        greedy = VGroup(Circle(.23, color=KEY_AMBER, stroke_width=2),
                        math("9", 27, KEY_AMBER)).move_to(point(6.04, 2.70))
        greedy_label = Text("贪心", font=SANS_FONT, font_size=19, color=MUTED)
        greedy_label.next_to(greedy, LEFT, buff=.16)
        self.add(problem, greedy, greedy_label, badge)

        ys = (1.65, .15, -1.35)
        colors = (ACCENT_RED, VALUE_GREEN, VALUE_GREEN)
        root, prefix = point(-6.17, .15), point(-5.34, .88)
        leaves = [point(-4.02, y) for y in ys]
        tree = VGroup()
        for a, b in [(root, prefix), (prefix, leaves[0]), (prefix, leaves[1]), (root, leaves[2])]:
            tree.add(Line(a, b, color=MUTED, stroke_width=2))
        tree.add(Dot(root, .085, color=INK), Dot(prefix, .072, color=MUTED),
                 math("3", 28).next_to(prefix, UP, buff=.12))
        for i, leaf in enumerate(leaves):
            tree.add(Dot(leaf, .066, color=HEAD_PLUM),
                     math(f"i={i+1}", 27, HEAD_PLUM).next_to(leaf, RIGHT, buff=.1))
        tree.save_state()
        tree.stretch(1.42, 0, about_point=root)
        self.add(tree)

        terms, answers, frames = [], [], []
        for y, parts, value, color in zip(ys, [
            ["3", "(8-5)", "="], [r"3\times8", "-5", "="],
            ["8+8", "+", "(8-5)", "="]], ["9", "19", "19"], colors):
            row = VGroup(*(math(t) for t in parts)).arrange(RIGHT, buff=.09)
            row.move_to(point(.50, y), aligned_edge=RIGHT)
            answer = math(value, 41, color).move_to(point(1.01, y))
            frame = RoundedRectangle(width=.77, height=.59, corner_radius=.10,
                                     color=color, stroke_width=2, fill_color=PAPER_BG,
                                     fill_opacity=1).move_to(answer).set_z_index(2)
            answer.set_z_index(3)
            terms.append(row)
            answers.append(answer)
            frames.append(frame)

        def bucket(y, value, color):
            # Open on the left for the incoming terminal values.
            outline = VMobject().set_points_as_corners([
                point(2.55, y+.40), point(5.29, y+.40),
                point(5.29, y-.40), point(2.55, y-.40)])
            outline.set_stroke(color, 2.5)
            key = math(value, 30, color).next_to(outline, UP, buff=.09).align_to(outline, LEFT)
            return VGroup(outline, key)

        red = bucket(1.45, "9", ACCENT_RED)
        green = bucket(-.55, "19", VALUE_GREEN)
        landings = [point(3.43, 1.45), point(3.43, -.55), point(4.49, -.55)]
        copies, routes, trails = [], [], []
        for i, end in enumerate(landings):
            token = VGroup(frames[i].copy(), answers[i].copy())
            start = token.get_center()
            # Pass through the open side before reaching each slot.
            curve = CubicBezier(start, start+RIGHT*.95, end-1.65*RIGHT, end)
            trail = curve.copy().set_stroke(colors[i], 2, .52).set_z_index(-1)
            copies.append(token)
            routes.append(curve)
            trails.append(trail)

        begin(0)
        play(0, .43, tree.animate.restore(), FadeIn(VGroup(*terms, *answers)))
        play(0, 1, LaggedStart(*(Create(frame) for frame in frames), lag_ratio=.55))

        begin(1)
        product = terms[1][0]
        reduced = math("24").move_to(product, aligned_edge=RIGHT)
        play(1, .52, Transform(product, reduced))
        self.add(copies[1])
        def segment(path, a, b):
            return path.copy().pointwise_become_partial(path, a, b)

        first_half = segment(trails[1], 0, .55)
        play(1, 1, Create(first_half), MoveAlongPath(copies[1], segment(routes[1], 0, .55)))
        begin(2)
        brace = Brace(product, DOWN, buff=.07, color=MUTED)
        play(2, .42, Create(brace), Create(green))
        play(2, 1, Create(segment_tail := segment(trails[1], .55, 1)),
             MoveAlongPath(copies[1], segment(routes[1], .55, 1)))
        self.remove(first_half, segment_tail)
        self.add(trails[1])

        begin(3)
        lower = terms[2]
        braces = VGroup(*(Brace(lower[j], DOWN, buff=.07, color=MUTED) for j in (0, 2)))
        play(3, .35, Create(braces))
        reduced = VGroup(*(math(t) for t in ("16", "+", "3", "="))).arrange(RIGHT, buff=.09)
        reduced.move_to(lower, aligned_edge=RIGHT)
        play(3, .77, FadeOut(braces), Transform(lower, reduced))
        play(3, 1, Indicate(frames[2], color=VALUE_GREEN, scale_factor=1.12))

        begin(4)
        self.add(copies[2])
        play(4, 1, Create(trails[2]), MoveAlongPath(copies[2], routes[2]))
        begin(5)
        scope = Brace(terms[0][1], DOWN, buff=.05, color=ACCENT_RED)
        link = CubicBezier(scope.get_tip(), scope.get_tip()+DOWN*.28,
                           frames[0].get_bottom()+DOWN*.38, frames[0].get_bottom())
        link.set_stroke(ACCENT_RED, 1.5, .65)
        play(5, .37, Create(scope), Create(link), Create(red))
        self.add(copies[0])
        play(5, 1, Create(trails[0]), MoveAlongPath(copies[0], routes[0]))

        begin(6)
        votes = [Dot(p, .135, color=c).set_z_index(3) for p, c in zip(landings, colors)]
        play(6, .76, LaggedStart(*(Transform(t, v) for t, v in zip(copies, votes)), lag_ratio=.22))
        begin(7)
        count = math(r"N(a)=\sum_{i=1}^{m}\mathbf{1}[a_i=a]", 33)
        freq = math(r"\hat p(a)=\frac{N(a)}{m}", 33)
        band = VGroup(count, freq).arrange(RIGHT, buff=.72)
        band.scale_to_fit_height(.55).move_to(point(-2.55, -2.34))
        play(7, .49, Write(count), FadeOut(link),
             *(Transform(trail, Line(p-.21*RIGHT, p, stroke_width=2, color=c))
               for trail, p, c in zip(trails, landings, colors)))
        ratios = VGroup(*(math(tex, 38, color).next_to(slot[0], RIGHT, buff=.31)
                          for tex, color, slot in [(r"\frac{1}{3}", ACCENT_RED, red),
                                                   (r"\frac{2}{3}", VALUE_GREEN, green)]))
        play(7, 1, Write(freq), FadeIn(ratios))
        self.wait_until(scene_duration)
