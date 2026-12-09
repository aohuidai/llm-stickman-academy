"""Selective scalar ZOH update, with input features and a one-step counterfactual."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Axes, Circle, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, LEFT,
    Line, MathTex, Rectangle, ReplacementTransform, RIGHT, RoundedRectangle,
    Square, SurroundingRectangle, Transform, TransformFromCopy, Triangle, UP,
    ValueTracker, VGroup, always_redraw,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, VALUE_GREEN,
)


class Scene03SelectiveStep(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_selective_step")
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
        self.add_section_header("EP 09 / 03", "让输入决定走多远")
        badge = make_paper_badge("Gu & Dao, 2023 · Algorithm 2").shift(.2 * LEFT + .1 * UP)
        self.add(badge)

        def tex(s, x, y, color=INK, size=32):
            return MathTex(s, color=color, font_size=size).move_to((x, y, 0))

        def arrow(start, end, color=MUTED):
            return Arrow(start, end, buff=.055, stroke_width=2.2, tip_length=.13, color=color)

        def token(x, value):
            color = {1: ACCENT_RED, 0: MUTED, -1: QUERY_BLUE}[value]
            symbol = Triangle() if value < 0 else Square()
            symbol.scale_to_fit_height(.37).set_stroke(color, 2)
            symbol.set_fill(color if value else PAPER_BG, 1)
            payload = tex({1: "+1", 0: "0", -1: "-1"}[value], 0, 0, color)
            contents = VGroup(symbol, payload).arrange(RIGHT, buff=.26)
            frame = RoundedRectangle(width=2.12, height=.62, corner_radius=.08,
                                     color=RULE_LINE, stroke_width=1.5, fill_color=CARD_BG, fill_opacity=1)
            return VGroup(frame, contents).move_to((x, 2.61, 0))

        xs = [-4.8, -1.6, 1.6, 4.8]
        values = [1, 0, 0, -1]
        cards = [token(x, v) for x, v in zip(xs, values)]
        masks = [tex(f"m={int(v != 0)}", x, 2.02, MUTED, 26) for x, v in zip(xs, values)]

        def window(x, width):
            return Rectangle(width=width, height=.12, stroke_width=0, fill_color=KEY_AMBER,
                             fill_opacity=.82).move_to((x, 1.66, 0))

        windows = [window(x, .85) for x in xs]
        stems = VGroup(*(Line(m.get_bottom(), (x, 1.72, 0), color=RULE_LINE)
                         for m, x in zip(masks, xs)))
        gate = tex(r"\Delta=\operatorname{softplus}(-\ln 9+m\ln 27)", 0, .53, KEY_AMBER, 38)
        begin(0)
        self.add(*cards)
        play(0, .38, *(TransformFromCopy(c, m) for c, m in zip(cards, masks)))
        play(0, .62, Create(stems), *(FadeIn(w) for w in windows))
        play(0, 1, FadeIn(gate), *(Transform(w, window(x, 1.84 if v else .14))
                                    for w, x, v in zip(windows, xs, values)))

        begin(1)
        frame = SurroundingRectangle(cards[0], buff=.05, color=ACCENT_RED, stroke_width=2)
        params = [tex(s, x, .52, KEY_AMBER) for s, x in zip((r"\Delta_t", "B_t", "C_t"), (-5.6,-3.1,-.6))]
        fork = VGroup(*(arrow((xs[0], 1.56, 0), p.get_top()) for p in params))
        fixed = tex("A=-1", 4.65, .63, MUTED)
        state = tex("h_t", -1.85, -.76, VALUE_GREEN)
        read = tex("y_t", 1.05, -.76, QUERY_BLUE)
        flow = VGroup(arrow(params[1].get_bottom(), state.get_left()),
                      arrow(state.get_right(), params[2].get_bottom()),
                      arrow(params[2].get_right(), read.get_top()))
        play(1, .38, FadeOut(gate), Create(frame), Create(fork))
        play(1, 1, *(FadeIn(p) for p in params), FadeIn(fixed), FadeIn(state), FadeIn(read), Create(flow))

        begin(2)
        pins = VGroup(*(VGroup(Dot(radius=.046, color=KEY_AMBER), tex(s,0,0,MUTED,26))
                        .arrange(RIGHT, buff=.12) for s in ("B=1", "C=1")))
        pins.arrange(RIGHT, buff=.36).move_to((2.15,1.17,0))
        law = tex(r"h_t=(1-g)h_{t-1}+gx_t", 3.32,.52,INK,36)
        gain = tex(r"g=1-e^{-\Delta}", -3.2,1.06,KEY_AMBER,34)
        play(2,.47,FadeOut(fork), FadeOut(params[0]), FadeOut(flow), FadeOut(read),
             ReplacementTransform(params[1],pins[0]), ReplacementTransform(params[2],pins[1]),
             fixed.animate.scale(.82).move_to((4.83,1.17,0)))
        def pos(v):
            return np.array([3.25+2.59*v,-.57,0])
        axis = Line(pos(-1),pos(1),color=MUTED,stroke_width=2)
        prev = tex("h_{t-1}",pos(-1)[0],-.98)
        current = tex("x_t",pos(1)[0],-.98)
        delta = ValueTracker(0)
        def g():
            return -np.expm1(-delta.get_value())
        interp = always_redraw(lambda: Dot(pos(2*g()-1),color=VALUE_GREEN,radius=.085))
        play(2,1,ReplacementTransform(state,axis), FadeIn(prev),FadeIn(current),FadeIn(law),
             FadeIn(gain),FadeIn(interp))

        begin(3)
        axes = Axes(x_range=[0,2.4,1],y_range=[0,1,.5],x_length=4.65,y_length=1.40,
                    tips=False,axis_config={"color":MUTED,"stroke_width":1.8,"include_ticks":False})
        axes.move_to((-3.45,-.32,0))
        curve = axes.plot(lambda d:-np.expm1(-d), x_range=[0,2.4],color=KEY_AMBER,stroke_width=3)
        labels = VGroup(tex("1",-6.02,.38,MUTED,23),tex("g",-5.78,.66),
                        tex(r"\Delta",-.82,-1.03),tex("0",-5.94,-1.14,MUTED,23))
        play(3,.47,Create(axes),Create(curve),FadeIn(labels))
        curve_dot = always_redraw(lambda: Dot(axes.c2p(delta.get_value(),g()),color=KEY_AMBER,radius=.068))
        large, small = np.log(4),np.log(10/9)
        def projection(d):
            return DashedLine(axes.c2p(d,0),axes.c2p(d,-np.expm1(-d)),dash_length=.055,
                              color=KEY_AMBER,stroke_width=1.6)
        def step_label(d,s):
            return tex(s,axes.c2p(d,0)[0],-1.34,KEY_AMBER,25)
        guide = projection(large)
        step = step_label(large,r"\ln 4")
        ratio = tex(r"g=0.75",3.25,-.04,VALUE_GREEN,29)
        play(3,1,FadeIn(curve_dot),delta.animate.set_value(large),Create(guide),FadeIn(step),FadeIn(ratio))

        begin(4)
        self.remove(interp)
        h = ValueTracker(0)
        marker = always_redraw(lambda: Dot(pos(h.get_value()),radius=.09,color=VALUE_GREEN))
        bar = always_redraw(lambda: Line(pos(0),pos(h.get_value()+1e-8),color=VALUE_GREEN,stroke_width=5))
        ticks = VGroup(*(tex(str(i),pos(i)[0],-.97,MUTED,25) for i in (-1,0,1)))
        old_ref = Circle(radius=.082,color=MUTED,stroke_width=2,fill_color=PAPER_BG,fill_opacity=1).move_to(pos(.5))
        ref = tex("0.50",pos(.5)[0],-.97,MUTED,23)
        active_input = cards[0][1][0].copy().scale(.68).move_to(pos(1))
        path = arrow(pos(0)+UP*.16,pos(1)+UP*.16,ACCENT_RED)
        history = [tex(f"h_{i+1}=",x-.52,-2, MUTED,30) for i,x in enumerate(xs)]
        samples = [tex(s,x+.48,-2,VALUE_GREEN,32) for x,s in zip(xs,("0.75","0.68","0.61","-0.60"))]
        play(4,.42,FadeOut(prev),FadeOut(current),FadeIn(ticks),FadeIn(old_ref),FadeIn(ref),
             FadeIn(marker),FadeIn(bar),TransformFromCopy(cards[0][1][0],active_input),
             Create(path),FadeIn(VGroup(*history)))
        reading = tex("0.75",5.52,-1.4,VALUE_GREEN)
        play(4,1,h.animate.set_value(.75),FadeIn(reading),FadeIn(samples[0]))

        begin(5)
        retained = tex("a=1-g=0.90",1.66,-.04,VALUE_GREEN,28)
        small_ratio = tex("g=0.10",4.65,-.04,KEY_AMBER,28)
        play(5,.45,frame.animate.move_to(cards[1]).set_color(MUTED),FadeOut(path),FadeOut(old_ref),FadeOut(ref),
             Transform(active_input,cards[1][1][0].copy().scale(.68).move_to(pos(0))),
             delta.animate.set_value(small),Transform(guide,projection(small)),
             Transform(step,step_label(small,r"\ln(10/9)")),Transform(ratio,small_ratio),FadeIn(retained))
        for i,value,label,end in ((1,27/40,"0.68",.7),(2,243/400,"0.61",1)):
            play(5,end,frame.animate.move_to(cards[i]),h.animate.set_value(value),
                 Transform(reading,tex(label,5.52,-1.4,VALUE_GREEN)),FadeIn(samples[i]))

        begin(6)
        pin = DashedLine(pos(243/400)+DOWN*.26,pos(243/400)+UP*.24,color=MUTED,stroke_width=2)
        direction = arrow(pos(243/400)+UP*.17,pos(-1)+UP*.17,QUERY_BLUE)
        play(6,.45,frame.animate.move_to(cards[3]).set_color(QUERY_BLUE),delta.animate.set_value(large),
             Transform(guide,projection(large)),Transform(step,step_label(large,r"\ln 4")),
             Transform(retained,tex("a=0.25",1.66,-.04,VALUE_GREEN,28)),
             Transform(ratio,tex("g=0.75",4.65,-.04,KEY_AMBER,28)),Create(pin),Create(direction),
             Transform(active_input,cards[3][1][0].copy().scale(.68).move_to(pos(-1))))
        play(6,1,h.animate.set_value(-957/1600),Transform(reading,tex("-0.60",5.52,-1.4,VALUE_GREEN)),
             FadeIn(samples[3]))

        begin(7)
        origin = tex("h_2",1.18,-.3,INK,36)
        factors = [tex(s,4.8,y,c) for s,y,c in
                   ((r"0.90\,h_2",.28,MUTED),(r"0.25\,h_2",-.88,QUERY_BLUE))]
        branches = [arrow(origin.get_right(),f.get_left(),f.get_color()) for f in factors]
        self.remove(marker,bar)
        play(7,.32,FadeOut(VGroup(axis,ticks,law,active_input,retained,ratio,reading,pin,direction)),
             FadeOut(VGroup(*samples[2:])),frame.animate.move_to(cards[2]).set_color(MUTED),
             TransformFromCopy(history[1],origin),Create(branches[0]),FadeIn(factors[0]),
             delta.animate.set_value(small),Transform(guide,projection(small)),
             Transform(step,step_label(small,r"\ln(10/9)")))
        white = cards[2].copy()
        play(7,.72,Transform(cards[2],token(xs[2],-1)),Transform(masks[2],tex("m=1",xs[2],2.02,MUTED,26)),
             Transform(windows[2],window(xs[2],1.84)),frame.animate.set_color(QUERY_BLUE),
             Create(branches[1]),FadeIn(factors[1]),delta.animate.set_value(large),
             Transform(guide,projection(large)),Transform(step,step_label(large,r"\ln 4")))
        play(7,1,Transform(cards[2],white),Transform(masks[2],tex("m=0",xs[2],2.02,MUTED,26)),
             Transform(windows[2],window(xs[2],.14)),FadeOut(frame),FadeIn(VGroup(*samples[2:])),
             delta.animate.set_value(small),Transform(guide,projection(small)),
             Transform(step,step_label(small,r"\ln(10/9)")))
        self.wait_until(scene_duration)
