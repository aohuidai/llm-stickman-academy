"""Figure 2 operators, Figure 1 layers, and the quadratic score matrix."""
import json
from pathlib import Path

from manim import *
from academy_ui.theme import *
from academy_ui.components import make_attention_chord, make_formula_card


def point(x, y):
    return np.array([x, y, 0.])


def label(value, x, y, size=21, color=INK, font=SANS_FONT):
    return Text(value, font=font, font_size=size, color=color).move_to(point(x, y))


def box(value, x, y, width, height=.45, fill=CARD_BG, stroke=RULE_LINE, size=21):
    border = RoundedRectangle(width=width, height=height, corner_radius=.08,
                              stroke_color=stroke, stroke_width=1.5,
                              fill_color=fill, fill_opacity=1).move_to(point(x, y))
    name = label(value, x, y, size)
    name.scale(min(1, (width-.18)/name.width, height*.64/name.height))
    return VGroup(border, name)


def wire(*coords, color=MUTED):
    """Orthogonal route with the arrowhead confined to the receiving port."""
    pts = [point(*xy) for xy in coords]
    segments = VGroup(*(Line(a, b, color=color, stroke_width=1.8)
                        for a, b in zip(pts[:-2], pts[1:-1])))
    segments.add(Arrow(pts[-2], pts[-1], buff=0, color=color, stroke_width=2,
                       tip_length=.10, max_tip_length_to_length_ratio=.42))
    return segments


def single_head():
    x = -3.65
    rows = [-1.38, -.58, .22, 1.02, 1.82]
    inputs = VGroup(*(label(s, a, -2.26, 26, c) for s, a, c in
                      zip("QKV", [-4.30, -3.0, -1.9], [QUERY_BLUE, KEY_AMBER, VALUE_GREEN])))
    steps = [inputs]
    for i, (name, y) in enumerate(zip(["MatMul", "Scale", "Mask (opt.)", "SoftMax", "MatMul"], rows)):
        node = box(name, x, y, 2.15)
        if i == 2:
            node[0].set_stroke(opacity=0)
            node.add(DashedVMobject(node[0].copy().set_fill(opacity=0).set_stroke(MUTED, 1.4, 1),
                                    num_dashes=38))
        links = (VGroup(wire((-4.3,-2.06),(-4.3,y-.225),color=QUERY_BLUE),
                        wire((-3,-2.06),(-3,y-.225),color=KEY_AMBER)) if i == 0
                 else wire((x,rows[i-1]+.225),(x,y-.225)))
        if i == 4:
            links.add(wire((-1.9,-2.06),(-1.9,y),(x+1.075,y),color=VALUE_GREEN))
        steps.append(VGroup(links, node))
    return VGroup(*steps)


def multi_head():
    x = 3.25
    layers = VGroup(*(box("Scaled Dot-Product × h", x+i*.058, -.65+i*.059, 3.54,
                          .51, fill=PAPER_BG, stroke="#AB99BE") for i in reversed(range(8))))
    projections = VGroup()
    for dx, s, c in zip([-1.3,0,1.3], "QKV", [QUERY_BLUE,KEY_AMBER,VALUE_GREEN]):
        u = x+dx
        projections.add(label(s,u,-2.34,21,c), wire((u,-2.17),(u,-1.98),color=c),
                        box("Linear",u,-1.77,1.06,.42), wire((u,-1.56),(u,-.91),color=c))
    return VGroup(projections,layers,wire((x,.02),(x,.31)),box("Concat",x,.54,2.35),
                  wire((x,.77),(x,1.00)),(lambda _b, _l: VGroup(_b, _l))(RoundedRectangle(width=2.35,height=.45,corner_radius=.08,stroke_color=RULE_LINE,stroke_width=1.5,fill_color=CARD_BG,fill_opacity=1).move_to(point(x,1.23)),VGroup(Text("Linear (",font=SANS_FONT,font_size=18,color=INK),MathTex(r"W^O",font_size=24,color=INK),Text(")",font=SANS_FONT,font_size=18,color=INK)).arrange(RIGHT,buff=.04).move_to(point(x,1.23))))


