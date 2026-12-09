"""Figure 4 pronoun reference and the maximum paths of Table 1."""
import json
from pathlib import Path

from manim import (
    AnimationGroup, Arrow, Circle, Create, CubicBezier, DOWN, Dot, FadeIn,
    FadeOut, LaggedStart, LEFT, Line, MathTex, Rectangle, RIGHT, SurroundingRectangle,
    Text, TransformFromCopy, UP, VGroup, linear, there_and_back,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER,
    MUTED, PAPER_BG, QUERY_BLUE, RULE_LINE, VALUE_GREEN,
)


class Scene01Hook(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_hook")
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
        # Leave a clean paper strip below the figure for the subtitle compositor.
        for line in grid:
            if line.get_top()[1] < -2.9:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.9:
                start = line.get_start()
                start[1] = -2.9
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 01 / FIG. 4", "跨词指代与路径长度")
        badge = make_paper_badge("Vaswani et al., 2017 · Fig. 4 & Table 1").shift(LEFT*.23 + UP*.10)

        words = "The Law will never be perfect , but its application should be just".split()
        top = VGroup(*(Text(w, font="Georgia", font_size=27, color=INK) for w in words))
        top.arrange(RIGHT, buff=.30).scale_to_fit_width(12.35)
        top.set_y(1.55)
        bottom = top.copy().shift(DOWN*1.70)
        rows = VGroup(top, bottom)
        # Start slightly wider in viewpoint, then move the figure under a fixed header.
        rows.save_state()
        rows.scale(.91).shift(LEFT*.20)
        colors = (QUERY_BLUE, KEY_AMBER, VALUE_GREEN, ACCENT_RED, HEAD_PLUM,
                  "#316978", "#89546D", "#627139")
        heads = VGroup(*(Rectangle(width=.34, height=.13, stroke_width=0,
                         fill_color=c, fill_opacity=1 if i == 4 else .36)
                         for i, c in enumerate(colors))).arrange(RIGHT, buff=.055)
        heads.move_to((-6.16, 2.57, 0), aligned_edge=LEFT)
        head_mark = Line(heads[4].get_corner(DOWN+LEFT), heads[4].get_corner(DOWN+RIGHT),
                         color=HEAD_PLUM, stroke_width=2).shift(DOWN*.07)
        begin(0)
        play(0, .78, FadeIn(badge), FadeIn(VGroup(heads, head_mark)),
             LaggedStart(*(FadeIn(VGroup(a, b), shift=RIGHT*.13)
                           for a, b in zip(top, bottom)), lag_ratio=.10))
        begin(1)
        play(1, .32, rows.animate.restore())

        def chord(i, j, color, width, opacity):
            a = top[i].get_bottom() + DOWN*.09
            b = bottom[j].get_top() + UP*.09
            return CubicBezier(a, a+DOWN*.63, b+UP*.63, b).set_stroke(color, width, opacity)

        main = chord(8, 1, HEAD_PLUM, 5.5, 1)
        context = VGroup(*(chord(8, j, HEAD_PLUM, 1.3, .19) for j in (0, 5, 7, 9)))
        play(1, .85, Create(main), FadeIn(context), top[8].animate.set_color(HEAD_PLUM),
             bottom[1].animate.set_color(HEAD_PLUM))
        begin(2)
        boxes = VGroup(*(SurroundingRectangle(w, buff=.095, color=MUTED, stroke_width=1.25)
                         for w in bottom[2:8]))
        play(2, .90, LaggedStart(*(Create(box) for box in boxes), lag_ratio=.58))
        begin(3)
        nodes = VGroup(*(Circle(radius=.105, color=MUTED, stroke_width=1.6,
                                fill_color=CARD_BG, fill_opacity=1).move_to((w.get_x(), -1.14, 0))
                         for w in bottom[1:9]))
        edges = VGroup(*(Arrow(a.get_right(), b.get_left(), buff=.026, color=MUTED,
                               stroke_width=1.65, max_tip_length_to_length_ratio=.20,
                               tip_length=.10) for a, b in zip(nodes, nodes[1:])))
        play(3, .30, boxes[4].animate.set_stroke(KEY_AMBER, 2.8), bottom[6].animate.set_color(KEY_AMBER))
        play(3, .92, LaggedStart(FadeIn(nodes[0]), *(TransformFromCopy(box, node)
             for box, node in zip(boxes, nodes[1:-1])), FadeIn(nodes[-1]), lag_ratio=.10),
             LaggedStart(*(Create(edge) for edge in edges), lag_ratio=.24))
        begin(4)
        for i, edge in enumerate(edges):
            opacity = 1 - .105*i
            pulse = edge.copy().set_color(ACCENT_RED if i < 2 else KEY_AMBER).set_opacity(opacity)
            spark = Dot(nodes[i].get_center(), radius=.077, color=KEY_AMBER).set_opacity(opacity)
            self.add(pulse, spark)
            play(4, (i+1)/7, spark.animate(rate_func=linear).move_to(nodes[i+1]))
            self.remove(pulse, spark)

        begin(5)
        center = (nodes[2].get_center()+nodes[5].get_center())/2
        dots = VGroup(*(Dot(center+RIGHT*x, radius=.033, color=MUTED) for x in (-.23, 0, .23)))
        mid = VGroup(*nodes[3:5], *edges[2:5])
        rule = Line(nodes[0].get_center()+DOWN*.46, nodes[-1].get_center()+DOWN*.46,
                    color=MUTED, stroke_width=1.2)
        ruler = VGroup(rule, *(Line(p+DOWN*.075, p+UP*.075, color=MUTED, stroke_width=1.4)
                               for p in (rule.get_start(), rule.get_end())))
        order = MathTex("O(n)", font_size=33, color=KEY_AMBER).next_to(rule, DOWN, buff=.16)
        play(5, .47, FadeOut(mid), FadeIn(dots, scale=.5), nodes[2].animate.shift(LEFT*.12),
             nodes[5].animate.shift(RIGHT*.12), edges[1].animate.stretch_to_fit_width(edges[1].width-.12, about_edge=LEFT),
             edges[5].animate.stretch_to_fit_width(edges[5].width-.12, about_edge=RIGHT))
        play(5, .87, Create(ruler), FadeIn(order))
        begin(6)
        constant = MathTex("O(1)", font_size=34, color=HEAD_PLUM)
        constant.move_to(main.point_from_proportion(.52)+DOWN*.37)
        parallel = VGroup(*(chord(i, j, QUERY_BLUE, 1.6, .25)
                            for i, j in ((0, 0), (2, 1), (4, 5), (7, 3), (9, 8), (10, 12), (12, 9))))
        play(6, .41, main.animate(rate_func=there_and_back).set_stroke(width=9),
             FadeIn(constant), FadeIn(parallel))
        chain = VGroup(*nodes[:3], *nodes[5:], *edges[:2], *edges[5:], dots, ruler, order)
        others = VGroup(*(w for i, w in enumerate(top) if i != 8),
                        *(w for i, w in enumerate(bottom) if i != 1))
        play(6, .94, FadeOut(chain), FadeOut(boxes), FadeOut(context), FadeOut(parallel),
             FadeOut(others), FadeOut(constant))
        self.wait_until(scene_duration)
