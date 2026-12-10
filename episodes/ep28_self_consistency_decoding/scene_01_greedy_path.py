"""A greedy continuation misreads the scope of a single subtraction."""
import json
from pathlib import Path

from manim import (
    Brace, Circle, Create, DashedLine, DOWN, FadeIn, FadeOut, GrowFromEdge,
    LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT,
    RoundedRectangle, SurroundingRectangle, Text, Transform, TransformFromCopy,
    UP, VGroup, VMobject, there_and_back,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, INK, KEY_AMBER, MUTED, QUERY_BLUE, RULE_LINE,
    SANS_FONT,
)


class Scene01GreedyPath(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_greedy_path")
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

        def math(tex, x, y, color=INK, size=39):
            return MathTex(tex, font_size=size, color=color).move_to((x, y, 0))

        def label(word, x, y, color=MUTED):
            return Text(word, font=SANS_FONT, font_size=22, color=color).move_to((x, y, 0))

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 28", "一条贪心路径")
        badge = make_paper_badge("Wang et al., 2023").shift(LEFT*.23 + UP*.12)
        card = RoundedRectangle(width=3.16, height=3.30, corner_radius=.12,
                                color=RULE_LINE, stroke_width=1.6,
                                fill_color="#EAE2D2", fill_opacity=1).move_to((-4.76,.55,0))
        example = label("示例", -5.83, 1.80, KEY_AMBER)
        boxes, pencils = VGroup(), VGroup()
        for x in (-5.67, -4.76, -3.85):
            boxes.add(VMobject(color=INK, stroke_width=2.6).set_points_as_corners([
                (x-.40,.88,0),(x-.40,.34,0),(x+.40,.34,0),(x+.40,.88,0)]))
            pencils.add(VGroup(*(Line((x-.30+j*.085,.42,0),(x-.30+j*.085,1.20,0),
                                     color=KEY_AMBER, stroke_width=3) for j in range(8))))
        given = pencils[0][:5]
        begin(0)
        self.add(card, example, badge)
        play(0,.43,Create(boxes),LaggedStart(*(Create(row) for row in pencils),lag_ratio=.18))
        play(0,.72,given.animate.shift(DOWN*.98).set_color(QUERY_BLUE))
        brace = Brace(given, RIGHT, buff=.10, color=QUERY_BLUE)
        minus = math("-5",0,0,QUERY_BLUE,29).next_to(brace,RIGHT,buff=.10)
        play(0,.94,Create(brace),FadeIn(minus))
        question = VGroup(card,example,boxes,pencils,brace,minus)

        begin(1)
        play(1,.35,question.animate.scale(.96).move_to((-4.76,1.10,0)))
        root = math("=", -2.14,.65)
        field = RoundedRectangle(width=1.02,height=.75,corner_radius=.08,
                                 color=RULE_LINE).move_to((-2,.65,0))
        cursor = Line(( -1.84,.48,0),(-1.84,.82,0),color=QUERY_BLUE,stroke_width=3)
        link = DashedLine((card.get_right()[0],.65,0),field.get_left(),color=MUTED,dash_length=.07)
        play(1,.65,Create(link),FadeIn(field),FadeIn(root),FadeIn(cursor))
        play(1,.95,cursor.animate(rate_func=there_and_back).set_opacity(.08))

        begin(2)
        three, eight = math("3",-.45,1.65), math("8",-.45,-.35)
        def edge(a,b):
            return Line(a,b,color=KEY_AMBER,stroke_width=2.5)
        first = VGroup(*(edge(field.get_right(),n.get_left()+LEFT*.12) for n in (three,eight)))
        prefix = label("共同前缀",-2,.02)
        play(2,.78,field.animate.set_stroke(MUTED,1.8),FadeIn(prefix),Create(first),
             FadeIn(three),FadeIn(eight))

        def ruler(x, ys, probabilities):
            width = 1.58
            tracks, bars, values = VGroup(), VGroup(), VGroup()
            for y,p in zip(ys,probabilities):
                tracks.add(Rectangle(width=width,height=.16,stroke_width=.9,color=RULE_LINE,
                                     fill_color="#E4DFD5",fill_opacity=1).move_to((x+width/2,y,0)))
                bars.add(Rectangle(width=width*p,height=.16,stroke_width=0,
                                   fill_color=QUERY_BLUE,fill_opacity=.92).move_to((x+width*p/2,y,0)))
                values.add(math(f"{p:.2f}",x+width+.52,y,QUERY_BLUE,31))
            y = min(ys)-.34
            axis = VGroup(Line((x,y,0),(x+width,y,0),color=MUTED,stroke_width=1.5))
            for tick in (0,1):
                at = x+width*tick
                axis.add(Line((at,y+.05,0),(at,y-.05,0),color=MUTED),
                         math(str(tick),at,y-.20,MUTED,22))
            return tracks, bars, values, axis

        def show_ruler(i,end,r):
            tracks,bars,values,axis = r
            play(i,end,FadeIn(tracks),FadeIn(axis),*(GrowFromEdge(b,LEFT) for b in bars),FadeIn(values))

        begin(3)
        scale1 = ruler(.05,(1.65,-.35),(.65,.35))
        show_ruler(3,.52,scale1)
        def selection(node):
            return SurroundingRectangle(node,buff=.13,color=QUERY_BLUE,stroke_width=2.4)
        play(3,.90,Transform(cursor,selection(three)),first[0].animate.set_color(QUERY_BLUE),
             three.animate.set_color(QUERY_BLUE))

        begin(4)
        play(4,.18,FadeOut(VGroup(*scale1)))
        opening,times = math("(",1.40,1.90),math(r"\times",1.40,.42)
        second = VGroup(*(edge(three.get_right()+RIGHT*.16,n.get_left()+LEFT*.12) for n in (opening,times)))
        play(4,.43,Create(second),FadeIn(opening),FadeIn(times))
        scale2 = ruler(1.84,(1.90,.42),(.55,.45))
        show_ruler(4,.70,scale2)
        play(4,.94,Transform(cursor,selection(opening)),second[0].animate.set_color(QUERY_BLUE),
             opening.animate.set_color(QUERY_BLUE))

        begin(5)
        expr = math("3(8-5)",1.42,-2.08)
        rows = VGroup(*(VGroup(*(Line((.44+j*.25,y-.18,0),(.44+j*.25,y+.18,0),
                                      color=INK,stroke_width=4) for j in range(8)))
                        for y in (-.13,-.72,-1.31)))
        cuts = VGroup(*(Line(row[3].get_left()+LEFT*.10+DOWN*.11,
                             row[-1].get_right()+RIGHT*.10+UP*.11,color=ACCENT_RED,stroke_width=3)
                        for row in rows))
        play(5,.24,FadeOut(VGroup(*scale2)),FadeOut(times),FadeOut(second[1]))
        play(5,.53,TransformFromCopy(pencils,rows),TransformFromCopy(opening,expr))
        play(5,.95,LaggedStart(*(Create(c) for c in cuts),lag_ratio=.60))

        begin(6)
        remaining = VGroup(*(row[:3] for row in rows))
        removed = VGroup(*(row[3:] for row in rows))
        product = math(r"3\times3",3.53,1.65)
        play(6,.48,ReplacementTransform(remaining,product),FadeOut(removed),FadeOut(cuts))
        leaf = VGroup(Circle(radius=.37,color=ACCENT_RED,stroke_width=3),
                      math("9",0,0,ACCENT_RED)).move_to((5.24,1.65,0))
        tag = label("贪心",5.24,.98,ACCENT_RED)
        tail = edge(opening.get_right()+RIGHT*.17,leaf.get_left()+LEFT*.05).set_color(QUERY_BLUE)
        play(6,.90,ReplacementTransform(product,leaf),Create(tail),FadeIn(tag))

        begin(7)
        reference = leaf.copy().scale(.76).move_to((5.92,2.70,0))
        play(7,.42,TransformFromCopy(leaf,reference))
        play(7,.94,Transform(cursor,selection(root)),FadeOut(expr),
             VGroup(first,second[0],tail).animate.set_stroke(MUTED,1.25,.6),
             VGroup(three,eight,opening,leaf,tag).animate.set_color(MUTED).set_opacity(.62))
        self.wait_until(scene_duration)
