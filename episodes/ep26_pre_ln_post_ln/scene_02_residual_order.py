"""Residual order in the translation decoder, after Xiong et al., Fig. 1."""
import json
from pathlib import Path

from manim import (
    AnimationGroup, Arrow, Brace, Circle, Create, Dot, DOWN, FadeIn, FadeOut,
    FadeTransform, Indicate, LaggedStart, LEFT, Line, MathTex, MoveAlongPath, ReplacementTransform,
    RIGHT, RoundedRectangle, Text, Transform, TransformFromCopy, UP, VGroup, VMobject,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def route(*points, color=MUTED):
    return VMobject().set_points_as_corners(points).set_stroke(color, 2.4)


def label(value, size, color=INK):
    return Text(value, font=SANS_FONT, font_size=size, color=color)


def node(content, width, height, color, fill):
    box = RoundedRectangle(width=width, height=height, corner_radius=.07,
                           stroke_color=color, stroke_width=1.6,
                           fill_color=fill, fill_opacity=1)
    return VGroup(box, content).set_z_index(3)


class Scene02ResidualOrder(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_residual_order")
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
        self.add_section_header("EP 26 / FIG. 1", "残差块的运算顺序")
        badge = make_paper_badge("Xiong et al., 2020  ·  Fig. 1 / Table 1").shift(LEFT*.25 + UP*.08)
        centers = (-3.25, 3.25)

        def p(side, x, y):
            return (centers[side] + x, y, 0)

        cards, inputs, rails, functions, sums, norms = [], [], [], [], [], []
        for s, title in enumerate(("Post-LN", "Pre-LN")):
            frame = RoundedRectangle(width=6.10, height=5.10, corner_radius=.13,
                                     color=RULE_LINE, stroke_width=1.4,
                                     fill_color=CARD_BG, fill_opacity=.78).move_to(p(s, 0, .40))
            heading = label(title, 30).move_to(p(s, -2.75, 2.55), aligned_edge=LEFT)
            example = label("示例", 17, MUTED).move_to(p(s, 2.52, 2.55))
            divider = Line(p(s, -2.76, 2.15), p(s, 2.76, 2.15), color=RULE_LINE, stroke_width=1)
            cards.append(VGroup(frame, heading, example, divider))
            cells = VGroup(*(node(MathTex(str(k), font_size=22, color=QUERY_BLUE),
                                  .32, .38, QUERY_BLUE, PAPER_BG) for k in (1, 2, 3)))
            cells.arrange(RIGHT, buff=.025).move_to(p(s, -2.29, 0))
            token = MathTex("x_i", color=QUERY_BLUE, font_size=31).next_to(cells, DOWN, buff=.14)
            inputs.append(VGroup(cells, token))
            # Split the upper wire at the future LN ports, and the output at its old ports.
            rails.append(VGroup(
                route(p(s, -1.77, 0), p(s, 1.12, 0)),
                route(p(s, -1.53, 0), p(s, -1.53, 1.4), p(s, -.99, 1.4)),
                route(p(s, -.99, 1.4), p(s, -.17, 1.4)),
                route(p(s, -.17, 1.4), p(s, .52, 1.4), p(s, 1.12, 1.4), p(s, 1.12, .15)),
                Arrow(p(s, 1.28, 0), p(s, 2.85, 0), buff=0, color=MUTED,
                      stroke_width=2.4, max_tip_length_to_length_ratio=.11),
                Dot(p(s, -1.53, 0), radius=.05, color=QUERY_BLUE)))
            functions.append(node(MathTex("F", font_size=32, color=KEY_AMBER),
                                  .74, .59, KEY_AMBER, "#F6E4C8").move_to(p(s, .52, 1.4)))
            sums.append(VGroup(Circle(radius=.19, color=VALUE_GREEN, stroke_width=2,
                                      fill_color=PAPER_BG, fill_opacity=1),
                               MathTex("+", font_size=30, color=VALUE_GREEN)).move_to(p(s, 1.12, 0)).set_z_index(3))
            norms.append(node(MathTex(r"\mathrm{LN}", font_size=26, color=HEAD_PLUM),
                              .82, .54, HEAD_PLUM, "#EAE1FA").move_to(p(s, 2.11, 0)))

        begin(0)
        play(0, .36, FadeIn(badge), *(FadeIn(c) for c in cards), FadeIn(inputs[0]))
        play(0, 1, TransformFromCopy(inputs[0], inputs[1]), *(Create(w) for w in rails),
             *(FadeIn(n) for n in functions+sums))
        begin(1)
        upper = Dot(radius=.085, color=KEY_AMBER).set_z_index(5)
        lower = MathTex("x", font_size=27, color=QUERY_BLUE).set_z_index(5)
        top_path = route(p(0,-1.53,0), p(0,-1.53,1.4), p(0,.52,1.4), p(0,1.12,1.4), p(0,1.12,.2))
        play(1,.69, MoveAlongPath(upper, top_path),
             MoveAlongPath(lower, route(p(0,-1.53,.21), p(0,.96,.14))))
        partial = MathTex("x", "+", "F(x)", color=INK, font_size=39).move_to(p(0,0,-1.8))
        partial[0].set_color(QUERY_BLUE)
        partial[2].set_color(KEY_AMBER)
        play(1,1, ReplacementTransform(VGroup(lower,upper), partial), Indicate(sums[0]))
        begin(2)
        post = MathTex(r"\mathrm{LN}(", "x", "+", "F(x)", ")", color=INK,
                       font_size=39).move_to(p(0,0,-1.8))
        for idx, color in enumerate((HEAD_PLUM,QUERY_BLUE,INK,KEY_AMBER,HEAD_PLUM)):
            post[idx].set_color(color)
        play(2,.42, FadeIn(norms[0],shift=DOWN*.60))
        play(2,1, ReplacementTransform(partial,post[1:4]), FadeIn(post[0],shift=RIGHT*.4),
             FadeIn(post[4],shift=LEFT*.4))
        begin(3)
        play(3,.32, TransformFromCopy(norms[0],norms[1]))
        # Move the wire segment covered by LN into the gap it leaves on the baseline.
        # Split the output arrow so the departing segment actually closes that gap.
        out = rails[1][4]
        ports = VGroup(route(p(1,1.28,0),p(1,1.70,0)),
                       Arrow(p(1,2.52,0),p(1,2.85,0),buff=0,color=MUTED,stroke_width=2.4))
        self.remove(out)
        rails[1].remove(out)
        rails[1].add(ports)
        self.add(ports)
        play(3,1, norms[1].animate.move_to(p(1,-.58,1.4)),
             Transform(rails[1][2],route(p(1,1.70,0),p(1,2.52,0))))
        begin(4)
        z = MathTex("z", font_size=29,color=HEAD_PLUM).move_to(p(1,-.05,1.80))
        fz = MathTex("F(z)",font_size=29,color=KEY_AMBER).move_to(p(1,.52,1.91))
        pulse = Dot(p(1,.52,1.4),radius=.08,color=KEY_AMBER).set_z_index(5)
        play(4,.38, TransformFromCopy(norms[1],z))
        play(4,.67, ReplacementTransform(z,fz),Indicate(functions[1],color=KEY_AMBER))
        play(4,1,MoveAlongPath(pulse,route(p(1,.52,1.4),p(1,1.12,1.4),p(1,1.12,.35))))
        begin(5)
        carried = inputs[1][0].copy()
        play(5,.55, carried.animate.move_to(p(1,.36,0)),
             pulse.animate.move_to(p(1,1.12,.17)))
        pre = MathTex("x","+","F(",r"\mathrm{LN}(x)",")",font_size=39,color=INK).move_to(p(1,0,-1.8))
        for idx,color in enumerate((QUERY_BLUE,INK,KEY_AMBER,HEAD_PLUM,KEY_AMBER)):
            pre[idx].set_color(color)
        play(5,1,ReplacementTransform(VGroup(carried,pulse,fz),pre),Indicate(sums[1]))
        begin(6)
        layers, marks = [], []
        for s in range(2):
            blocks = VGroup()
            highlights = []
            for j,name in enumerate(("Self-Attn","Cross-Attn","FFN")):
                x = -1.86 + 1.86*j
                box = node(label(name,18),1.45,.48,MUTED,PAPER_BG).move_to(p(s,x,1.10))
                add = sums[s].copy().scale(.79).move_to(p(s,x+.5,.05))
                ln = norms[s].copy().scale(.60).move_to(p(s,x+(.99 if s==0 else -.56),.05 if s==0 else .55))
                branch = route(p(s,x-.56,.05),p(s,x-.56,.86))
                down = route(p(s,x+.5,.86),p(s,x+.5,.20))
                baseline = route(p(s,x-.68,.05),p(s,x+(1.18 if j<2 or s==0 else .80),.05))
                blocks.add(VGroup(branch,down,baseline,box,ln,add))
                highlights.append(VGroup(add,ln))
            brace = Brace(blocks,DOWN,buff=.16,color=MUTED)
            one = label("一层",22).next_to(brace,DOWN,buff=.12)
            layers.append(VGroup(blocks,brace,one))
            marks.append(highlights)
        play(6,.65,FadeOut(post),FadeOut(pre),*(ReplacementTransform(
            VGroup(inputs[s],rails[s],functions[s],sums[s],norms[s]),layers[s]) for s in range(2)))
        play(6,1,LaggedStart(*(AnimationGroup(*(Indicate(marks[s][j],color=KEY_AMBER)
                                                    for s in range(2))) for j in range(3)),lag_ratio=.55))
        begin(7)
        stacks, heads = [], []
        for s in range(2):
            stack = VGroup()
            for j in range(6):
                row = node(MathTex(fr"L_{{{j+1}}}",font_size=22,color=INK),1.38,.39,MUTED,PAPER_BG)
                row.move_to(p(s,-1.38,-1.50+j*.59))
                stack.add(row)
                if j:
                    stack.add(route(p(s,-1.38,-1.50+(j-1)*.59+.19),row.get_bottom()))
            brace = Brace(stack,LEFT,buff=.13,color=MUTED)
            stack.add(brace,label("六层",19).next_to(brace,LEFT,buff=.10))
            stacks.append(stack)
            y=1.45
            head=node(label("预测头",22),1.24,.53,VALUE_GREEN,"#E3EEE6").move_to(p(s,1.98,y))
            wire=Arrow(p(s,-.69,y),head.get_left(),buff=0,color=MUTED,stroke_width=2.4,
                       max_tip_length_to_length_ratio=.08)
            heads.append(VGroup(wire,head))
            if s:
                heads[s].add(node(label("Final LN",20,HEAD_PLUM),1.23,.53,HEAD_PLUM,
                                  "#EAE1FA").move_to(p(s,.27,y)))
        play(7,.52,*(FadeTransform(a,b) for a,b in zip(layers,stacks)))
        play(7,1,*(FadeIn(h) for h in heads))
        self.wait_until(scene_duration)
