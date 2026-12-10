"""How two distinct activations round to the same symmetric INT8 code."""
import json
from pathlib import Path

from manim import (
    Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, LaggedStart, LEFT,
    Line, Rectangle, ReplacementTransform, RIGHT, Transform, TransformFromCopy,
    UP, VGroup,
)
import numpy as np

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, INK, KEY_AMBER, QUERY_BLUE, RULE_LINE, HEAD_PLUM,
)
from episodes.ep34_smoothquant_int8.diagram import X, W, RAW, frame, grid, label, math_at


class Scene02Int8Grid(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timing = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timing["scenes"] if s["scene_id"] == "scene_02_int8_grid")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            b = beats[i]
            self.play_timed(b["start"] + fraction * (b["end"] - b["start"]), *animations)

        paper = self.add_paper_backdrop(show_grid=True)
        for line in paper:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 34 / INT8", "同码舍入")
        badge = make_paper_badge("Xiao et al., 2022 · SmoothQuant · Eq. (1)").shift(LEFT*.22 + UP*.12)
        self.add_to_stage(badge, label("示例", -5.91, 2.58))

        matrix = grid(X, -3.2, .48).scale(1.40)
        row = matrix[:3]
        rest = matrix[3:]
        floating = row.copy().set_y(.48)
        peak = frame(row[1])
        title = math_at("X", -3.2, 2.08, 40, QUERY_BLUE)
        formula = math_at(r"\Delta=\frac{\max_{i,j}|X_{ij}|}{127}", 0, -1.86, 37)
        left, right, y = .66, 5.75, .43
        axis = Line([left,y,0], [right,y,0], color=INK)
        def tick(x, h):
            return Line([x,y-h,0], [x,y+h,0], color=INK, stroke_width=1.4)

        def endpoints(a, b, height, color):
            return VGroup(math_at(a,left,height,31,color), math_at(b,right,height,31,color))

        values = endpoints("0", "81", .85, INK)
        codes = endpoints("0", "127", .02, QUERY_BLUE)
        axis_title = label("原值", 3.2, 1.92)
        self.add_to_stage(row, rest, title, formula)
        begin(0)
        play(0, .39, Create(peak))
        play(0, .90, FadeOut(rest), FadeOut(peak), Transform(row, floating.copy()),
             Transform(title, math_at("X_{1,:}", -3.2, 1.65, 39, QUERY_BLUE)),
             Create(axis), FadeIn(values), FadeIn(axis_title))

        def bracket(x1, x2):
            points = [[x1,1.12,0], [x1,1.25,0], [x2,1.25,0], [x2,1.12,0]]
            return VGroup(*(Line(a,b,color=HEAD_PLUM,stroke_width=2)
                            for a,b in zip(points,points[1:])))

        ticks = VGroup(*(tick(x,.12) for x in np.linspace(left,right,128)))
        span = bracket(left,right)
        code_label = label("整数码", 3.2, .02)
        begin(1)
        play(1, .88, LaggedStart(*(Create(t) for t in ticks),lag_ratio=.012),
             FadeIn(codes), FadeIn(code_label), Create(span))
        begin(2)
        play(2, .85, Transform(span,bracket(left,left+(right-left)/127)),
             Transform(formula, math_at(r"\Delta=\frac{81}{127}\approx0.64",0,-1.86,40)))

        # Keep the origin of the full axis fixed as one interval expands.
        step = (right-left)/2
        delta = RAW["delta_X"]
        local_ticks = VGroup(*(tick(left+i*step,.15) for i in range(3)))
        centers = VGroup(*(math_at(tex,left+i*step,-.03,32)
                           for i,tex in enumerate(("0",r"\Delta",r"2\Delta"))))
        local_axis = Line([left-.23,y,0],[right+.23,y,0],color=INK)
        begin(3)
        play(3,.88, Transform(axis,local_axis), ReplacementTransform(ticks,local_ticks),
             FadeOut(values), FadeOut(code_label), ReplacementTransform(codes,centers),
             Transform(span,bracket(left,left+step)), Transform(axis_title,label("零点局部",3.2,1.92)))

        dots, notes = VGroup(), VGroup()
        begin(4)
        for j, (cell, dx, height) in enumerate(((0,-.42,1.14),(2,.44,1.63))):
            value = X[0,cell]
            x = left + step*value/delta
            dot = Dot([x,y,0], radius=.071, color=QUERY_BLUE).set_z_index(2)
            number = math_at(f"{value:g}",x+dx,height,30,QUERY_BLUE)
            leader = Line(dot.get_top(),number.get_bottom()+DOWN*.04,color=QUERY_BLUE,stroke_width=1.6)
            animations = [TransformFromCopy(row[cell][1],number), Create(leader),FadeIn(dot)]
            if j == 0:
                animations.append(FadeOut(span))
            play(4, .44+.45*j, *animations)
            dots.add(dot)
            notes.add(number,leader)
        mid = left+.5*step
        boundary = DashedLine([mid,-.30,0],[mid,1.06,0],dash_length=.08,
                              color=ACCENT_RED,stroke_opacity=.72)
        half = math_at(r"\Delta/2=81/254",mid,-.65,27,ACCENT_RED)
        begin(5)
        play(5,.75, Create(boundary), FadeIn(half))
        integer = grid(RAW["QX"][0],-3.2,.48).scale(1.40)
        begin(6)
        play(6,.88, FadeOut(notes), *(dot.animate.move_to(axis.point_from_proportion(
            (left-axis.get_start()[0])/axis.get_length())) for dot in dots),
             Transform(row,integer),Transform(title,math_at(r"\bar X_{1,:}",-3.2,1.65,39,QUERY_BLUE)))
        begin(7)
        play(7,.32, Transform(row,floating), Transform(title,math_at("X",-3.2,2.08,40,QUERY_BLUE)),
             FadeOut(VGroup(dots, boundary, half, centers, local_ticks, axis_title, formula)))
        target = grid(W[1],3.2,.48,KEY_AMBER).scale(1.40)
        play(7,.69, row.animate.shift(UP*.924), FadeIn(rest),
             ReplacementTransform(axis,target), FadeIn(math_at("W_{2,:}",3.2,1.65,39,KEY_AMBER)))
        play(7,.94, Create(frame(VGroup(row[1],rest[1],rest[4]),HEAD_PLUM)),
             Create(frame(target,HEAD_PLUM)))
        self.wait_until(scene_duration)
