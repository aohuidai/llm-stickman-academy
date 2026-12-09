"""From the selective scan to the Mamba block (Figure 3 and Table 1)."""
import json
from pathlib import Path

from manim import (
    Arrow, Circle, Create, CubicBezier, DashedLine, Dot, DOWN, FadeIn, FadeOut,
    GrowFromEdge, LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform,
    RIGHT, RoundedRectangle, Square, SurroundingRectangle, Text, Transform,
    TransformFromCopy, Triangle, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def label(value, size=25, color=INK):
    return Text(value, font=SANS_FONT, font_size=size, color=color)


def node(value, x, y, w, color=INK, h=.56):
    box = RoundedRectangle(width=w, height=h, corner_radius=.09, stroke_width=1.6,
                           color=color, fill_color=CARD_BG, fill_opacity=1)
    title = label(value, 23, color)
    title.scale(min(1, (w-.14)/title.width))
    return VGroup(box, title).move_to((x, y, 0))


def arrow(start, end, color=MUTED):
    return Arrow(start, end, buff=.025, color=color, stroke_width=2.3,
                 max_tip_length_to_length_ratio=.24, tip_length=.12)


class Scene05MambaBlock(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_mamba_block")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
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
        self.add_section_header("EP 09 / 05", "从选择性扫描到模块")
        badge = make_paper_badge("Gu & Dao, 2023  /  Fig. 3").shift(LEFT*.22 + UP*.10)
        self.add(badge)

        red = Square(.29, color=ACCENT_RED, fill_opacity=1)
        blue = Triangle(color=QUERY_BLUE, fill_opacity=1).scale_to_fit_height(.34)
        blank = Square(.32, color=RULE_LINE, fill_color=PAPER_BG, fill_opacity=1)
        tokens = VGroup(red, blank, blank.copy(), blue).arrange(RIGHT, buff=.65).move_to((-3, 2.1, 0))
        slots = VGroup(*(RoundedRectangle(width=.66, height=.55, corner_radius=.07,
                       color=MUTED, stroke_width=1.5) for _ in range(2))).arrange(RIGHT, buff=.12)
        slots.move_to((-2.9, -2.04, 0))
        target = label("示例目标", 22, MUTED).next_to(slots, LEFT, buff=.25)

        tree = VGroup()
        for i in range(4):
            tree.add(Line((i*.57, .65, 0), ((i//2)*1.14+.285, 0, 0), color=VALUE_GREEN))
        for x in [.285, 1.425]:
            tree.add(Line((x, 0, 0), (.855, -.55, 0), color=VALUE_GREEN))
        tree.add(*(Dot((i*.57, .65, 0), radius=.085, color=VALUE_GREEN) for i in range(4)))
        tree.add(label("SRAM", 22, MUTED).next_to(tree, DOWN, buff=.12))
        tree.move_to((1.75, .9, 0))
        ssm = node("SSM", 1.45, 1.15, 1.08, VALUE_GREEN)
        begin(0)
        play(0, .34, FadeIn(tokens), FadeIn(tree), FadeIn(slots), FadeIn(target))
        inlet = tokens.copy().arrange(RIGHT, buff=.11).move_to((-5.49, .38, 0))
        play(0, 1, ReplacementTransform(tree, ssm), Transform(tokens, inlet))

        main = node("投影", -3.70, 1.15, 1, QUERY_BLUE)
        gate = node("投影", -3.70, -.40, 1, HEAD_PLUM)
        conv = node("短卷积", -1.91, 1.15, 1.23, QUERY_BLUE)
        silu = node("SiLU", -.25, 1.15, 1, QUERY_BLUE)
        branches = VGroup(Line((-4.55, -.40, 0), (-4.55, 1.15, 0), color=MUTED),
                          Line(tokens.get_right(), (-4.55, .38, 0), color=MUTED))
        for op in (main, gate):
            branches.add(arrow((-4.55, op.get_y(), 0), op.get_left()))
        chain = VGroup(*(arrow(a.get_right(), b.get_left()) for a,b in
                         [(main,conv), (conv,silu), (silu,ssm)]))
        samples = inlet.copy().scale(.91).next_to(conv, UP, buff=.42)
        window = SurroundingRectangle(samples[:2], buff=.055, color=KEY_AMBER)
        expand = MathTex(r"D\to 2D", color=MUTED, font_size=26).next_to(main, UP, buff=.25)
        begin(1)
        play(1, .38, Create(branches), FadeIn(main), FadeIn(gate), FadeIn(expand))
        play(1, .70, TransformFromCopy(tokens, samples), Create(chain), FadeIn(conv),
             FadeIn(silu), Create(window))
        play(1, 1, window.animate.move_to(samples[2:].get_center()))

        gate_act = node("SiLU", -.25, -.40, 1, HEAD_PLUM)
        product = MathTex(r"\odot", color=INK, font_size=44).move_to((3.28, .37, 0))
        out = node("投影", 4.56, .37, .94)
        plus = MathTex("+", color=INK, font_size=38).move_to((5.95, .37, 0))
        shrink = MathTex(r"2D\to D", color=MUTED, font_size=26).next_to(out, UP, buff=.27)
        channels = VGroup(*(VGroup(*(Square(.17, color=c, fill_opacity=.65)
            for c in (QUERY_BLUE, KEY_AMBER, VALUE_GREEN))).arrange(RIGHT, buff=.04)
            .move_to((2.52, y, 0)) for y in (1.15, -.4)))
        merge = VGroup(arrow(gate.get_right(), gate_act.get_left(), HEAD_PLUM),
                       arrow(gate_act.get_right(), channels[1].get_left(), HEAD_PLUM),
                       arrow(ssm.get_right(), channels[0].get_left(), VALUE_GREEN),
                       *(arrow(row.get_right(), product.get_center(), MUTED) for row in channels))
        post = VGroup(arrow(product.get_right(), out.get_left()), arrow(out.get_right(), plus.get_left()))
        bypass = CubicBezier((-5.5,.12,0), (-5.5,-1.95,0), (5.95,-1.95,0),
                             (5.95,-.18,0), color=MUTED, stroke_width=2)
        tip = arrow(bypass.get_end(), plus.get_bottom())
        begin(2)
        play(2,.40, FadeIn(gate_act), Create(merge), FadeIn(channels), FadeIn(product))
        play(2,.65, LaggedStart(*(TransformFromCopy(VGroup(channels[0][i], channels[1][i]),
                            product.copy().set_opacity(0)) for i in range(3)), lag_ratio=.35))
        play(2,1, Create(post), FadeIn(out), FadeIn(shrink), FadeIn(plus), Create(bypass), Create(tip))

        module = VGroup(tokens, main, gate, branches, chain, conv, silu, samples, window,
                        expand, gate_act, channels, merge, product, post, out, shrink, plus, bypass, tip)
        title = node("Mamba", -5.06, 2.34, 2, VALUE_GREEN)
        rows = VGroup(node("S4",-5.06,1.02,1.42,KEY_AMBER),node("S6",-5.06,-.08,1.42,VALUE_GREEN))
        task = VGroup(label("选择性复制"), MathTex("L=4096",font_size=32,color=INK),
                      label("目标"), MathTex("16",font_size=32,color=INK)).arrange(RIGHT,buff=.32)
        task.move_to((.78,2.34,0))
        x0, length = -3.84, 9.56
        axis = VGroup(Line((x0,-.66,0),(x0+length,-.66,0),color=MUTED))
        for pct in (0,25,50,75,100):
            x = x0+length*pct/100
            tick = Line((x,-.66,0),(x,-.75,0),color=MUTED)
            axis.add(tick, MathTex(fr"{pct}\%",font_size=22,color=MUTED).next_to(tick,DOWN,buff=.08))
        tracks = VGroup(*(Rectangle(width=length,height=.55,stroke_width=0,fill_color=CARD_BG,
                                 fill_opacity=1).move_to((x0+length/2,row.get_y(),0)) for row in rows))
        begin(3)
        play(3,.48, ReplacementTransform(module,title), ReplacementTransform(ssm,rows),
             slots.animate.scale(.86), Transform(badge,make_paper_badge("Gu & Dao, 2023  /  Table 1").shift(LEFT*.22+UP*.10)))
        play(3,1, FadeIn(task), Create(axis), FadeIn(tracks))

        bars = VGroup()
        values = VGroup()
        guide = DashedLine(slots.get_top(),(slots.get_x(),-1.23,0),color=MUTED,stroke_width=1.5)
        for i,(pct,color) in enumerate([(56.4,KEY_AMBER),(99.8,VALUE_GREEN)]):
            bar = Rectangle(width=length*pct/100,height=.55,stroke_width=0,fill_color=color,
                            fill_opacity=1).align_to(tracks[i],LEFT).set_y(rows[i].get_y())
            number = MathTex(fr"{pct}\%",font_size=30,color=PAPER_BG).move_to(bar)
            number.align_to(bar,RIGHT).shift(LEFT*.14)
            bars.add(bar)
            values.add(number)
            begin(4+i)
            play(4+i,.69,GrowFromEdge(bar,LEFT))
            if i == 0:
                play(4,1,FadeIn(number),Create(guide))
            else:
                token = red.copy().move_to(slots[0])
                triangle = blue.copy().move_to(slots[1])
                play(5,1,FadeIn(number),LaggedStart(FadeIn(token),FadeIn(triangle),lag_ratio=.75))

        layers = VGroup(*(node(name,-1.6,y,3.9,color,.59) for name,y,color in [
            ("Mamba",-1.56,VALUE_GREEN),("MHA",-.52,QUERY_BLUE),
            ("Mamba",.52,VALUE_GREEN),("MHA",1.56,QUERY_BLUE)]))
        history = inlet.copy().move_to((3.18,.5,0))
        hist_label = label("历史",22,MUTED).next_to(history,UP,buff=.28)
        arcs = VGroup(*(CubicBezier(layer.get_right(),layer.get_right()+RIGHT*1.1,
                      cell.get_center()+dy,cell.get_center()+dy*.23,color=QUERY_BLUE,
                      stroke_width=2) for layer,cell,dy in [(layers[1],history[0],DOWN),(layers[3],history[2],UP)]))
        stack_title = label("交替堆叠",30).move_to((-1.6,2.54,0))
        begin(6)
        play(6,.36,FadeOut(VGroup(rows,title,task,axis,tracks,slots,target,triangle,guide,values)),
             ReplacementTransform(bars[0],layers[:2]),ReplacementTransform(bars[1],layers[2:]),
             FadeIn(history),FadeIn(hist_label),FadeIn(stack_title),
             Transform(badge,make_paper_badge("Gu & Dao, 2023  /  Architecture").shift(LEFT*.22+UP*.10)),
             token.animate.move_to((-3.04,-1.56,0)))
        for j,f in enumerate((.56,.75,1),1):
            animations = [token.animate.set_y(layers[j].get_y())]
            if j%2:
                animations.append(Create(arcs[j//2]))
            play(6,f,*animations)

        router = node("路由",-2.64,.16,1.46,HEAD_PLUM)
        experts = VGroup(*(node(f"专家 {i+1}", .24+(i%4)*1.67, 1.18 if i<4 else -.89,
                                1.35,MUTED,.69) for i in range(8)))
        next_ep = VGroup(label("EP 10",25,MUTED),label("Mixtral",38)).arrange(RIGHT,buff=.30)
        next_ep.move_to((-3.87,2.22,0))
        begin(7)
        play(7,.30,FadeOut(VGroup(layers,history,hist_label,arcs,stack_title,badge)),
             token.animate.move_to((-4.44,.16,0)))
        play(7,.61,FadeIn(next_ep),FadeIn(router),Create(arrow(token.get_right(),router.get_left())),
             LaggedStart(*(FadeIn(expert) for expert in experts),lag_ratio=.06))
        routes = VGroup()
        for dest,direction in [(experts[1],DOWN),(experts[6],UP)]:
            end = dest.get_edge_center(direction)
            bend = (end[0],.16,0)
            routes.add(Line(router.get_right(),bend,color=HEAD_PLUM,stroke_width=2),
                       arrow(bend,end,HEAD_PLUM))
        play(7,1,Create(routes),*(experts[i][0].animate.set_fill(HEAD_PLUM,.16).set_stroke(HEAD_PLUM,2.8)
                                 for i in (1,6)))
        self.wait_until(scene_duration)
