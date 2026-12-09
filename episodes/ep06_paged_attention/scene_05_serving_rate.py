"""From shared prefix blocks to measured batch size and serving rate."""
import json
from pathlib import Path

from manim import (
    Brace, Circle, Create, DashedVMobject, Dot, DOWN, FadeIn, FadeOut,
    GrowFromEdge, LEFT, LaggedStart, Line, MathTex, Rectangle, ReplacementTransform,
    RIGHT, SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER,
    MUTED, PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene05ServingRate(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_serving_rate")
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

        def label(value, size=24, color=INK):
            return Text(value, font=SANS_FONT, font_size=size, color=color)

        def math(value, size=29, color=INK):
            return MathTex(value, font_size=size, color=color)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 06 / FIG. 12–13", "服务吞吐")
        badge = make_paper_badge("Kwon et al., 2023").shift(LEFT*.18 + UP*.12)

        def block(words, color, x, y):
            cells = VGroup()
            for word in words:
                box = Rectangle(width=.80, height=.58, stroke_color=color, stroke_width=1.5,
                                fill_color=CARD_BG, fill_opacity=1)
                cell = VGroup(box)
                if word:
                    cell.add(label(word, 18, color).move_to(box))
                cells.add(cell)
            return cells.arrange(RIGHT, buff=0).move_to((x, y, 0))

        prefix = block("Four score and seven".split(), QUERY_BLUE, -2.40, .68)
        tails = VGroup(block("years ago our fathers".split(), HEAD_PLUM, 2.05, 1.34),
                       block("years ago our mothers".split(), HEAD_PLUM, 2.05, .02))
        fork = VGroup(*(Line(prefix.get_right(), row.get_left(), color=MUTED, stroke_width=2)
                        for row in tails))
        tags = VGroup(math(r"P_7").next_to(prefix, UP, buff=.10),
                      *(math(name).next_to(row, UP, buff=.10)
                        for name, row in zip((r"P_3", r"P_1"), tails)))
        branches = VGroup(*(math(name).next_to(row, RIGHT, buff=.2)
                            for name, row in zip((r"A_1", r"A_2"), tails)))
        spare = DashedVMobject(Rectangle(width=3.2, height=.58, color=VALUE_GREEN,
                                         stroke_width=2), num_dashes=36).move_to((2.05,-1.30,0))
        queue = label("等待请求", 26, VALUE_GREEN).move_to((-2.4,-1.30,0))
        spare_tag = label("独占多需", 20, MUTED).next_to(spare, UP, buff=.1)
        batch = Brace(branches, RIGHT, buff=.16, color=MUTED)
        heading = label("共享示例", 28).move_to((-3.28,2.45,0))
        begin(0)
        play(0,.30, FadeIn(heading), FadeIn(prefix), FadeIn(tails), Create(fork),
             FadeIn(tags), FadeIn(branches), Create(batch), FadeIn(badge))
        play(0,.56, Create(spare), FadeIn(spare_tag), FadeIn(queue))
        admitted = block([""]*4, VALUE_GREEN, 2.05,-1.30)
        for cell in admitted:
            cell[0].set_fill(VALUE_GREEN, opacity=.22)
        req = math("B", color=VALUE_GREEN).next_to(admitted, RIGHT, buff=.2)
        play(0,1, FadeOut(spare_tag), ReplacementTransform(queue, req),
             ReplacementTransform(spare, admitted),
             Transform(batch, Brace(VGroup(branches, req), RIGHT, buff=.16, color=MUTED)))
        sketch = VGroup(heading, prefix, tails, tags, fork, branches, admitted, req, batch)
        frame = SurroundingRectangle(sketch, buff=.25, color=RULE_LINE, stroke_width=1.4)
        begin(1)
        self.add(frame)
        sketch = VGroup(frame, sketch)
        play(1,.22, sketch.animate.scale_to_fit_width(5.15).move_to((-3.66,.36,0)))

        def left_label(value, x, y, size=24, color=INK):
            return label(value,size,color).move_to((x,y,0), aligned_edge=LEFT)

        title = left_label("平均批量", -.47,2.23,32)
        source = left_label("Fig. 13a   /   ShareGPT   /   OPT-13B", -.47,1.60,21,MUTED)
        x0 = 1.70
        axis = Line((x0,-.96,0),(x0,1.03,0),color=MUTED,stroke_width=1.6)
        zero = math("0",23).next_to(axis,DOWN,buff=.10)
        rows = VGroup()
        play(1,.42, FadeIn(title), FadeIn(source), Create(axis), FadeIn(zero))
        for value, name, y, color, end in ((1,"Orca (Max)",.59,MUTED,.65),
                                             (4.3,"vLLM",-.51,QUERY_BLUE,1)):
            bar = Rectangle(width=.88*value,height=.42,stroke_width=0,
                            fill_color=color,fill_opacity=.88).move_to((x0,y,0),aligned_edge=LEFT)
            key = label(name,22).next_to(bar,LEFT,buff=.16)
            number = math(str(value)+r"\times",27,color).next_to(bar,RIGHT,buff=.13)
            play(1,end, GrowFromEdge(bar,LEFT), FadeIn(key), FadeIn(number))
            rows.add(bar,key,number)
        batch_chart = VGroup(title,source,axis,zero,rows)
        begin(2)
        rate_title = left_label("请求率",-.47,2.24,32)
        rate_source = left_label("Fig. 12   /   ShareGPT   /   Basic sampling",-.47,1.65,20,MUTED)
        condition = left_label("归一化延迟相近",-.47,.99,23)
        latency = math(r"\frac{1}{N}\sum_{i=1}^{N}\frac{T_i}{L_{\rm out,i}}",26).next_to(condition,RIGHT,buff=.38)
        play(2,.28, FadeOut(batch_chart), FadeIn(rate_title), FadeIn(rate_source))
        play(2,.45, FadeIn(condition), FadeIn(latency))
        def point(ratio):
            return (-.25+2.05*ratio,-.75,0)
        scale = Line(point(0),point(3),color=MUTED,stroke_width=2)
        origin = math("0",23).next_to(scale.get_start(),DOWN,buff=.14)
        pin = Dot(point(1),radius=.07,color=MUTED)
        base = VGroup(math(r"1\times"), label("Orca (Oracle)",19,MUTED)).arrange(DOWN,buff=.10).next_to(pin,DOWN,buff=.14)
        play(2,.66, Create(scale), FadeIn(origin), FadeIn(pin), FadeIn(base))
        interval = Line(point(1.7),point(2.7),color=VALUE_GREEN,stroke_width=6)
        ends = VGroup()
        for val in (1.7,2.7):
            tick = Line(DOWN*.13,UP*.13,color=VALUE_GREEN).move_to(point(val))
            ends.add(tick,math(str(val)+r"\times",28,VALUE_GREEN).next_to(tick,DOWN,buff=.08))
        models = label("vLLM · 三种模型",22,VALUE_GREEN).next_to(interval,UP,buff=.23)
        play(2,1, Create(interval), FadeIn(ends), FadeIn(models))
        rate_chart = VGroup(rate_title,rate_source,condition,latency,scale,origin,pin,base,interval,ends,models)

        begin(3)
        play(3,.13, FadeOut(rate_chart))
        prompt = VGroup(*(label(w,21,QUERY_BLUE) for w in "Four score and seven years ago our".split()))
        prompt.arrange(RIGHT,buff=.13).scale_to_fit_width(4.85).move_to((-3.60,.42,0))
        play(3,.30, TransformFromCopy(VGroup(prefix,*tails[0][:3]), prompt), FadeOut(sketch))
        track = Line((-6.03,.03,0),(5.91,.03,0),color=RULE_LINE,stroke_width=2)
        output = Dot((-.64,.03,0),radius=.115,color=INK)
        candidates = VGroup(*(Circle(radius=.125,color=KEY_AMBER,stroke_width=2.6,
                                     fill_color=PAPER_BG,fill_opacity=1).move_to((x,.03,0))
                              for x in (.66,1.91,3.16,4.41,5.66)))
        play(3,.46, Create(track), FadeIn(output))
        play(3,.60, LaggedStart(*(FadeIn(c) for c in candidates),lag_ratio=.24))
        verify = Brace(candidates,UP,color=MUTED)
        caption = label("并行验证",22).next_to(verify,UP,buff=.12)
        play(3,.72, Create(verify), FadeIn(caption))
        reject = label("拒绝",21,ACCENT_RED).next_to(candidates[2],DOWN,buff=.19)
        play(3,.81, *(c.animate.set_fill(VALUE_GREEN,1).set_stroke(VALUE_GREEN) for c in candidates[:2]),
             candidates[2].animate.set_color(ACCENT_RED),FadeIn(reject))
        correction = Dot(candidates[2].get_center(),radius=.125,color=QUERY_BLUE)
        fixed = label("修正采样",21,QUERY_BLUE).next_to(correction,DOWN,buff=.19)
        play(3,.90, FadeOut(candidates[3:]), FadeOut(verify),FadeOut(caption),
             ReplacementTransform(candidates[2],correction),ReplacementTransform(reject,fixed),
             Transform(track,Line(track.get_start(),correction.get_center(),color=RULE_LINE,stroke_width=2)))
        end_title = VGroup(label("EP07",27,KEY_AMBER), Text("Speculative Decoding",font="Georgia",
                           font_size=41,color=INK)).arrange(RIGHT,buff=.32).set_y(-1.68)
        play(3,1, FadeIn(end_title))
        self.wait_until(scene_duration)
