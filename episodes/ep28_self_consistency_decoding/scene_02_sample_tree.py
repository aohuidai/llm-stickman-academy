"""Three draws from the same conditional token tree."""
import json
from pathlib import Path

from manim import (
    Circle, Create, Dot, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, Line,
    MathTex, Rectangle, RIGHT, RoundedRectangle, SurroundingRectangle,
    Text, Transform, TransformFromCopy, Triangle, UP, VGroup, VMobject,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene02SampleTree(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_sample_tree")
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
        self.add_section_header("EP 28", "从前缀处分叉")
        badge = make_paper_badge("Wang et al. · Fig. 1").shift(LEFT*.24 + UP*.12)

        def label(s, size=22, color=MUTED):
            return Text(s, font=SANS_FONT, font_size=size, color=color)

        def math(s, size=34, color=INK):
            return MathTex(s, font_size=size, color=color)

        def node(tex, x, y, color=MUTED, radius=.31):
            ring = Circle(radius=radius, stroke_width=2, color=color,
                          fill_color=PAPER_BG, fill_opacity=1)
            return VGroup(ring, math(tex, 30, color)).move_to((x, y, 0))

        def edge(a, b, color=KEY_AMBER):
            return Line(a.get_right(), b.get_left(), color=color, stroke_width=2)

        def box(count):
            outline = VMobject().set_points_as_corners([
                (-.31,.22,0), (-.31,-.20,0), (.31,-.20,0), (.31,.22,0)
            ]).set_stroke(MUTED, 2)
            sticks = VGroup(*(Line((-.25+j*.071,-.15,0),(-.25+j*.071,.32,0),
                                   color=KEY_AMBER, stroke_width=2) for j in range(count)))
            return VGroup(outline, sticks)

        boxes = VGroup(box(3), box(8), box(8)).arrange(RIGHT, buff=.12).move_to((-4.83,.44,0))
        given = math(r"-5", 24, ACCENT_RED).next_to(boxes[0], UP, buff=.10)
        prefix = math("=", 36, QUERY_BLUE).move_to((-3.82,-.36,0))
        fixed = RoundedRectangle(width=2.85, height=2.12, corner_radius=.12,
                                 color=QUERY_BLUE, stroke_width=1.6).move_to((-4.83,.24,0))
        title = label("固定提示", 20, QUERY_BLUE).move_to((-5.56,-.38,0))
        example = label("示例", 22).move_to((-5.93,2.71,0))
        baseline = node("9", 5.99,2.70, ACCENT_RED,.24)
        greedy = label("贪心",19).next_to(baseline, LEFT, buff=.16)
        root = Dot((-3.13,.15,0), radius=.09, color=QUERY_BLUE)
        trunk = Line(fixed.get_right(),root.get_center(),color=QUERY_BLUE,stroke_width=2)
        three, eight = node("3",-1.86,.95), node("8",-1.86,-1.35)
        paren, times = node("(",.03,1.65), node(r"\times",.03,.15)
        first, lower = edge(root,three), edge(root,eight)
        upper, mid = edge(three,paren), edge(three,times)
        leaf_y = (1.65,.15,-1.35)
        leaves = [node(s,4.62,y,c,.34) for s,y,c in zip(("9","19","19"),leaf_y,
                                                          (ACCENT_RED,VALUE_GREEN,VALUE_GREEN))]
        dots = [Dot(leaf.get_right()+RIGHT*.34, radius=.08, color=c)
                for leaf,c in zip(leaves,(ACCENT_RED,VALUE_GREEN,VALUE_GREEN))]
        indices = [math(f"i={i+1}",26,HEAD_PLUM).next_to(dot,RIGHT,buff=.14)
                   for i,dot in enumerate(dots)]

        # The strip is a unit interval in every draw. Labels stay centered over
        # their respective intervals when the conditioning prefix changes.
        left, width, y = -5.96, 5.65, -2.34

        def ruler(tokens, p, split=False):
            parts = VGroup()
            for j,(token,w,c) in enumerate(zip(tokens,(p,1-p),(QUERY_BLUE,KEY_AMBER))):
                x = left + width*(w/2 + (p if j else 0))
                bar = Rectangle(width=width*w,height=.09,color=c,stroke_width=0,
                                fill_opacity=.85).move_to((x,y,0))
                caption = math(token + rf"\;({w:.2f})",24,c).next_to(bar,UP,buff=.12)
                parts.add(VGroup(bar,caption))
            if split:
                parts[1].shift(RIGHT*.55)
            return parts

        def pointer(u):
            return Triangle(color=QUERY_BLUE, fill_opacity=1, stroke_width=0
                            ).scale_to_fit_height(.16).move_to((left+width*u,y-.15,0))

        r = ruler(("3","8"),.65,True)
        marker = pointer(.32)
        spark = Dot(root.get_center(),radius=.085,color=QUERY_BLUE).set_z_index(4)

        begin(0)
        self.add(badge,example,baseline,greedy,boxes,given,title,prefix)
        play(0,.40,Create(fixed),Create(trunk),FadeIn(root))
        play(0,1,Create(first),Create(lower),FadeIn(three),FadeIn(eight),FadeIn(r))
        begin(1)
        play(1,.38,Transform(r,ruler(("3","8"),.65)),FadeIn(marker))
        play(1,.65,marker.animate.move_to(pointer(.41)),FadeIn(spark))
        play(1,1,spark.animate.move_to(first.get_end()),first.animate.set_color(QUERY_BLUE))

        begin(2)
        play(2,.40,Create(upper),Create(mid),FadeIn(paren),FadeIn(times),
             Transform(r,ruler(("(",r"\times"),.55)),marker.animate.move_to(pointer(.28)))
        play(2,.60,spark.animate.move_to(upper.get_end()))
        top_edge = edge(paren,leaves[0],MUTED)
        top_eq = math("3(8-5)",32).next_to(top_edge,UP,buff=.12)
        play(2,1,Create(top_edge),FadeIn(top_eq),FadeIn(leaves[0]),FadeIn(dots[0]),
             FadeIn(indices[0]),spark.animate.move_to(top_edge.get_end()))

        begin(3)
        play(3,.20,FadeOut(spark),Transform(r,ruler(("3","8"),.65)))
        spark.move_to(root)
        self.add(spark)
        play(3,.56,spark.animate.move_to(first.get_end()))
        play(3,.76,Transform(r,ruler(("(",r"\times"),.55)),marker.animate.move_to(pointer(.76)))
        play(3,1,spark.animate.move_to(mid.get_end()))

        begin(4)
        joint = Dot((1.94,.15,0),radius=.07,color=MUTED)
        stem = edge(times,joint,MUTED)
        prefix_eq = math(r"3\times8-",31).next_to(stem,UP,buff=.13)
        chosen = node("5",3.12,.15,radius=.23)
        other = node("3",3.12,-.57,radius=.21)
        yes,no = edge(joint,chosen),edge(joint,other)
        play(4,.32,Create(stem),FadeIn(prefix_eq),FadeIn(joint),spark.animate.move_to(joint),
             Transform(r,ruler(("5","3"),.8)))
        play(4,.53,Create(yes),Create(no),FadeIn(chosen),FadeIn(other),
             marker.animate.move_to(pointer(.48)))
        stub = Line(no.get_start(),no.point_from_proportion(.35),color=MUTED,stroke_width=2)
        play(4,.76,spark.animate.move_to(yes.get_end()),FadeOut(other),Transform(no,stub),
             FadeOut(r),FadeOut(marker))
        finish = edge(chosen,leaves[1],MUTED)
        play(4,1,Create(finish),FadeIn(leaves[1]),FadeIn(dots[1]),spark.animate.move_to(finish.get_end()))

        begin(5)
        play(5,.19,FadeOut(spark))
        spark.move_to(root)
        self.add(spark)
        play(5,.49,spark.animate.move_to(lower.get_end()),lower.animate.set_color(QUERY_BLUE))
        pair = VGroup(boxes[1],boxes[2])
        frame = SurroundingRectangle(pair,color=QUERY_BLUE,buff=.065,stroke_width=1.5)
        inset = VGroup(pair,frame).copy().scale(.74).move_to((-.45,-.75,0))
        bottom_eq = math("8+8",32).move_to((.74,-1.35,0))
        start_sum = edge(eight,bottom_eq,MUTED)
        play(5,.65,Create(frame))
        play(5,1,TransformFromCopy(VGroup(pair,frame),inset),Create(start_sum),FadeIn(bottom_eq))
        begin(6)
        full = math("8+8+(8-5)",32).move_to(bottom_eq.get_left(),aligned_edge=LEFT)
        play(6,.5,Transform(bottom_eq,full),FadeOut(inset),FadeOut(frame))
        end_sum = edge(bottom_eq,leaves[2],MUTED)
        play(6,1,Create(end_sum),FadeIn(leaves[2]),FadeIn(dots[2]),spark.animate.move_to(end_sum.get_end()))

        begin(7)
        play(7,.45,FadeOut(spark),root.animate.scale(1.45),
             three[0].animate.set_fill(QUERY_BLUE,.29).set_stroke(QUERY_BLUE,3),
             first.animate.set_stroke(QUERY_BLUE,3.8))
        play(7,1,LaggedStart(*(n[0].animate.set_fill(QUERY_BLUE,.10)
                              for n in (paren,times,eight,chosen)),lag_ratio=.12),
             FadeIn(indices[1]),FadeIn(indices[2]))
        self.wait_until(scene_duration)
