"""Freeze the first eviction, then follow the first key across two diagnostics."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, BraceBetweenPoints, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut,
    LEFT, Line, MathTex, Polygon, Rectangle, ReplacementTransform, RIGHT,
    SurroundingRectangle, Text, Transform, UP, VGroup, VMobject,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def point(x, y):
    return np.array([x, y, 0.])


def label(value, size=26, color=INK):
    return Text(value, font=SANS_FONT, font_size=size, color=color)


def math(tex, size=32, color=INK):
    return MathTex(tex, font_size=size, color=color)


def path(points, color, width=3):
    return VMobject().set_points_as_corners([point(*xy) for xy in points]).set_stroke(color, width)


def block(w, h, color, opacity=1):
    return Rectangle(width=w, height=h, stroke_width=1, stroke_color=PAPER_BG,
                     fill_color=color, fill_opacity=opacity)


class Scene02FirstEviction(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_first_eviction")
        beats = scene["beats"]
        scene_duration = scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            b = beats[i]
            self.play_timed(b["start"] + fraction * (b["end"] - b["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 35 / 02", "首列逐出")
        badge = make_paper_badge("Xiao et al.  /  ICLR 2024").shift(LEFT*.25 + UP*.20)

        def heading(fig, details):
            return VGroup(label(f"图 {fig}", 26), math(details), label("示例", 22, MUTED)
                          ).arrange(RIGHT, buff=.4).move_to(point(-5.8, 2.63), aligned_edge=LEFT)

        title = heading(3, r"20\mathrm{K}\quad C=2048")
        model = label("Llama-2-7B", 23, MUTED).move_to(point(5.8, 2.63), aligned_edge=RIGHT)
        # Both tracks use the same linear text-position axis.
        left, right = -5.8, 5.8
        cut = left + (right-left)*2048/20000
        rail = Line(point(left, 1.16), point(right, 1.16), color=RULE_LINE)
        columns = VGroup()
        for x in np.linspace(cut, right-.18, 18):
            columns.add(VGroup(block(.36,.20,KEY_AMBER,.35), block(.36,.20,VALUE_GREEN,.35))
                        .arrange(DOWN,buff=.025).move_to(point(x,1.47)))
        first = VGroup(block(.40,.20,KEY_AMBER), block(.40,.20,VALUE_GREEN)
                       ).arrange(DOWN,buff=.025).move_to(point(left+.23,1.47))
        first.add(math("x_0",26).next_to(first,UP,buff=.09))
        head = Dot(point(cut-.4,1.15),color=QUERY_BLUE,radius=.09)
        marker = DashedLine(point(cut,2.12),point(cut,-1.58),color=ACCENT_RED,stroke_width=2)
        axes = VGroup(Line(point(left,-1.58),point(right,-1.58),color=MUTED),
                      Line(point(left,-1.58),point(left,.45),color=MUTED),
                      math("t=C",27,ACCENT_RED).move_to(point(cut,-1.91)),
                      math("t",27).move_to(point(right,-1.9)),
                      label("PPL（趋势）",24).move_to(point(left,.73),aligned_edge=LEFT),
                      label("PG19",23,MUTED).move_to(point(right,1.99),aligned_edge=RIGHT))
        low = path([(left,-1.31),(left+.34,-1.23),(cut-.43,-1.29),(cut,-1.24)],INK)
        high = path([(cut,-1.24),(cut+.16,-.96),(cut+.29,.17),(cut+.76,.31),
                     (0,.21),(2.2,.38),(4.1,.26),(right,.34)],ACCENT_RED,4)
        begin(0)
        self.add(badge,title,model,rail,columns,first,axes)
        play(0,.8,Create(marker),Create(low),FadeIn(head))
        begin(1)
        play(1,.27,head.animate.move_to(point(cut,1.15)))
        play(1,.87,FadeOut(first,shift=DOWN*.4),Create(high),head.animate.move_to(point(right,1.15)))
        begin(2)
        play(2,.42,head.animate.move_to(point(cut-.4,1.15)),FadeOut(high),FadeIn(first,shift=UP*.35))
        side = 4.1
        step = side/16
        x0, top = -4.95, 2.13
        bottom = top-side
        row = Rectangle(width=side,height=step,color=QUERY_BLUE,stroke_width=3
                        ).move_to(point(x0+side/2,bottom+step/2)).set_z_index(1)
        short = heading(2,r"256\times16")
        play(2,.91,Transform(title,short),ReplacementTransform(marker,row),
             FadeOut(VGroup(axes,rail,head,first,columns,low)))

        def matrix(layer):
            cells = VGroup()
            for i in range(16):
                for j in range(i+1):
                    local = np.exp(-(i-j)/(1.1 if layer==0 else 2.0))
                    strength = .17 + .77*local
                    if layer==9:
                        strength = .15+.23*local+.60*(j==0)
                    cells.add(block(step,step,INK,strength).move_to(
                        point(x0+(j+.5)*step,top-(i+.5)*step)))
            return cells

        sheet = block(side,side,PAPER_BG).move_to(point(x0+side/2,top-side/2))
        cells = matrix(0)
        axis = VGroup(Arrow(point(x0-.20,top),point(x0-.20,bottom),buff=0,color=MUTED,tip_length=.13),
                      Arrow(point(x0,bottom-.17),point(x0+side,bottom-.17),buff=0,color=MUTED,tip_length=.13),
                      math("i",27).move_to(point(x0-.52,.10)),
                      math("j",27).move_to(point(x0+side+.23,bottom-.17)))
        legend = VGroup(label("平均 logit",28),VGroup(*(block(.38,.23,INK,a) for a in
                       np.linspace(.17,.94,8))).arrange(RIGHT,buff=.025)).arrange(DOWN,aligned_edge=LEFT)
        legend.move_to(point(2.67,.28))
        def layer_tag(n):
            return math(fr"L={n},\quad H=0",36).next_to(legend,UP,buff=.40,aligned_edge=LEFT)
        layer = layer_tag(0)
        begin(3)
        play(3,.8,FadeIn(sheet),FadeIn(cells),Create(axis),FadeIn(legend))
        band = Polygon(*(point(x,y) for x,y in [(x0,top),(x0+side,bottom),
                        (x0+side-2*step,bottom),(x0,top-2*step)]),
                        color=QUERY_BLUE,stroke_width=2)
        begin(4)
        play(4,.32,FadeOut(row),Create(band),FadeIn(layer))
        play(4,.86,Transform(cells,matrix(1)),Transform(layer,layer_tag(1)))
        gold = Line(point(x0,top),point(x0,bottom),color=KEY_AMBER,stroke_width=5)
        zero = math("0",25,KEY_AMBER).next_to(axis[1].get_start()+RIGHT*step/2,DOWN,buff=.07)
        begin(5)
        play(5,.48,FadeOut(band),Transform(cells,matrix(9)),Transform(layer,layer_tag(9)))
        play(5,.90,Create(gold),FadeIn(zero))
        def token(tex,color):
            glyph = math(tex,39,color)
            box = Rectangle(width=1.35,height=.86,color=color,fill_color=CARD_BG,fill_opacity=1)
            return VGroup(box,glyph)
        key = token("k_0",KEY_AMBER).move_to(point(-5.05,.42))
        query = token("q_{4095}",QUERY_BLUE).move_to(point(-.74,.42))
        dots = math(r"\cdots",40,MUTED).move_to(point(-2.88,.42))
        arrow = Arrow(query.get_left()+DOWN*.66,key.get_right()+DOWN*.66,buff=0,
                      color=QUERY_BLUE,tip_length=.16)
        ruler = VGroup(Line(point(1.38,.12),point(5.58,.12),color=INK))
        for x,tex in zip([1.38,3.48,5.58],["0",r"\tfrac12","1"]):
            tick = Line(point(x,-.01),point(x,.24),color=INK)
            ruler.add(tick,math(tex,30).next_to(tick,DOWN,buff=.15))
        bracket = BraceBetweenPoints(point(3.48,.37),point(5.58,.37),direction=UP,color=HEAD_PLUM)
        caption = label("层均值（常见）",24,HEAD_PLUM).next_to(bracket,UP,buff=.16)
        quantity = math(r"\mathrm{softmax}",28).next_to(ruler,DOWN,buff=.32)
        begin(6)
        play(6,.36,FadeOut(VGroup(sheet,cells,axis,legend,layer,zero)),
             ReplacementTransform(gold,key),Transform(title,heading(12,r"256\times4096")))
        play(6,.9,FadeIn(query),FadeIn(dots),Create(arrow),Create(ruler),FadeIn(quantity),
             Create(bracket),FadeIn(caption))
        outline = SurroundingRectangle(key,buff=.065,color=HEAD_PLUM,stroke_width=4)
        sink = label("attention sink",30,HEAD_PLUM).next_to(outline,UP,buff=.22)
        pulse = Dot(arrow.get_start(),radius=.075,color=HEAD_PLUM)
        begin(7)
        play(7,.29,pulse.animate.move_to(arrow.get_end()))
        play(7,.55,FadeOut(pulse),Create(outline),FadeIn(sink))
        play(7,.94,FadeOut(VGroup(query,dots,arrow,ruler,quantity,bracket,caption)),
             VGroup(key,outline,sink).animate.shift(LEFT*.25+DOWN*.64))
        self.wait_until(scene_duration)
