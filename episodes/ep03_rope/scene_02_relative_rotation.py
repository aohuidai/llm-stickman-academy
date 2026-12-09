"""The first RoPE coordinate pair, viewed in the query's rotating frame."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arc, Circle, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, LEFT, Line,
    MathTex, Polygon, ReplacementTransform, RIGHT, Rotate, Transform,
    TransformFromCopy, TransformMatchingTex, UP, VGroup,
)

from academy_ui.components import make_formula_card, make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE, RULE_LINE,
)


class Scene02RelativeRotation(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_relative_rotation")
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
        self.add_section_header("EP 03 / FIG. 1", "共同旋转")
        badge = make_paper_badge("Su et al., 2021 · Fig. 1").shift(LEFT*.27 + UP*.12)
        example = make_token_pill("示例", font_size=18).move_to((-5.76, 2.46, 0))
        center = np.array([-3.33, .67, 0])
        radius = 1.45
        circle = Circle(radius=radius, color=MUTED, stroke_width=2).move_to(center)
        axes = VGroup()
        for direction, tex in ((RIGHT, r"\mathrm{Re}"), (UP, r"\mathrm{Im}")):
            axis = Line(center-1.66*direction, center+1.66*direction, color=RULE_LINE, stroke_width=2)
            axes.add(axis, MathTex(tex, color=MUTED, font_size=24).next_to(axis, direction, buff=.08))

        # Both tips lie exactly on the unit circle. The wider outline frames the blue shaft.
        def pointer(color, hollow):
            w, h = (.059, .154) if hollow else (.033, .095)
            points = [(0,-w), (1.17,-w), (1.17,-h), (radius,0), (1.17,h), (1.17,w), (0,w)]
            return Polygon(*(center+x*RIGHT+y*UP for x,y in points), color=color,
                           stroke_width=2.4 if hollow else 1, fill_opacity=0 if hollow else 1)

        q, k = pointer(QUERY_BLUE, False), pointer(KEY_AMBER, True)
        words = VGroup(make_token_pill("Transformer", QUERY_BLUE),
                       make_token_pill("Enhanced", KEY_AMBER)).arrange(RIGHT, buff=.30).move_to((3.3,2.30,0))
        initial = make_formula_card([r"q^{(0)}", "=", r"k^{(0)}", "=", r"(1,0)^T"],
                                    {0: QUERY_BLUE, 2: KEY_AMBER}).move_to((3.3,.57,0))
        begin(0)
        play(0, .28, FadeIn(axes), Create(circle), FadeIn(example), FadeIn(badge))
        play(0, .53, FadeIn(q), FadeIn(words[0]))
        play(0, .88, FadeIn(k), FadeIn(words[1]), FadeIn(initial))

        # Integer ticks stay fixed as the two colored position markers travel together.
        ticks = [np.array([-5.45 + i*.80, -2.04, 0]) for i in range(5)]
        ruler = VGroup(Line(ticks[0], ticks[-1], color=MUTED, stroke_width=1.5))
        for i, p in enumerate(ticks, 1):
            ruler.add(Line(p-.06*UP, p+.06*UP, color=MUTED),
                      MathTex(str(i), color=MUTED, font_size=23).move_to(p-.25*UP))
        markers = VGroup(Dot(ticks[1], radius=.09, color=QUERY_BLUE),
                         Dot(ticks[0], radius=.09, color=KEY_AMBER))
        matrix = make_formula_card([r"R_p", "=", r"\begin{pmatrix}\cos p&-\sin p\\\sin p&\cos p\end{pmatrix}"],
                                   {0: HEAD_PLUM}, font_size=37).move_to(initial)
        begin(1)
        play(1,.31, ReplacementTransform(initial,matrix), FadeIn(ruler), FadeIn(markers))
        play(1,.71, Rotate(q,2,about_point=center), Rotate(k,1,about_point=center))
        q_dir = np.cos(2)*RIGHT + np.sin(2)*UP
        k_dir = np.cos(1)*RIGHT + np.sin(1)*UP
        foot = center + radius*np.cos(1)*q_dir
        projection = VGroup(
            DashedLine(center+radius*k_dir, foot, dash_length=.075, color=MUTED, stroke_width=2),
            Dot(foot, radius=.063, color=HEAD_PLUM),
            Arc(radius=.46, start_angle=2, angle=-1, arc_center=center, color=HEAD_PLUM),
        )
        score = MathTex(r"\cos(1)\approx0.54", color=HEAD_PLUM, font_size=37).move_to((.63,-2.07,0))
        play(1,.96, Create(projection), FadeIn(score))
        moving = VGroup(q,k,projection)
        ghost = moving.copy().set_stroke(opacity=.22).set_fill(opacity=0)
        pair = MathTex(r"(m,n)=(2,1)", color=INK,font_size=32).move_to((3.3,1.37,0))
        shifted = MathTex(r"(m,n)=(5,4)",color=INK,font_size=32).move_to(pair)

        def result(m,n,y):
            return MathTex(rf"s^{{(0)}}({m},{n})",r"{}\approx 0.54",font_size=38,
                           color=INK).move_to((3.3,y,0))

        first, second = result(2,1,.48), result(5,4,-.38)
        begin(2)
        self.add(ghost)
        play(2,.23, FadeOut(matrix), FadeIn(pair), TransformFromCopy(score,first))
        play(2,.72, Rotate(moving,3,about_point=center), markers.animate.shift(2.4*RIGHT),
             Transform(pair,shifted))
        play(2,.93, TransformFromCopy(first,second))

        def equation(*parts):
            return MathTex(*parts,font_size=40,color=INK).move_to((3.3,.43,0))

        product = equation(r"(R_m q)^T",r"(R_n k)")
        expanded = equation(r"q^T",r"R_m^T R_n","k")
        relative = equation(r"q^T",r"R_{n-m}","k")
        expanded[1].set_color(HEAD_PLUM)
        relative[1].set_color(HEAD_PLUM)
        delta = MathTex("n-m=-1",font_size=37,color=HEAD_PLUM).move_to(score)
        begin(3)
        play(3,.12, FadeOut(ghost), FadeOut(first), FadeOut(second))
        play(3,.49, Rotate(moving,-5,about_point=center), FadeIn(product))
        arrow_arc = Arc(radius=.53,start_angle=0,angle=-1,arc_center=center,
                        color=HEAD_PLUM).add_tip(tip_length=.105,tip_width=.095)
        play(3,.66, ReplacementTransform(projection[2],arrow_arc),
             TransformMatchingTex(product,expanded), ReplacementTransform(score,delta))
        play(3,.85, TransformMatchingTex(expanded,relative))
        original = MathTex(r"(m,n)=(2,1)",font_size=32,color=INK).move_to(pair)
        play(3,.98, Transform(pair,original), markers.animate.shift(2.4*LEFT))
        self.wait_until(scene_duration)
