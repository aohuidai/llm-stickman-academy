"""Adjacent coordinate pairs in a four-dimensional rotary embedding."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arc, Arrow, Circle, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, LEFT,
    Line, MathTex, Matrix, ReplacementTransform, RIGHT, Rotate, SurroundingRectangle,
    TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG, QUERY_BLUE, RULE_LINE,
)


def math(tex, size=34, color=INK):
    return MathTex(tex, font_size=size, color=color)


def direction(angle):
    return np.array([np.cos(angle), np.sin(angle), 0])


def dial(center, radius):
    return VGroup(
        Circle(radius=radius, color=MUTED, stroke_width=1.8).move_to(center),
        Line(center-radius*RIGHT, center+radius*RIGHT, color=RULE_LINE),
        Line(center-radius*UP, center+radius*UP, color=RULE_LINE),
        Dot(center, radius=.035, color=INK),
    )


def pointer(center, angle, color):
    arrow = Arrow(center, center+.83*direction(angle), buff=0, color=color,
                  stroke_width=3, max_tip_length_to_length_ratio=.18)
    if color == KEY_AMBER:
        arrow.tip.set_fill(PAPER_BG).set_stroke(KEY_AMBER, width=1.7)
    return arrow


def rotation_matrix():
    rows = [[r"c_0", r"-s_0", "0", "0"], [r"s_0", r"c_0", "0", "0"],
            ["0", "0", r"c_1", r"-s_1"], ["0", "0", r"s_1", r"c_1"]]
    mat = Matrix(rows, h_buff=1, v_buff=.65, element_to_mobject=math).set_color(INK)
    entries = mat.get_entries()
    frames = VGroup(*(SurroundingRectangle(VGroup(*(entries[j] for j in indices)),
                                            buff=.12, color=HEAD_PLUM, stroke_width=2)
                      for indices in [(0, 1, 4, 5), (10, 11, 14, 15)]))
    vector = math(r"\begin{pmatrix}1\\0\\1\\0\end{pmatrix}").match_height(mat)
    product = VGroup(VGroup(mat, frames), vector).arrange(RIGHT, buff=.18)
    legend = math(r"c_i=\cos(p\theta_i),\quad s_i=\sin(p\theta_i)", 29)
    return VGroup(product, legend).arrange(DOWN, buff=.32).move_to((3.3,.85,0))


class Scene03FrequencyBlocks(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_frequency_blocks")
        beats = scene["beats"]
        scene_duration = scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction*(beat["end"]-beat["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 03", "分组频率")
        badge = make_paper_badge("示例").move_to((5.92,-2.31,0))
        centers = [np.array([-4.3,y,0]) for y in (1.75,-.40)]
        fast, slow = [dial(c,.83) for c in centers]
        original = dial(np.array([-3.33,.67,0]),1.45)
        labels = VGroup(*(math(rf"i={i}",29).next_to(d,LEFT,buff=.27)
                          for i,d in enumerate((fast,slow))))
        matrix = rotation_matrix()
        blocks = matrix.copy()
        begin(0)
        self.add(original,badge)
        play(0,.23,ReplacementTransform(original,fast))
        play(0,.50,TransformFromCopy(fast,slow),FadeIn(labels),FadeIn(matrix[0][1]))
        play(0,.76,FadeIn(matrix[0][0][0]),FadeIn(matrix[1]))
        play(0,1,Create(matrix[0][0][1]))

        frequencies = VGroup(math(r"\theta_i=10000^{-2i/d}",47),
                             math(r"d=4,\quad i=0,1",30),
                             math(r"\theta_0=1,\qquad\theta_1=0.01",34,HEAD_PLUM)
                             ).arrange(DOWN,buff=.30).move_to((3.3,.84,0))
        tokens = VGroup(*(VGroup(make_token_pill(name,accent=color,font_size=21),
                                 math(str(p),24,color)).arrange(DOWN,buff=.08)
                          for p,name,color in [(1,"Enhanced",KEY_AMBER),(2,"Transformer",QUERY_BLUE)]
                          )).arrange(RIGHT,buff=.75).move_to((-2.7,-2.08,0))
        rates = [1,.01]
        keys = [pointer(c,0,KEY_AMBER) for c in centers]
        queries = [pointer(c,f,QUERY_BLUE) for c,f in zip(centers,rates)]
        begin(1)
        play(1,.23,ReplacementTransform(matrix,frequencies),FadeIn(tokens[0]),
             *(FadeIn(k) for k in keys))
        play(1,.50,*(Rotate(k,f,about_point=c) for k,f,c in zip(keys,rates,centers)))
        self.add(*queries)
        play(1,.75,FadeIn(tokens[1]),
             *(Rotate(q,f,about_point=c) for q,f,c in zip(queries,rates,centers)))
        origin = np.array([-2.45,-.67,0])
        zoom = VGroup(*(Line(origin,origin+.94*direction(a),color=color)
                        for a,color in [(0,KEY_AMBER),(.5,QUERY_BLUE)]),
                      Arc(radius=.62,angle=.5,arc_center=origin,color=HEAD_PLUM))
        zoom.add(math(r"50\times",27).next_to(zoom,UP,buff=.12))
        zoom.add(SurroundingRectangle(zoom,color=MUTED,buff=.15,stroke_width=1))
        play(1,1,TransformFromCopy(slow,zoom))

        def ruler(x,length,formula):
            start = np.array([x,-2.30,0])
            end = start+length*RIGHT
            line = Line(start,end,color=MUTED,stroke_width=2)
            ticks = VGroup(*(Line(p-.07*UP,p+.07*UP,color=MUTED)
                             for p in (start,end)))
            return VGroup(line,ticks,math(formula,32).next_to(line,UP,buff=.15))

        rulers = VGroup(ruler(-5.65,2.4,r"1\cdot1=1"),ruler(.55,3.9,r"100\cdot0.01=1"))
        arcs = [Arc(radius=.62,start_angle=0,angle=1,arc_center=c,color=HEAD_PLUM)
                for c in centers]
        begin(2)
        play(2,.24,ReplacementTransform(tokens,rulers),FadeOut(zoom),
             *(FadeOut(k) for k in keys),
             *(Rotate(q,-2*f,about_point=c) for q,f,c in zip(queries,rates,centers)))
        play(2,.57,*(Rotate(q,1,about_point=c) for q,c in zip(queries,centers)),
             *(Create(a) for a in arcs))
        overlay = arcs[1].copy().set_stroke(KEY_AMBER,3)
        play(2,.73,overlay.animate.move_to(arcs[0]))
        play(2,1,FadeOut(overlay),*(FadeOut(a) for a in arcs),ReplacementTransform(rulers,tokens),
             *(Rotate(q,-1,about_point=c) for q,c in zip(queries,centers)),
             *(FadeIn(k) for k in keys))
        # Express each key in the frame of its unit query.
        begin(3)
        play(3,.20,ReplacementTransform(frequencies,blocks),
             *(Rotate(k,-2*f,about_point=c) for k,f,c in zip(keys,rates,centers)))
        projections = VGroup()
        for c,f in zip(centers,rates):
            tip = c+.83*direction(-f)
            foot = c+.83*np.cos(f)*RIGHT
            projections.add(DashedLine(tip,foot,color=MUTED,dash_length=.055),
                            Line(c,foot,color=HEAD_PLUM,stroke_width=5))
        total = math(r"\cos(1)+\cos(0.01)\approx1.54",42).move_to((-.65,-2.08,0))
        play(3,.45,Create(projections),ReplacementTransform(tokens,total))
        rule = VGroup(math(r"u=(a,b)^T,\quad\phi=p\theta_i",34),
                      math(r"R_\phi u=u\cos\phi+",36),
                      math(r"\begin{pmatrix}-b\\a\end{pmatrix}\sin\phi",36,HEAD_PLUM))
        expression = VGroup(rule[1],rule[2]).arrange(RIGHT,buff=.08)
        result = VGroup(rule[0],expression).arrange(DOWN,buff=.43).move_to((3.3,.85,0))
        play(3,.91,ReplacementTransform(blocks,result))
        self.wait_until(scene_duration)
