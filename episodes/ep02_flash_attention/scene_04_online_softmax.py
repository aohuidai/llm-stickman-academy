"""Recover the bridge row output from two locally normalized tiles."""
import json
from pathlib import Path

from manim import (
    Brace, Create, DashedVMobject, Dot, DOWN, Ellipse, FadeIn, FadeOut,
    GrowFromEdge, LEFT, Line, MathTex, Rectangle, ReplacementTransform,
    RIGHT, SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene04OnlineSoftmax(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_online_softmax")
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

        self.add_section_header("EP 02 / ALG. 1", "让两块分数共用一个最大值")
        badge = make_paper_badge("Dao et al., 2022 · Alg. 1").shift(LEFT * .2 + UP * .08)

        def math(expr, color=INK, size=36):
            return MathTex(expr, font_size=size, color=color)

        def label(word, color=MUTED):
            return Text(word, font=SANS_FONT, font_size=23, color=color)

        state = VGroup(label("桥", QUERY_BLUE), math(r"m=\ln 2", ACCENT_RED),
                       math(r"\ell=1.50", VALUE_GREEN), math(r"o=4/3", HEAD_PLUM))
        state.arrange(DOWN, buff=.30).move_to((-5.18, .35, 0))
        card = SurroundingRectangle(state, buff=.29, color=RULE_LINE, stroke_width=2,
                                    fill_color=CARD_BG, fill_opacity=1)
        frame = DashedVMobject(Rectangle(width=4.40, height=3.96, color=MUTED,
                                         stroke_width=1.3), num_dashes=60).move_to((-1.55, .50, 0))
        derivation = label("推导").next_to(frame, UP, buff=.09).align_to(frame, LEFT)

        def bars(center, values, names, color):
            result = VGroup()
            for dx, value, name in zip((-.69, .69), values, names):
                rect = Rectangle(width=1.03, height=2.40 * value, color=color,
                                 stroke_width=1.6, fill_color=color, fill_opacity=.26)
                rect.move_to((center + dx, -1.25, 0), aligned_edge=DOWN)
                result.add(VGroup(rect, math(name, color).move_to(rect)))
            return result

        old_x, new_x = -1.55, 3.40
        old = bars(old_x, (.5, 1), ("1/2", "1"), QUERY_BLUE)
        new = bars(new_x, (1, .25), ("1", "1/4"), KEY_AMBER)
        reduced = bars(old_x, (.25, .5), ("1/4", "1/2"), QUERY_BLUE)

        def rail(x):
            return Line((x-1.51, -1.25, 0), (x+1.51, -1.25, 0), color=MUTED, stroke_width=2)

        left_rail, right_rail = rail(old_x), rail(new_x)
        old_max = math(r"m=\ln 2").move_to((old_x, 1.92, 0))
        new_max = math(r"\tilde m=\ln 4").move_to((new_x, 1.92, 0))

        def ring(obj):
            return Ellipse(width=obj.width+.49, height=obj.height+.28,
                           color=ACCENT_RED, stroke_width=2).move_to(obj)

        def sum_label(x, expr):
            return math(expr, VALUE_GREEN).move_to((x, -2.04, 0))

        old_sum = sum_label(old_x, r"\ell=1.50")
        new_sum = sum_label(new_x, r"\tilde\ell=1.25")
        brackets = VGroup(*(Brace(r, DOWN, buff=.24, color=MUTED)
                            for r in (left_rail, right_rail)))
        focus = ring(old_max)
        self.add(card, state, badge)
        begin(0)
        play(0, .25, Create(frame), FadeIn(derivation), Create(left_rail),
             TransformFromCopy(state[1], old_max))
        play(0, .66, *(GrowFromEdge(pair[0], DOWN) for pair in old),
             *(FadeIn(pair[1]) for pair in old))
        play(0, .93, FadeIn(old_sum), Create(focus))

        begin(1)
        play(1, .37, Create(right_rail), FadeIn(new_max),
             *(GrowFromEdge(pair[0], DOWN) for pair in new),
             *(FadeIn(pair[1]) for pair in new))
        play(1, .62, Create(brackets), FadeIn(new_sum))
        play(1, .92, Transform(focus, ring(new_max)))

        begin(2)
        common = math(r"m'=\max(m,\tilde m)=\ln 4", ACCENT_RED).move_to((new_x, 1.92, 0))
        play(2, .29, FadeOut(focus), ReplacementTransform(new_max, common),
             FadeOut(old_sum), FadeOut(new_sum), FadeOut(brackets))
        half = math(r"e^{m-m'}=1/2", QUERY_BLUE).move_to(old_max)
        unity = math(r"e^{\tilde m-m'}=1", KEY_AMBER, 30).next_to(common, DOWN, buff=.13)
        play(2, .68, ReplacementTransform(old_max, half), Transform(old, reduced), FadeIn(unity))
        recurrence = math(r"\ell'=e^{m-m'}\ell+e^{\tilde m-m'}\tilde\ell"
                          r"=0.75+1.25=2.00", VALUE_GREEN).move_to((-.75, -2.04, 0))
        play(2, .96, FadeIn(recurrence))

        begin(3)
        restored = math(r"\frac43\cdot\frac32\cdot\frac12=1", QUERY_BLUE, 42).move_to((old_x, .32, 0))
        values = VGroup(*(math(s, VALUE_GREEN, 32).move_to((p.get_x(), -.0, 0))
                          for s, p in zip((r"v_3=3", r"v_4=0"), new)))
        values.set_y(-1.59)
        play(3, .13, FadeOut(old), FadeOut(left_rail), FadeOut(half), FadeOut(recurrence))
        play(3, .36, TransformFromCopy(state, restored), FadeIn(values))
        contribution = math(r"1\cdot 3+\tfrac14\cdot 0=3", KEY_AMBER, 39).move_to((new_x, .32, 0))
        play(3, .56, ReplacementTransform(VGroup(new, values), contribution),
             FadeOut(right_rail), FadeOut(unity))
        online = math(r"(1+3)/2=2", HEAD_PLUM).move_to((-3.40, -2.08, 0))
        baseline = math(r"16/8=2", HEAD_PLUM).move_to((2.02, -2.08, 0))
        play(3, .74, TransformFromCopy(VGroup(restored, contribution), online))
        axis = Line((-.92, -2.08, 0), (.68, -2.08, 0), color=MUTED)
        target = axis.get_center()
        tick = Line(target+DOWN*.12, target+UP*.12, color=MUTED)
        dots = [Dot(p, radius=.078, color=HEAD_PLUM) for p in (axis.get_start(), axis.get_end())]
        play(3, .87, FadeIn(baseline), Create(axis), Create(tick), *(FadeIn(dot) for dot in dots))
        play(3, 1, *(dot.animate.move_to(target) for dot in dots))
        self.wait_until(scene_duration)
