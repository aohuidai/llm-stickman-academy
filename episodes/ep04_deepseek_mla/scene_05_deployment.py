"""DeepSeek-V2 deployment measurements and the group-reward handoff."""
import json
from pathlib import Path

from manim import (
    Brace, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, GrowFromEdge,
    LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform,
    RIGHT, Text, Transform, TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE, RULE_LINE,
    SANS_FONT, VALUE_GREEN,
)


def label(text, size=25, color=INK):
    return Text(text, font=SANS_FONT, font_size=size, color=color)


def math(source, size=34, color=INK):
    return MathTex(source, font_size=size, color=color)


def block(width, height, color):
    return Rectangle(width=width, height=height, stroke_width=0,
                     fill_color=color, fill_opacity=.83)


def cache_row(unit, height):
    return VGroup(block(8 * unit, height, HEAD_PLUM),
                  block(unit, height, KEY_AMBER)).arrange(RIGHT, buff=.025)


def axis(ticks, left, right, y):
    rule = VGroup(Line((left, y, 0), (right, y, 0), color=MUTED, stroke_width=1.6))
    for frac, caption in ticks:
        x = left + frac * (right - left)
        tick = Line((x, y + .08, 0), (x, y - .08, 0), color=MUTED, stroke_width=2)
        rule.add(tick, math(caption, 24, MUTED).next_to(tick, DOWN, buff=.1))
    return rule


