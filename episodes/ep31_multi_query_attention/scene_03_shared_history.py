"""Two orthogonal queries read a single incremental key/value cache."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Circle, Create, CubicBezier, DashedVMobject, Dot, DOWN, FadeIn,
    FadeOut, Indicate, LaggedStart, LEFT, Line, MathTex, Rectangle,
    ReplacementTransform, RIGHT, RoundedRectangle, Transform, TransformFromCopy,
    UP, VGroup, Text,
)
from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    QUERY_BLUE, RULE_LINE, VALUE_GREEN, SANS_FONT,
)


def tex(s, x, y, color=INK, size=32):
    return MathTex(s, color=color, font_size=size).move_to((x, y, 0))


def frame(x, y, w, h, color):
    return RoundedRectangle(width=w, height=h, corner_radius=.09,
                            color=color, stroke_width=1.6).move_to((x, y, 0))


def row(x, y, w, h, color):
    return VGroup(*(Rectangle(width=w/2, height=h, color=color, stroke_width=1.2,
                              fill_color=color, fill_opacity=.09)
                    for _ in range(2))).arrange(RIGHT, buff=0).move_to((x, y, 0))


class Scene03SharedHistory(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_shared_history")
        beats = scene["beats"]
        scene_duration = scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            b = beats[i]
            self.play_timed(b["start"] + fraction*(b["end"]-b["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 31 / 03", "共享键值")
        badge = make_paper_badge("Shazeer, 2019 · §3").shift(.24*LEFT+.14*UP)
        example = Text("示例", font=SANS_FONT, font_size=21, color=MUTED)
        tokens = VGroup(example, *(make_token_pill(w) for w in ("Fast", "Transformer", "Decoding")),
                        DashedVMobject(Rectangle(width=.86, height=.49, color=MUTED,
                                                stroke_width=1.4), num_dashes=18))
        tokens.arrange(RIGHT, buff=.23).move_to((-6.22, 2.58, 0), aligned_edge=LEFT)
        self.add(tokens, badge)

        spec = json.loads((Path(__file__).parent/"paper_brief.json").read_text("utf-8"))
        data = spec["running_example"]
        q, k, v = (np.array(data[name]) for name in ("Q", "K_shared", "V_shared"))
        scores = q @ k.T
        weights = np.exp(scores)
        weights /= weights.sum(axis=1, keepdims=True)
        outputs = weights @ v
        tracks = (1.10, -.82)
        palettes = (KEY_AMBER, VALUE_GREEN)
        centers = (-1.30, .79)
        arrows, queries, outlines, old_tables, old_edges = (VGroup() for _ in range(5))
        input_x = tex("x", -6.04, .14, INK, 44)
        separator = Line((-5.10,.14,0),(6.17,.14,0),color=HEAD_PLUM,stroke_width=1)
        for i, y in enumerate(tracks):
            p = np.array([-4.87, y-.19, 0])
            arrows.add(Arrow(p, p+.48*(RIGHT if i == 0 else UP), buff=0,
                             color=QUERY_BLUE, stroke_width=3, tip_length=.15))
            queries.add(tex(rf"q_{i+1}=({q[i,0]},{q[i,1]})", -3.95, y+.40, QUERY_BLUE, 28))
            box = Rectangle(width=11.30,height=1.44,color=HEAD_PLUM,stroke_width=1.6).move_to((.52,y,0))
            outlines.add(box if i == 0 else DashedVMobject(box, num_dashes=75))
            old_edges.add(Arrow((-5.82,.14,0),(-5.19,y,0),buff=0,color=QUERY_BLUE,stroke_width=3,tip_length=.15))
            for x, c, name in zip((-1.60,1.05), palettes, ("K","V")):
                old_tables.add(tex(rf"P_{{{name.lower()},{i+1}}}\to {name}_{i+1}", x, y+.43, c, 26))
                for j in range(3):
                    cy = y+.14-.29*j
                    old_tables.add(row(x,cy,1.215,.25,c),Line((x+.69,cy,0),(x+.87,cy,0),color=c,stroke_width=4))
            for j in range(3):
                old_tables.add(tex(str(j+1), -2.53, y+.14-.29*j, MUTED, 22))
        self.add(arrows, queries, outlines, old_tables, old_edges, input_x, separator)
        begin(0)
        play(0, .55, FadeOut(separator), old_tables.animate.set_opacity(.24))
        play(0, 1, FadeOut(old_tables),FadeOut(old_edges))

        begin(1)
        shared = frame(-.28, .16, 4.44, 2.82, HEAD_PLUM)
        titles = VGroup(*(tex(s,x,1.16,c,34) for s,x,c in zip(("K","V"),centers,palettes)))
        proj = VGroup(*(tex(s,x,-1.57,c,25) for s,x,c in
                        zip(("xP_K","xP_V"),centers,palettes)))
        play(1,.37, ReplacementTransform(outlines, shared), FadeIn(titles), FadeIn(proj))
        ys = (.57, .02, -.53)
        rows = [VGroup(*(row(x,y,1.49,.55,c) for x,c in zip(centers,palettes))) for y in ys]
        play(1,.68, LaggedStart(*(TransformFromCopy(proj,r) for r in rows[:2]),lag_ratio=.38))
        play(1,1, TransformFromCopy(input_x,rows[2]))

        begin(2)
        indices = VGroup(*(tex(str(j+1),-2.30,y,MUTED,21) for j,y in enumerate(ys)))
        values = [VGroup() for _ in centers]
        for j,r in enumerate(rows):
            for t, array in enumerate((k,v)):
                values[t].add(VGroup(*(tex(str(n),cell.get_x(),ys[j],palettes[t],30)
                                       for n,cell in zip(array[j],r[t]))))
        def path(i, reverse=False):
            a = np.array([-3.18, tracks[i]+.40, 0])
            b = np.array([-2.50,.02,0])
            curve = CubicBezier(a,a+.43*RIGHT,b+.36*LEFT,b).set_stroke(QUERY_BLUE,2,.68)
            return curve.reverse_points() if reverse else curve
        links = VGroup(path(0),path(1))
        play(2,.60, FadeOut(input_x), FadeOut(proj), FadeIn(indices),
             LaggedStart(*(FadeIn(z) for z in values),lag_ratio=.22))
        play(2,1, Create(links))

        begin(3)
        origin = np.array([-5.66,-.47,0])
        unit = 1.26
        axes = VGroup(*(Line(origin+unit*u,origin+unit*(u+d),color=RULE_LINE,stroke_width=1.5)
                        for d,u in ((RIGHT,0*UP),(UP,0*UP),(RIGHT,UP),(UP,RIGHT))))
        points = VGroup(*(Dot(origin+unit*(a*RIGHT+b*UP),radius=.068,color=KEY_AMBER)
                          for a,b in k))
        rings = [Circle(radius=.13,color=ACCENT_RED,stroke_width=2).move_to(points[i]) for i in range(2)]
        aligned = [Arrow(origin,p.get_center(),buff=.015,color=QUERY_BLUE,stroke_width=3,
                         tip_length=.17) for p in points[:2]]
        score_labels = [tex(rf"s_{i+1}=("+",".join(map(str,s))+")",4.28,tracks[i],INK,38)
                        for i,s in enumerate(scores)]
        play(3,.48, FadeOut(links), FadeIn(axes), *(Transform(a,b) for a,b in zip(arrows,aligned)),
             queries[0].animate.move_to((-4.72,1.45,0)), queries[1].animate.move_to((-4.72,-1.13,0)))
        play(3,1, *(TransformFromCopy(val,p) for val,p in zip(values[0],points)),
             Create(rings[0]), FadeIn(score_labels[0]))
        begin(4)
        play(4,1, Indicate(arrows[1],color=QUERY_BLUE),Create(rings[1]),FadeIn(score_labels[1]))

        begin(5)
        formula = tex(r"A=\operatorname{softmax}_{j}(QK^{\mathsf T})",-.30,-2.15,INK,36)
        play(5,.34, FadeOut(VGroup(axes,points,*rings)),FadeIn(formula),
             *(Transform(a,Arrow(p,p+.48*d,buff=0,color=QUERY_BLUE,
                                  stroke_width=3,tip_length=.15))
               for a,p,d in zip(arrows,[np.array([-4.87,y-.19,0]) for y in tracks],(RIGHT,UP))),
             *(label.animate.move_to((-3.95,y+.40,0)) for label,y in zip(queries,tracks)),FadeIn(links))
        charts = []
        for i,y in enumerate(tracks):
            chart = VGroup(Line((2.69,y-.48,0),(5.97,y-.48,0),color=MUTED,stroke_width=1.4))
            for j,w in enumerate(weights[i]):
                color = ACCENT_RED if j == i else QUERY_BLUE
                h = 1.44*w
                bar = Rectangle(width=.55,height=h,stroke_width=0,fill_color=color,fill_opacity=.82)
                bar.move_to((3.22+j*1.11,y-.48+h/2,0))
                chart.add(bar,tex(f"{w:.2f}",bar.get_x(),bar.get_top()[1]+.19,color,26))
            charts.append(chart)
        play(5,1, *(ReplacementTransform(s,c) for s,c in zip(score_labels,charts)))

        begin(6)
        result_formula = tex("O=AV",-.30,-2.15,INK,36)
        for i,y in enumerate(tracks):
            output = tex(rf"o_{i+1}=({outputs[i,0]:.2f},{outputs[i,1]:.2f})",4.28,y,VALUE_GREEN,38)
            highlights = [Indicate(r[1],color=VALUE_GREEN,scale_factor=1.04) for r in rows]
            play(6,.46+.54*i,LaggedStart(*highlights,lag_ratio=.28),ReplacementTransform(charts[i],output),
                 *([ReplacementTransform(formula,result_formula)] if i==0 else []))

        begin(7)
        markers = VGroup()
        for i,y in enumerate(tracks):
            nums = VGroup(*(tex(str(j),0,0,MUTED,24) for j in (1,2,3))).arrange(RIGHT,buff=.36)
            nums.move_to((4.28,y-.50,0))
            markers.add(nums,Circle(radius=.18,color=ACCENT_RED,stroke_width=1.8).move_to(nums[i]))
        play(7,.49,FadeIn(markers))
        traces = VGroup()
        for i,y in enumerate(tracks):
            a,b = np.array([2.70,y,0]),np.array([shared.get_right()[0],.02,0])
            traces.add(CubicBezier(a,a+.35*LEFT,b+.37*RIGHT,b).set_stroke(HEAD_PLUM,2,.75))
        play(7,1,Create(traces),Indicate(shared,color=HEAD_PLUM,scale_factor=1))
        self.wait_until(scene_duration)
