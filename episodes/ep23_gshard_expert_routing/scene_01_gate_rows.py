"""Group-local dense gates and the two candidates per token in Algorithm 1."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Create, CubicBezier, DashedVMobject, DOWN, FadeIn, FadeOut, LaggedStart,
    LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT, RoundedRectangle,
    Text, Transform, TransformFromCopy, UP, VGroup, linear,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT,
)


def formula(tex, size=32, color=INK):
    return MathTex(tex, font_size=size, color=color)


def tile(label, width, color, height=.49):
    outline = RoundedRectangle(corner_radius=.08, width=width, height=height,
                               stroke_width=1.6, color=color,
                               fill_color=PAPER_BG, fill_opacity=1)
    return VGroup(outline, label.move_to(outline))


class Scene01GateRows(AcademicScene):
    def construct(self):
        root = Path(__file__).parent
        audio_dir = root / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_gate_rows")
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
        self.add_section_header("EP 23 / GShard", "候选分布")
        badge = make_paper_badge("Lepikhin et al., 2020 · Alg. 1").shift(LEFT*.25 + UP*.13)
        example = Text("示例", font=SANS_FONT, font_size=21, color=MUTED).move_to((5.90,2.78,0))
        brief = json.loads((root / "paper_brief.json").read_text("utf-8-sig"))
        gates = np.array(brief["example"]["baseline"]["gates"]) / 100
        order = np.argsort(-gates, axis=1)[:, :2]
        xs = [-4.55, -3.45, -2.35, -1.25]
        ys = [1.03, .30, -.43, -1.16]
        names = "ABCD"
        colors = [QUERY_BLUE, KEY_AMBER, "#778697", "#ACA699"]
        device = RoundedRectangle(width=5.58, height=3.93, corner_radius=.13,
                                  color=RULE_LINE, stroke_width=1.6).move_to((-3.44,.45,0))
        group_id = formula(r"D_0\;\cdot\;G_0", 28).move_to((-4.65,2.01,0))
        tokens = VGroup(*(tile(formula(f"x_{i+1}", color=HEAD_PLUM if i==0 else INK),
                                .83, HEAD_PLUM if i==0 else RULE_LINE).move_to((-4.65,y,0))
                          for i,y in enumerate(ys)))
        ghost = VGroup(*(Rectangle(width=.83,height=.49,color=RULE_LINE,stroke_width=1.4)
                         .move_to((-2.22,y,0)) for y in ys))
        ghost_id = formula("G_1",28,MUTED).move_to((-2.22,2.01,0))
        heads = VGroup(*(tile(formula(letter), .86, RULE_LINE).move_to((1.35+1.37*j,1.98,0))
                         for j,letter in enumerate(names)))
        begin(0)
        play(0,.90, Create(device), FadeIn(group_id), FadeIn(badge), FadeIn(example),
             LaggedStart(*(FadeIn(t, shift=DOWN*.14) for t in tokens), lag_ratio=.18),
             FadeIn(heads))
        begin(1)
        play(1,.32,FadeIn(ghost),FadeIn(ghost_id))
        play(1,.90,tokens.animate.set_x(-5.72),group_id.animate.move_to((-5.72,1.98,0)).scale(.84),
             ghost.animate.scale(.22).move_to((-5.89,-2.13,0)),
             ghost_id.animate.move_to((-5.42,-2.13,0)))

        def rail(tex):
            return formula(tex,34).move_to((-.85,-2.13,0))

        steps = rail(r"Xw_g\;\longrightarrow\;g=\operatorname{softmax}_{e}(Xw_g)")
        rows = VGroup(*(VGroup(*(tile(formula(f"{p:.2f}"),.96,RULE_LINE)
                          .move_to((x,y,0)) for x,p in zip(xs,row)))
                        for y,row in zip(ys,gates)))
        begin(2)
        play(2,.46,FadeIn(steps),*(h.animate.set_x(x) for h,x in zip(heads,xs)))
        play(2,.96,LaggedStart(*(TransformFromCopy(t,row) for t,row in zip(tokens,rows)),lag_ratio=.18))

        origin, width, bar_y = 1.05, 5.12, .82

        def segments(values):
            pieces = VGroup()
            x = origin
            for j,p in enumerate(values):
                rect = Rectangle(width=width*p,height=.58,color=colors[j],stroke_width=1.6,
                                 fill_color=colors[j],fill_opacity=.19).move_to((x+width*p/2,bar_y,0))
                pieces.add(VGroup(rect,formula(names[j],26).move_to(rect)))
                x += width*p
            return pieces

        bar = segments(gates[0])
        axis = Line((origin,.23,0),(origin+width,.23,0),color=MUTED,stroke_width=1.5)
        ruler = VGroup(axis)
        for n in (0,1):
            p = axis.get_start() if n==0 else axis.get_end()
            ruler.add(Line(p+DOWN*.07,p+UP*.07,color=MUTED),
                      formula(str(n),24).next_to(p,DOWN,buff=.14))
        scan = Line(UP*.24,DOWN*.24,color=HEAD_PLUM,stroke_width=3).move_to((-5.04,ys[0],0))
        begin(3)
        play(3,.22,Create(ruler),Create(scan),
             Transform(steps,rail(r"0.48+0.32+0.12+0.08=1")))
        play(3,.91,scan.animate(rate_func=linear).set_x(-.76),
             LaggedStart(*(FadeIn(b) for b in bar),lag_ratio=.85))
        self.remove(scan)

        def selections(i):
            marks = VGroup()
            for rank,j in enumerate(order[i]):
                box = Rectangle(width=.96,height=.49,color=colors[rank],stroke_width=3.2)
                box.move_to(rows[i][j])
                marks.add(box if rank==0 else DashedVMobject(box,num_dashes=18))
            return marks

        marks = [selections(i) for i in range(4)]
        arcs = VGroup()
        for j in range(2):
            a,b = marks[0][j].get_top(),bar[j].get_top()
            height = 1.64-.13*j
            arcs.add(CubicBezier(a,[a[0],height,0],[b[0],height,0],b)
                     .set_stroke(colors[j],2))
        begin(4)
        play(4,.41,Create(marks[0]),Transform(steps,rail(r"\mathrm{Top2}(g_1)=(A,B)")))
        play(4,.88,Create(arcs))
        weights = gates[0,:2]/sum(gates[0,:2])
        normalized = segments(weights)
        fractions = VGroup(*(formula(rf"\frac{{{p:.2f}}}{{0.80}}",33,colors[j])
                             .next_to(b,UP,buff=.22) for j,(p,b) in enumerate(zip(gates[0],normalized))))
        begin(5)
        play(5,.26,FadeOut(arcs),FadeOut(bar[2:]),rows[0][2:].animate.set_opacity(.36))
        play(5,.90,*(Transform(bar[j],normalized[j]) for j in range(2)),
             FadeIn(fractions),Transform(steps,rail(r"g_{1,A}+g_{1,B}=0.80")))
        tag = tokens[0].copy().scale(.68).next_to(bar[0],LEFT,buff=.08)
        begin(6)
        play(6,.88,TransformFromCopy(tokens[0],tag),
             *(Transform(f,formula(f"{w:.2f}",34,colors[j]).move_to(f))
               for j,(f,w) in enumerate(zip(fractions,weights))),
             Transform(steps,rail(r"(\hat g_{1,A},\hat g_{1,B})=(0.60,0.40)")))

        begin(7)
        play(7,.22,FadeOut(bar[:2]),FadeOut(ruler),FadeOut(fractions),FadeOut(steps),
             FadeIn(Text("容量待筛",font=SANS_FONT,font_size=23,color=MUTED).move_to((3.57,2.01,0))))
        previous = None
        for i,y in enumerate(ys):
            source = tokens[i].copy().move_to((1.40,y,0))
            nodes,edges = VGroup(),VGroup()
            for rank,j in enumerate(order[i]):
                node = tile(formula(names[j],29,colors[rank]),.78,colors[rank],.39)
                node.move_to((3.65+1.65*rank,y+(.15 if rank==0 else -.15),0))
                nodes.add(node)
                edge = Line(source.get_right(),node.get_left(),color=colors[rank],stroke_width=2)
                edges.add(edge if rank==0 else DashedVMobject(edge,num_dashes=22))
            anims = [FadeIn(nodes),Create(edges)]
            if previous is not None:
                self.remove(previous)
            if i:
                anims.extend([Create(marks[i]),TransformFromCopy(tokens[i],source)])
            else:
                anims.append(ReplacementTransform(tag,source))
            play(7,.40+.19*i,*anims)
            previous = edges
        self.wait_until(scene_duration)