def stack(x, names, title, tag_pos=None):
    """One repeated layer. Each sublayer has its own residual into Add & Norm."""
    items = VGroup(label(title,x,1.92,23,font=SERIF_FONT),
                   label("×6", *(tag_pos or (x-1.81, -.25)), 26, MUTED),
                   RoundedRectangle(width=3.02,height=3.84,corner_radius=.14,
                                    stroke_color=RULE_LINE,stroke_width=1.5).move_to(point(x,-.28)))
    centers = np.linspace(-1.72, .78, len(names))
    for i, (name, y) in enumerate(zip(names, centers)):
        entry = y-.32 if i == 0 else centers[i-1]+.72
        items.add(wire((x,entry),(x,y-.19)),
                  wire((x,entry),(x+1.33,entry),(x+1.33,y+.52),(x+1.08,y+.52)),
                  box(name,x,y,2.42,.38,fill="#E8EEE9" if i == 0 else CARD_BG),
                  wire((x,y+.19),(x,y+.34)), box("Add & Norm",x,y+.52,2.16,.36,size=17))
    return items


def causal_mask():
    cells = VGroup()
    for i in range(4):
        for j in range(4):
            x, y = 4.29+.43*j, -.99-.43*i
            banned = j > i
            tile = Square(.43,stroke_color=RULE_LINE,stroke_width=1,
                          fill_color="#993C36" if banned else PAPER_BG,
                          fill_opacity=1).move_to(point(x,y))
            cells.add(tile)
            if banned:
                cells.add(label("−∞",x,y,17,PAPER_BG))
    return VGroup(label("Causal mask",4.94,-.52,20),cells)


def grid_ring(k):
    # Fixed pitch and origin: each new row and column increases both sides.
    coords = [(k,j) for j in range(k+1)] + [(i,k) for i in range(k)]
    return VGroup(*(Square(.31,stroke_color=PAPER_BG,stroke_width=1,
                           fill_color="#A99BB8" if i==j else "#DAD2DF",
                           fill_opacity=1).move_to(point(-5.18+j*.31,1.56-i*.31))
                    for i,j in coords))


