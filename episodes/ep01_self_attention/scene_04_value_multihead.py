"""Value aggregation and layer-five encoder attention in Vaswani et al. (2017)."""
import json
from pathlib import Path

import numpy as np
from manim import *
from academy_ui.theme import *
from academy_ui.components import make_attention_chord, make_paper_badge, make_prob_bars


def pt(x, y):
    return np.array([x, y, 0.])


def label(s, x, y, size=25, color=INK, font=SANS_FONT):
    return Text(s, font=font, font_size=size, color=color).move_to(pt(x, y))


def strip(width, height, color, opacity=1):
    return Rectangle(width=width, height=height, stroke_width=0,
                     fill_color=color, fill_opacity=opacity)


def title(s):
    return label(s, 0, 2.56, 32, font=SERIF_FONT).align_to(pt(-6.15, 0), LEFT)


def tokens(s, highlights):
    row = VGroup(*(label(word, 0, 0, 30, highlights.get(word, INK), SERIF_FONT)
                   for word in s.split())).arrange(RIGHT, buff=.19)
    return row.scale_to_fit_width(12.1).move_to(DOWN*.3)


class Scene04ValueMultihead(AcademicScene):
    def construct(self):
        audio = Path(__file__).parent / "output/audio"
        scenes = json.loads((audio / "narration_timings.json").read_text("utf8"))["scenes"]
        timing = next(s for s in scenes if s["scene_id"] == "scene_04_value_multihead")
        starts = {b["beat_id"]: b["start"] for b in timing["beats"]}
        scene_duration = timing["scene_duration"]

        def beat(n):
            start = starts[f"4.{n:02}"]
            if start > self.time + .04:
                self.wait_until(start)

        self.add_paper_backdrop(show_grid=True)
        self.add_section_header("EP 01 / MULTI-HEAD", "值的语义流动与八头并行")
        self.add(make_paper_badge("Vaswani et al., 2017 · Fig. 3 & Fig. 4").shift(LEFT*.20+UP*.04))
        self.add_sound(str(audio / timing["audio_path"]))

        beat(1)
        heading = title("值的加权和")
        example = label("示例", -2.87, 2.56, 19, MUTED)
        formula = label("softmax(log w) = w", -3.53, 1.71, 27, font=MONO_FONT)
        names = ["Law", "application", "its", "其余 22 项"]
        weights = [.68, .14, .11, .07]
        values = [(2, 0), (1, 1), (0, 0), (0, 1)]
        ys = [1.04, .27, -.50, -1.27]
        words = VGroup(*(label(s, 0, y, 23).align_to(pt(-6.05, 0), LEFT)
                         for s, y in zip(names, ys)))
        bars = VGroup(*(strip(2.7*w, .13, VALUE_GREEN).move_to(pt(-3.85, y), LEFT)
                        for w, y in zip(weights, ys)))
        note = label("其余词位各占 0.07 / 22", -4.25, -2.06, 20, MUTED)
        previous = make_prob_bars(["Law","never","perfect","but","its"],
                                  [.69615,.01000,.04115,.08345,.16925], width=3.6)
        self.add(previous)
        self.play(previous.animate.scale(.26).move_to(pt(-5.5, 2.55)), run_time=.6)
        self.play(FadeOut(previous), FadeIn(VGroup(heading, example, formula, words, note)),
                  LaggedStartMap(FadeIn, bars), run_time=1.35)

        beat(2)
        sink = label("its", -.95, -.5, 27, QUERY_BLUE)
        flows = VGroup()
        for i, y in enumerate(ys):
            start, end = pt(-3.81, y), sink.get_left() + LEFT*.06
            if i == 2:
                flow = CubicBezier(sink.get_bottom(), pt(-.3,-1.45), pt(-.28,.38), sink.get_top())
            else:
                flow = CubicBezier(start, start+RIGHT*1.2, end+LEFT, end)
            flows.add(flow.set_stroke(VALUE_GREEN, 1+6*weights[i]))
        outline = flows[0].copy().set_stroke(ACCENT_RED, 8)
        self.play(FadeIn(sink), Create(outline), ReplacementTransform(bars, flows), run_time=1.6)
        beat(3)
        numbers = VGroup(*(label(f"{w:.2f}", -3.99, y+.19, 21, VALUE_GREEN, MONO_FONT)
                           for w,y in zip(weights,ys)))
        self.play(LaggedStartMap(FadeIn, numbers, lag_ratio=.5), run_time=2.35)

        beat(4)
        axes = Axes(x_range=[-.2,2.22,.5], y_range=[-.34,1.28,.5], x_length=5.08,
                    y_length=3.40, tips=False, axis_config=dict(color=MUTED,stroke_width=1.5,
                    tick_size=.05)).move_to(pt(3.45,.20))
        pos = axes.c2p
        origin = pos(0,0)
        law = pos(2,0)
        caption = label("二维值平面", 3.3, 2.14, 23)
        refs = VGroup(Dot(law,.072,color=ACCENT_RED),
                      label("Law (2, 0)", law[0]-.14,law[1]-.35,20,ACCENT_RED),
                      label("its (0, 0)",origin[0]+.16,origin[1]-.35,20,QUERY_BLUE))
        coords = VGroup(*(label(str(v), -1.8,y,22,MUTED,MONO_FONT) for v,y in zip(values,ys)))
        self.play(FadeOut(VGroup(flows,outline,sink)),FadeIn(VGroup(axes,refs,coords,caption)),
                  numbers.animate.shift(DOWN*.19),run_time=.80)
        points = np.cumsum(np.array(values)*np.array(weights)[:,None],axis=0)
        segments = VGroup()
        start = origin
        for i in (0,1,3):
            end = pos(*points[i])
            segments.add(Arrow(start,end,buff=0,color=VALUE_GREEN,stroke_width=4,
                               max_tip_length_to_length_ratio=.33,tip_length=.13))
            start = end
        cross = VGroup(Line(LEFT*.1,RIGHT*.1),Line(DOWN*.1,UP*.1)).set_stroke(INK,2).move_to(end)
        result = label("(1.50, 0.21)",end[0]-.25,end[1]+.42,21,VALUE_GREEN,MONO_FONT)
        ring = Circle(radius=.095,color=QUERY_BLUE,stroke_width=2).move_to(origin)
        mover = Dot(origin,.075,color=QUERY_BLUE).set_z_index(3)
        self.add(ring,mover)
        for i,seg in zip((0,1,3),segments):
            self.play(Indicate(coords[i],color=VALUE_GREEN),GrowArrow(seg),run_time=.68)
        self.play(FadeIn(VGroup(cross,result)),run_time=.45)
        beat(5)
        guide = DashedLine(end,law,color=MUTED,dash_length=.09,stroke_width=2)
        self.play(mover.animate.move_to(end),run_time=2.2)
        self.play(Create(guide),run_time=.65)
        example_page = VGroup(heading,example,formula,words,note,numbers,axes,refs,coords,
                              caption,segments,cross,result,ring,mover,guide)

        beat(6)
        model = title("基础模型")
        full = VGroup(strip(9.6,.43,INK),label("X     d_model = 512",0,0,23,PAPER_BG,MONO_FONT))
        full.move_to(UP*1.68)
        # Keep the original head order, with plum assigned to head 5.
        colors = [HEAD_PALETTE[i] for i in (1,2,3,4,0,5,6,7)]
        heads, branches, dots = VGroup(),VGroup(),VGroup()
        for i,color in enumerate(colors):
            x = (i-3.5)*1.20
            branches.add(Line(full.get_bottom(),pt(x,.52),color=color,stroke_width=2))
            heads.add(VGroup(strip(1.10,.52,color),label(f"H{i+1}",0,0,22,PAPER_BG)).move_to(pt(x,.22)))
            dots.add(label("Q  K  V",x,-.38,18,color,MONO_FONT))
        dims = MathTex(r"h = 8,\qquad d_k = d_v = 64", font_size=34, color=INK).move_to(pt(0, -1.12))
        self.play(FadeOut(example_page),FadeIn(VGroup(model,full)),run_time=.7)
        self.play(Create(branches),LaggedStartMap(FadeIn,heads),FadeIn(dots),run_time=1.55)
        self.play(FadeIn(dims),run_time=.55)
        beat(7)
        brace = BraceBetweenPoints(pt(-4.8,-.62),pt(4.8,-.62),direction=DOWN,color=MUTED)
        total = label("8 × 64 = 512",0,-1.33,27,font=MONO_FONT)
        cost = label("8 × n² × 64  =  n² × 512",0,-1.97,22,MUTED,MONO_FONT)
        products = VGroup(*(label("QKᵀ",h.get_x(),-.40,20,c,MONO_FONT) for h,c in zip(heads,colors)))
        self.play(ReplacementTransform(dots,products),FadeOut(dims),Create(brace),
                  FadeIn(total),run_time=1.1)
        self.play(FadeIn(cost),run_time=.65)
        model_page = VGroup(model,full,heads,branches,products,brace,total,cost)

        beat(8)
        fig4 = title("Figure 4   /   第 5 层")
        row4 = tokens("The Law will never be perfect , but its application should be just",
                      {"its":HEAD_PLUM,"Law":HEAD_PLUM})
        arcs4, keys = VGroup(), VGroup()
        for i,(color,height) in enumerate(((HEAD_PLUM,1.9),("#A279CF",1.29))):
            arcs4.add(make_attention_chord(row4[8].get_top()+UP*.08,row4[1].get_top()+UP*.08,
                                           .90,color,height))
            key = VGroup(strip(.52,.065,color), label(f"Head {i+5}",0,0,21,color)).arrange(RIGHT,buff=.15)
            keys.add(key)
        keys.arrange(RIGHT,buff=.62).move_to(DOWN*1.31)
        self.play(FadeOut(model_page),FadeIn(VGroup(fig4,row4,keys)),run_time=.8)
        self.play(LaggedStartMap(Create,arcs4,lag_ratio=.26),run_time=1.8)

        beat(9)
        fig3 = title("Figure 3   /   第 5 层")
        context = label("… passed new laws since 2009",0,1.87,23,MUTED,SERIF_FONT).align_to(fig3,LEFT)
        row3 = tokens("making the registration or voting process more difficult .",
                      {"making":QUERY_BLUE,"more":INK,"difficult":INK})
        # Opacities of the two target columns in making_more_difficult5_new.pdf.
        strengths = [(134,116),(220,16),(96,153),(41,213),(9,43),(0,250),(0,0),(207,41)]
        chords, blocks = VGroup(), VGroup()
        for i,(pair,color) in enumerate(zip(strengths,colors)):
            for j,alpha in enumerate(pair):
                target = row3[6+j]
                block = strip(target.width,.105,color,max(.035,alpha/255)).move_to(
                    pt(target.get_x(),-.80-.14*i))
                blocks.add(block)
                if alpha:
                    chords.add(make_attention_chord(row3[0].get_top()+UP*.09,
                        target.get_top()+UP*.09,alpha/255,color,.54+.15*i+.14*j
                    ).set_stroke(opacity=alpha/255))
        self.play(FadeOut(VGroup(keys,row4)),ReplacementTransform(fig4,fig3),
                  FadeIn(VGroup(context,row3)),run_time=.65)
        self.play(FadeOut(arcs4),LaggedStartMap(Create,chords,lag_ratio=.10),
                  FadeIn(blocks),run_time=2.0)
        beat(10)
        frames = VGroup(*(SurroundingRectangle(g,buff=.075,color=c,stroke_width=2)
                          for g,c in ((row3[0],QUERY_BLUE),(row3[6:8],VALUE_GREEN))))
        self.play(LaggedStartMap(Create,frames,lag_ratio=.8),run_time=1.5)

        beat(11)
        final_title = title("its   /   多头输出")
        cells = VGroup(*(VGroup(strip(1.12,.54,c),label("64",0,0,22,PAPER_BG,MONO_FONT))
                         for c in colors)).arrange(RIGHT,buff=.26).move_to(UP*1.42)
        concat = label("Concat",0,.89,20,MUTED,MONO_FONT)
        projection = VGroup(Arrow(pt(0,.65),pt(0,-.72),buff=0,color=MUTED,stroke_width=2),
                            MathTex(r"W^O",color=INK,font_size=32).move_to(pt(.60,.02)))
        output = VGroup(strip(8.96,.54,VALUE_GREEN),label("its     1 × 512",0,0,25,PAPER_BG,MONO_FONT)).move_to(DOWN*1.1)
        self.play(FadeOut(VGroup(fig3,context,row3,chords,blocks,frames)),FadeIn(final_title),
                  LaggedStartMap(FadeIn,cells),run_time=.85)
        self.play(cells.animate.arrange(RIGHT,buff=0).move_to(UP*1.42),FadeIn(concat),run_time=.95)
        self.play(Create(projection),run_time=.7)
        self.play(TransformFromCopy(cells,output),run_time=.95)
        self.wait_until(scene_duration)