class Scene05Deployment(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_deployment")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        def badge(source):
            return make_paper_badge(source).shift(LEFT * .25 + UP * .12)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 04", "部署实测")
        cite = badge("DeepSeek-V2  ·  Table 1")
        row = cache_row(.46, .35).move_to((-3.28, 1.12, 0))
        parts = VGroup(*(math(v, 30, c).next_to(seg, UP, buff=.15)
                         for seg, v, c in zip(row, ("512", "64"), (HEAD_PLUM, KEY_AMBER))))
        tag = math("n", 28).next_to(row, LEFT)
        brace = Brace(row, RIGHT, color=MUTED)
        total = math("512+64=576", 42).move_to((2.64, 1.12, 0))
        opening = VGroup(*(Rectangle(width=w, height=.86, color=c, stroke_width=2,
                                    fill_color=c, fill_opacity=.24)
                           for w, c in ((7.2, HEAD_PLUM), (.9, KEY_AMBER))))
        opening.arrange(RIGHT, buff=0).set_y(.25)
        symbols = VGroup(*(math(s, 42, c).next_to(b, UP, buff=.19)
                           for s, c, b in zip((r"c_n^{KV}", r"k_n^R"), (HEAD_PLUM, KEY_AMBER), opening)))
        dims = VGroup(*(math(s, 42, c).next_to(b, DOWN, buff=.19)
                        for s, c, b in zip(("512", "64"), (HEAD_PLUM, KEY_AMBER), opening)))
        index = math("n", 40, MUTED).next_to(opening, LEFT, buff=.28)
        begin(0)
        self.add(opening, symbols, dims, index)
        play(0, .11, ReplacementTransform(opening, row), FadeOut(symbols),
             ReplacementTransform(dims, parts), ReplacementTransform(index, tag), FadeIn(cite))
        play(0, .24, Create(brace), FadeIn(total))
        layers = VGroup(*(row.copy().set_y(y) for y in (.57, .02, -1.32)))
        dots = math(r"\vdots").move_to((-3.28, -.68, 0))
        tall = Brace(VGroup(row, layers), RIGHT, color=MUTED)
        product = math(r"576\times60=34\,560", 45).move_to((2.64, .25, 0))
        unit = label("元素 / 词元", 23, MUTED).next_to(product, DOWN)
        play(0, .49, LaggedStart(*(TransformFromCopy(row, r) for r in layers), lag_ratio=.25),
             FadeIn(dots), Transform(brace, tall))
        play(0, .64, Transform(total, product), FadeIn(unit))

        # Keep the two model labels registered across both deployment charts.
        names = VGroup(*(label(name, 27).move_to((-2.94, y, 0), aligned_edge=RIGHT)
                         for name, y in (("DeepSeek 67B", 1), ("DeepSeek-V2", -.04))))
        left, right = -2.48, 4.24
        def chart(values, maximum, captions):
            bars, numbers = VGroup(), VGroup()
            for name, value, caption, color in zip(names, values, captions, (MUTED, QUERY_BLUE)):
                bar = block((right-left)*value/maximum, .39, color)
                bar.move_to((left, name.get_y(), 0), aligned_edge=LEFT)
                bars.add(bar)
                numbers.add(math(caption, 33, color).next_to(bar, RIGHT, buff=.14))
            return bars, numbers

        def title(text):
            return label(text, 31).move_to((-5.92, 2.43, 0), aligned_edge=LEFT)

        begin(1)
        tick = cache_row(.063, .11).move_to((-5.32, -1.82, 0))
        play(1, .12, Transform(row, tick), tag.animate.next_to(tick, LEFT, buff=.12),
             FadeOut(VGroup(parts, layers, dots, brace, total, unit)),
             Transform(cite, badge("DeepSeek-V2  ·  Fig. 1(b)")))
        cache_title = title("词元缓存")
        cache_axis = axis([(0,"0"), (.5,r"50\%"), (1,r"100\%")], left, right, -.67)
        bars, nums = chart((100, 6.7), 100, (r"100\%", r"6.7\%"))
        note = VGroup(label("平均", 21), math(r"6\ \mathrm{bit/element}", 27)).arrange(RIGHT, buff=.12)
        note.next_to(nums[1], RIGHT, buff=.42)
        change = math(r"-93.3\%", 38, VALUE_GREEN).move_to((3.63, -.04, 0))
        play(1, .28, FadeIn(names), Create(cache_axis), FadeIn(cache_title))
        play(1, .50, GrowFromEdge(bars[0], LEFT), FadeIn(nums[0]))
        play(1, .74, GrowFromEdge(bars[1], LEFT), FadeIn(nums[1]), FadeIn(note), FadeIn(change))

        begin(2)
        play(2, .08, FadeOut(VGroup(cache_axis, cache_title, bars, nums, note, change, row, tag)))
        throughput = title("生成吞吐")
        throughput_axis = axis([(i/6,str(i)) for i in (0,2,4,6)], left, right, -.67)
        new_bars, multiples = chart((1,5.76), 6, (r"1\times",r"5.76\times"))
        hardware = math(r"8\times\mathrm{H800}", 30).move_to((-3.9,-1.83,0))
        detail = math(r"\mathrm{FP8}\quad\cdot\quad >50\,000\ \mathrm{token/s}", 27, MUTED)
        detail.next_to(hardware, RIGHT, buff=.64)
        play(2, .21, Create(throughput_axis), FadeIn(throughput), FadeIn(hardware))
        play(2, .53, *(GrowFromEdge(b, LEFT) for b in new_bars), FadeIn(multiples))
        play(2, .68, FadeIn(detail))
        self.wait_until(beats[2]["end"] - .55)
        play(2, 1, FadeOut(VGroup(throughput_axis, throughput, hardware, detail, names, new_bars, multiples)))

        begin(3)
        metric = title("MMLU  /  5-shot")
        acc = axis([(0,"0"), (.5,r"50\%"), (1,r"100\%")], left, right, -.67)
        points = VGroup()
        for model, score, color, caption in zip(names, (.713,.785), (MUTED, QUERY_BLUE),
                                                (r"71.3\%",r"78.5\%\quad\mathrm{MoE}")):
            p = Dot((left+(right-left)*score,model.get_y(),0), radius=.09,color=color)
            guide = Line((left,model.get_y(),0),p.get_center(),color=RULE_LINE,stroke_width=2)
            points.add(guide, p, math(caption, 31, color).next_to(p,RIGHT))
        mmlu = VGroup(metric, acc, names, points)
        play(3,.055, FadeIn(mmlu), Transform(cite,badge("DeepSeek-V2  ·  Table 2")))
        self.wait_until(beats[3]["start"]+2.48)
        play(3,.28, FadeOut(mmlu), FadeOut(cite))

        prompt = label("同一提示", 27).move_to((-5.36,.17,0))
        rows = VGroup(*(cache_row(.13,.29).move_to((-2.42,y,0)) for y in (1.33,.17,-.99)))
        branches = VGroup(*(Line(prompt.get_right()+RIGHT*.12, r.get_left()-RIGHT*.07,
                                 color=MUTED,stroke_width=2) for r in rows))
        play(3,.43, FadeIn(prompt), LaggedStart(*(Create(b) for b in branches), lag_ratio=.15),
             FadeIn(rows))
        lengths = (1.28,3.36,2.02)
        ends, trails = VGroup(), VGroup()
        for r,x in zip(rows,lengths):
            dot = Dot((x,r.get_y(),0),color=VALUE_GREEN,radius=.105)
            trails.add(Line(r.get_right(),dot.get_center(),color=VALUE_GREEN,stroke_width=2))
            ends.add(dot)
        reward_axis = axis([(0,"0"),(1,"1")],0,4.2,-1.53)
        reward = label("奖励示意",22,MUTED).next_to(reward_axis,LEFT,buff=.24)
        play(3,.59, Create(trails), FadeIn(ends), Create(reward_axis), FadeIn(reward))
        mean_x = sum(lengths)/len(lengths)
        mean = DashedLine((mean_x,-1.42,0),(mean_x,1.75,0),color=KEY_AMBER,stroke_width=2.6)
        mean_label = label("组均值",23,KEY_AMBER).next_to(mean,UP,buff=.12)
        bracket = Brace(VGroup(rows,ends), RIGHT, buff=.26,color=MUTED)
        play(3,.72, Create(mean), FadeIn(mean_label), Create(bracket))
        next_ep = VGroup(label("EP 05",22,MUTED),label("GRPO",37)).arrange(DOWN,buff=.12)
        next_ep.move_to((5.23,.17,0))
        play(3,.90, ReplacementTransform(bracket,next_ep))
        self.wait_until(scene_duration)

