"""A scalar zero-order hold, its four sampled states, and the causal kernel."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, BraceBetweenPoints, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut,
    GrowArrow, LaggedStart, LEFT, Line, MathTex, ParametricFunction, Rectangle,
    ReplacementTransform, RIGHT, RoundedRectangle, Square, Text, Transform,
    TransformFromCopy, Triangle, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def pt(x, y):
    return np.array([x, y, 0.])


def math(expr, x, y, size=34, color=INK):
    return MathTex(expr, font_size=size, color=color).move_to(pt(x, y))


def arrow(start, end, color):
    return Arrow(start, end, buff=0, color=color, stroke_width=4,
                 max_tip_length_to_length_ratio=.25, tip_length=.16)


class Scene02FixedKernel(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_fixed_kernel")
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
        self.add_section_header("EP 09 / 02", "同一个衰减核")
        badge = make_paper_badge("Gu & Dao, 2023 / Eq. 1-4").shift(LEFT*.22 + UP*.09)
        xs = [-4.8, -1.6, 1.6, 4.8]
        tokens = VGroup()
        slots = VGroup()
        for j, x in enumerate(xs):
            shape = Triangle() if j == 3 else Square()
            color = [ACCENT_RED, MUTED, MUTED, QUERY_BLUE][j]
            shape.scale_to_fit_height(.41).set_stroke(color, 2).set_fill(
                color if j in (0, 3) else PAPER_BG, 1)
            token = VGroup(shape, math(["+1", "0", "0", "-1"][j], 0, 0, 34)).arrange(RIGHT, buff=.22)
            tokens.add(token.move_to(pt(x, 2.37)))
            slots.add(RoundedRectangle(width=2.72, height=.84, corner_radius=.08,
                      fill_color=CARD_BG, fill_opacity=1, stroke_color=RULE_LINE,
                      stroke_width=1.4).move_to(token))
        self.add(slots, tokens, badge)

        def point(u):
            return pt(-5.85+3.5*u, -1.31+2.46*(1-.75*2**(-u)))

        axes = VGroup(Line(pt(-6,-1.31), pt(-.65,-1.31)), Line(pt(-5.85,-1.5), pt(-5.85,1.36)))
        axes.set_stroke(MUTED, 1.7)
        axis_labels = VGroup(math("h", -6.14, 1.27, 28), math("t", -.63, -1.55, 28))
        curve = ParametricFunction(point, t_range=[0, 1.42], color=VALUE_GREEN, stroke_width=5)
        p = point(.62)
        tangent = pt(.85, .85*2.46*.75*np.log(2)*2**(-.62)/3.5)
        marker = VGroup(arrow(p-tangent, p+tangent, KEY_AMBER), Dot(p, radius=.055, color=INK))
        ode = MathTex("h'(t)=", "Ah(t)", "+", "Bx(t)", color=INK, font_size=40).move_to(pt(3.1,.30))
        ode[1].set_color(VALUE_GREEN)
        ode[3].set_color(KEY_AMBER)
        tails = VGroup()
        for term, title, color in [(ode[1], "状态", VALUE_GREEN), (ode[3], "输入", KEY_AMBER)]:
            label = Text(title, font=SANS_FONT,font_size=24,color=color).next_to(term,DOWN,buff=.75)
            tails.add(VGroup(label, arrow(label.get_top()+UP*.08,term.get_bottom()+DOWN*.08,color)))
        begin(0)
        play(0,.55, Create(axes), FadeIn(axis_labels), Create(curve), FadeIn(ode))
        play(0,.94, FadeIn(marker), FadeIn(tails))

        ends = [point(0),point(1)]
        guides = VGroup(*(DashedLine(pt(p[0],-1.31),pt(p[0],1.15),color=MUTED,
                                    stroke_width=1.4) for p in ends))
        brace = BraceBetweenPoints(pt(ends[0][0],-1.42),pt(ends[1][0],-1.42),color=MUTED)
        delta = math(r"\Delta",0,0,30).next_to(brace, DOWN,buff=.06)
        step = Line(pt(ends[0][0],1.15),pt(ends[1][0],1.15),color=ACCENT_RED)
        held = tokens[0][0].copy().scale(.52).next_to(step, UP,buff=.04)
        begin(1)
        play(1,.87,FadeOut(marker),Create(guides),Create(step),TransformFromCopy(tokens[0][0],held),
             Create(brace),FadeIn(delta),Transform(curve,ParametricFunction(point,t_range=[0,1],color=VALUE_GREEN)))
        samples = VGroup(*(Dot(p,color=VALUE_GREEN,radius=.085) for p in ends))
        # With initial value 1/4, the held +1 gives 1/8 + 1/2.
        base = pt(-5.85,.97)
        joint = base+RIGHT*.78
        vectors = VGroup(arrow(base,joint,VALUE_GREEN), arrow(joint,joint+RIGHT*3.12,KEY_AMBER))
        rec = MathTex("h_t=",r"\bar A h_{t-1}","+",r"\bar B x_t",font_size=39,color=INK).move_to(pt(3.13,.63))
        rec[1].set_color(VALUE_GREEN)
        rec[3].set_color(KEY_AMBER)
        read = math("y_t=Ch_t",3.13,-.91)
        link = arrow(pt(3.13,.18),pt(3.13,-.47),MUTED)
        begin(2)
        play(2,.46,FadeOut(VGroup(tails,step,held,guides,brace,delta)),ReplacementTransform(curve,samples),
             ReplacementTransform(ode,rec))
        sample_labels = VGroup(*(math(name,p[0],p[1]-.40,26) for name,p in zip((r"h_{t-1}", "h_t"), ends)))
        play(2,.92,FadeOut(VGroup(axes,axis_labels)),FadeIn(sample_labels),
             GrowArrow(vectors[0]),GrowArrow(vectors[1]),GrowArrow(link),FadeIn(read))

        params = math(r"A=-1,\ B=C=1,\ \Delta=\ln 2",3.12,1.05,31)
        zoh = VGroup(math(r"\bar A=e^{\Delta A}",3.1,.17),
                     math(r"\bar B=A^{-1}(e^{\Delta A}-1)B",3.1,-.64))
        pair = math(r"\bar A=0.50,\quad \bar B=0.50",3.1,-.17,39)
        windows = VGroup()
        for x in xs:
            win = Rectangle(width=2.82,height=.64,stroke_color=RULE_LINE,stroke_width=1.4,
                            fill_color=CARD_BG,fill_opacity=1).move_to(pt(x,-1.63))
            windows.add(VGroup(win,math(r"0.50,\ 0.50",x,-1.63,29)))
        begin(3)
        play(3,.44,FadeOut(VGroup(vectors,samples,sample_labels,link,read)),ReplacementTransform(rec,zoh),FadeIn(params))
        play(3,.68,ReplacementTransform(zoh,pair))
        play(3,.96,LaggedStart(*(TransformFromCopy(pair,w) for w in windows),lag_ratio=.15))

        origin = pt(-3.2,.05)
        unit = 2.53
        axis = VGroup(Line(origin-unit*RIGHT,origin+unit*RIGHT,color=MUTED,stroke_width=2))
        for v in [-1,0,1]:
            pos = origin+v*unit*RIGHT
            axis.add(Line(pos+DOWN*.09,pos+UP*.09,color=MUTED),
                     math(str(v),pos[0],-.29,26))
        zero = math("h_0=0",-3.2,-.91,28,MUTED)

        def state(value, label):
            end = origin+value*unit*RIGHT
            return VGroup(arrow(origin,end,VALUE_GREEN),math(label,end[0],.53,35,VALUE_GREEN))

        def calculation(j):
            return math([r"h_1=0.5(0)+0.5(+1)",r"h_2=0.5h_1+0",r"h_3=0.5h_2+0",
                         r"h_4=0.5h_3-0.5"][j],3.1,.12,36)

        active = tokens[0].copy().scale(.72).move_to(pt(3.1,1.1))
        bar = state(.5,"0.50")
        calc = calculation(0)
        begin(4)
        play(4,.47,FadeOut(params),ReplacementTransform(pair,calc),Create(axis),FadeIn(zero),
             TransformFromCopy(tokens[0],active))
        play(4,.92,GrowArrow(bar[0]),FadeIn(bar[1]))
        begin(5)
        for j,(value,label) in enumerate([(.25,"0.25"),(.125,"0.13")],start=1):
            next_token = tokens[j].copy().scale(.72).move_to(active)
            play(5,.5*j-.29,FadeOut(active),TransformFromCopy(tokens[j],next_token))
            active = next_token
            animations = [Transform(bar,state(value,label)),Transform(calc,calculation(j))]
            if j == 2:
                fraction = math(r"1/8",origin[0]+value*unit,-.57,26,VALUE_GREEN)
                animations.append(FadeIn(fraction))
            play(5,.5*j-.04,*animations)

        begin(6)
        blue = tokens[3].copy().scale(.72).move_to(active)
        play(6,.30,FadeOut(active),TransformFromCopy(tokens[3],blue),Transform(calc,calculation(3)),
             Transform(bar,state(-7/16,r"-7/16\approx-0.44")),FadeOut(fraction))
        convolution = VGroup(math(r"y=x\ast\bar K",3.1,.64,39),
                             math(r"\bar K_k=C\bar A^k\bar B",3.1,-.08,31))
        columns = VGroup()
        for k in range(4):
            x = xs[3-k]
            height = 1.22/2**k
            rect = Rectangle(width=.52,height=height,stroke_width=0,fill_color=KEY_AMBER,
                             fill_opacity=.85).move_to(pt(x,-1.81+height/2))
            columns.add(VGroup(rect,math(f"1/{2**(k+1)}",x,-1.57+height,26),
                               math(f"k={k}",x,-2.06,25,MUTED)))
        baseline = Line(pt(-5.95,-1.81),pt(5.95,-1.81),color=MUTED,stroke_width=1.6)
        play(6,.51,FadeOut(VGroup(blue,bar,axis,zero)),ReplacementTransform(calc,convolution))
        products = VGroup(*(math(term,x,1.39,28,KEY_AMBER) for x,term in zip(xs,
            (r"(+1)/16", "0/8", "0/4", "(-1)/2"))))
        play(6,.98,Create(baseline),LaggedStart(*(TransformFromCopy(t,p) for t,p in zip(tokens,products)),lag_ratio=.14),LaggedStart(*(ReplacementTransform(w,c)
             for w,c in zip(windows,reversed(columns))),lag_ratio=.14))

        # Slide the causal window to t=2 and then t=3. Older taps outside the
        # four observed inputs disappear before they reach the left frame edge.
        begin(7)
        dx = (xs[1]-xs[0])*RIGHT
        play(7,.39,FadeOut(products),FadeOut(columns[2:]),columns[0].animate.shift(-2*dx),
             columns[1].animate.shift(-2*dx))
        third = columns[2].copy().set_x(xs[0])
        play(7,.75,columns[0].animate.shift(dx),columns[1].animate.shift(dx),FadeIn(third))
        play(7,.96,columns[0].animate.shift(dx),columns[1].animate.shift(dx),
             third.animate.shift(dx),FadeIn(columns[3]))
        self.wait_until(scene_duration)