class Scene05Synthesis(AcademicScene):
    def construct(self):
        audio = Path(__file__).parent / "output/audio"
        data = json.loads((audio/"narration_timings.json").read_text(encoding="utf8"))
        timing = next(s for s in data["scenes"] if s["scene_id"]=="scene_05_synthesis")
        beats = timing["beats"]
        scene_duration = timing["scene_duration"]

        def begin(index):
            if beats[index]["start"] > self.time:
                self.wait_until(beats[index]["start"])

        def finish(index, *animations):
            self.play_timed(beats[index]["end"], *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in list(grid):
            if line.get_top()[1] < -2.9:
                grid.remove(line)
            elif line.get_bottom()[1] < -2.9:
                line.put_start_and_end_on(point(line.get_x(),-2.90),line.get_end())
        self.add_section_header("EP 01 / SYNTHESIS", "回到 2017 原论文架构")
        self.add_sound(str(audio/timing["audio_path"]))
        begin(0)
        left = single_head()
        title = label("Fig. 2a    Scaled Dot-Product Attention",-3.64,2.64,22,font=SERIF_FONT)
        bands = VGroup(*(Rectangle(width=.29,height=.26,stroke_width=0,fill_color=c,fill_opacity=.80)
                         for c in HEAD_PALETTE)).arrange(RIGHT,buff=.03).move_to(point(3.25,-.15))
        port = VGroup(bands,wire((3.25,.02),(3.25,.44)),VGroup(RoundedRectangle(width=1.16,height=.45,corner_radius=.08,stroke_color=RULE_LINE,stroke_width=1.5,fill_color=CARD_BG,fill_opacity=1).move_to(point(3.25,.69)),MathTex(r"W^O",font_size=26,color=INK).move_to(point(3.25,.69))))
        self.add(port,title)
        finish(0,LaggedStart(*(FadeIn(step,shift=UP*.10) for step in left),lag_ratio=.48))

        begin(1)
        right = multi_head()
        eq = make_formula_card(r"\mathrm{Attention}(Q,K,V)=\mathrm{softmax}\!\left({QK^\top\over\sqrt{d_k}}\right)V",
                               font_size=28).scale_to_fit_width(5.32).move_to(point(3.25,2.13))
        right_title = label("Fig. 2b    Multi-Head Attention",3.25,2.82,21,font=SERIF_FONT)
        eq_num = label("(1)",6.15,2.13,16,MUTED)
        spark = Dot(point(-4.62,-1.38),radius=.065,color="#C78F48")
        self.play(FadeOut(port),FadeIn(right_title),run_time=.45)
        finish(1,LaggedStart(*(FadeIn(item) for item in right),lag_ratio=.32),
               FadeIn(VGroup(eq,eq_num)), MoveAlongPath(spark,Line(spark.get_center(),point(-4.62,1.82))))
        self.remove(spark)

        begin(2)
        enc = stack(-4.02,["Self-Attention","Feed Forward"],"Encoder")
        dec = stack(1.42,["Masked Self-Attention","Cross-Attention","Feed Forward"],"Decoder", tag_pos=(3.28, 1.25))
        mask = causal_mask()
        fig = label("Fig. 1    Transformer",-4.02,2.67,23,font=SERIF_FONT)
        self.play(FadeOut(VGroup(title,left,eq,eq_num,right_title)),FadeIn(fig),
                  ReplacementTransform(right,enc[5]),run_time=1.05)
        self.play(FadeIn(VGroup(*(m for m in enc if m is not enc[5]))),FadeIn(dec),run_time=1.15)
        finish(2,LaggedStart(*(FadeIn(m) for m in mask),lag_ratio=.5))

        begin(3)
        k = wire((-4.13,1.48),(-4.13,1.60),(-1.23,1.60),(-1.23,-.40),(.21,-.40),color=KEY_AMBER)
        v = wire((-3.89,1.48),(-3.89,1.53),(-1.11,1.53),(-1.11,-.55),(.21,-.55),color=VALUE_GREEN)
        q = wire((1.42,-1.02),(1.42,-.66),color=QUERY_BLUE)
        keys = VGroup(label("K",-1.48,.70,20,KEY_AMBER),label("V",-.86,.70,20,VALUE_GREEN),
                      label("Q",1.15,-.85,18,QUERY_BLUE))
        a,b=point(3.34,2.27),point(.52,2.27)
        chord=VGroup(make_attention_chord(a,b,.7,arc_height=.51),
                     Arrow(b+point(.13,.10),b,buff=0,color=HEAD_PLUM,tip_length=.10),
                     label("its",3.62,2.27,23,HEAD_PLUM,font=SERIF_FONT),
                     label("Law",.12,2.27,23,HEAD_PLUM,font=SERIF_FONT))
        finish(3,Create(k),Create(v),Create(q),FadeIn(keys),FadeIn(chord))

        begin(4)
        rings = VGroup(*(grid_ring(i) for i in range(11)))
        initial = label("5 × 5",-3.60,-1.98,24,MUTED)
        area = label("n × n     O(n²)",-3.60,-1.98,26,ACCENT_RED)
        quote = VGroup(*(label(s,0,0,28,font="Georgia") for s in
                         ("“The Law will never be perfect,", "but its application should be just.”"))
                       ).arrange(DOWN,aligned_edge=LEFT,buff=.18).scale_to_fit_width(6.15).move_to(point(2.68,.25))
        self.play(FadeOut(VGroup(enc,dec,mask,fig,k,v,q,keys)),FadeIn(rings[:5]),FadeIn(initial),run_time=.86)
        finish(4,LaggedStart(*(FadeIn(r,shift=point(.09,-.09)) for r in rings[5:]),lag_ratio=.44),
               ReplacementTransform(initial,area),FadeIn(quote))

        begin(5)
        hbm=box("HBM",-3.55,.80,2.40,1.28,fill="#E9E0ED",size=30)
        sram=box("SRAM",-3.55,-1.00,1.48,.58,fill="#DFEBE6",size=22)
        tile = VGroup(*(Square(.16,stroke_width=1,stroke_color=PAPER_BG,fill_color=c,fill_opacity=1)
                        for c in HEAD_PALETTE[:4])).arrange_in_grid(2,2,buff=0).move_to(point(-3.90,.01))
        teaser=label("EP 02 · FlashAttention · 显存墙",2.68,-1.04,21,MUTED)
        cite=box("Vaswani et al., NeurIPS 2017 · arXiv:1706.03762",0,-2.14,8.15,.59,size=22)
        self.play(ReplacementTransform(rings,tile),FadeOut(area),FadeIn(hbm),FadeIn(sram),run_time=.82)
        self.play(tile.animate.shift(DOWN*.55),FadeIn(teaser),run_time=.62)
        self.play(tile.animate.shift(RIGHT*.70),run_time=.34)
        self.play(tile.animate.shift(UP*.55),FadeIn(cite),run_time=.68)
        self.play(FadeOut(tile),run_time=.30)
        self.wait_until(scene_duration)
