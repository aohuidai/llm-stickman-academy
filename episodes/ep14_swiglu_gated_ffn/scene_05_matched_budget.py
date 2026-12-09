"""Equal-area FFN weights and held-out C4 span prediction."""
import json
from pathlib import Path

from manim import (
    Arrow, Brace, Create, Dot, DOWN, FadeIn, FadeOut, LaggedStart, LEFT,
    Line, MathTex, PI, Rectangle, ReplacementTransform, RIGHT, Rotate, Text,
    Transform, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MONO_FONT, MUTED, QUERY_BLUE,
    RULE_LINE, SERIF_FONT, VALUE_GREEN,
)


def math(tex, size=34, color=INK):
    return MathTex(tex, font_size=size, color=color)


def label(value, size=24, color=INK):
    return Text(value, font=SERIF_FONT, font_size=size, color=color)


def block(w, h, color):
    return Rectangle(width=w, height=h, stroke_color=color, stroke_width=1.7,
                     fill_color=color, fill_opacity=.13)


def weight_grid(rows, cols, color):
    return VGroup(*(block(.44, .44, color) for _ in range(rows * cols))).arrange_in_grid(
        rows=rows, cols=cols, buff=.025)


def result_scale(steps, low, high, readings):
    """Each training duration owns its domain, axis and endpoint labels."""
    left, right, y = .94, 5.83, .18
    heading = VGroup(math(steps), label("步")).arrange(RIGHT, buff=.12).move_to((3.4, 2.12, 0))
    metric = math(r"\mathrm{log\!-\!perplexity}\ \downarrow", 30).next_to(heading, DOWN, buff=.17)
    axis = Line((left, y, 0), (right, y, 0), color=MUTED)
    frame = VGroup(heading, metric, axis)
    for x, value in ((left, low), (right, high)):
        tick = Line((x, y-.08, 0), (x, y+.08, 0), color=MUTED)
        frame.add(tick, math(f"{value:.2f}", 21, MUTED).next_to(tick, DOWN, buff=.12))
    marks = VGroup()
    for name, value, color, direction in readings:
        x = left + (right-left)*(value-low)/(high-low)
        dot = Dot((x, y, 0), radius=.055, color=color)
        lead = Line(dot.get_center(), dot.get_center()+direction*.70, color=color, stroke_width=1.6)
        caption = VGroup(label(name, 22, color), math(f"{value:.3f}", 30, color))
        caption.arrange(DOWN, buff=.08).next_to(lead, direction, buff=.09)
        marks.add(VGroup(lead, dot, caption))
    return frame, marks


class Scene05MatchedBudget(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_matched_budget")
        beats = scene["beats"]
        scene_duration = scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction*(beat["end"] - beat["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 14 / FFN", "同样多的权重")

        def source(s):
            return make_paper_badge(s).shift(LEFT*.19 + UP*.10)

        badge = source("示例")
        colors = (QUERY_BLUE, KEY_AMBER, HEAD_PLUM, MUTED, HEAD_PLUM)
        dims = ((2, 2), (2, 2), (2, 2), (2, 3), (3, 2))
        names = ("W", "V", "W_2", "W_1", "W_2")
        xs = (-2.9, .4, 3.7, -2.9, .4)
        ys = (1.45, 1.45, 1.45, -.85, -.85)
        matrices, captions = VGroup(), VGroup()
        for (r, c), name, x, y, color in zip(dims, names, xs, ys, colors):
            cells = weight_grid(r, c, color).move_to((x, y, 0))
            matrices.add(cells)
            captions.add(math(name, 31, color).next_to(cells, UP, buff=.12))
        models = VGroup(*(label(s, 28).move_to((-5.52, y, 0))
                          for s, y in (("SwiGLU", 1.45), ("ReLU", -.85))))
        anchors = VGroup(*(Dot((-4.34, y, 0), radius=.072, color=INK) for y in (1.45, -.85)))
        begin(0)
        play(0, .83, FadeIn(badge), FadeIn(models), FadeIn(anchors),
             LaggedStart(*(FadeIn(VGroup(g, t)) for g, t in zip(matrices, captions)), lag_ratio=.17))

        begin(1)
        copies = [matrices[i].copy() for i in (2, 4)]
        self.add(*copies)
        self.remove(matrices[2], matrices[4])
        play(1, .30, *(Rotate(g, PI/2) for g in copies), FadeOut(captions))
        counting = [matrices[0], matrices[1], copies[0], matrices[3], copies[1]]
        bars = VGroup()
        for i, (cells, color, y) in enumerate(zip(counting, colors, ys)):
            offset = (0, 4, 8, 0, 6)[i]
            strip = VGroup(*(block(.46, .46, color).move_to(
                (-4.0 + .48*(offset+j), y, 0)) for j in range(len(cells))))
            bars.add(strip)
        totals = VGroup(*(math("12").next_to(bars[i], RIGHT, buff=.30) for i in (2, 4)))
        play(1, .85, *(ReplacementTransform(g, b) for g, b in zip(counting, bars)), FadeIn(totals))

        begin(2)
        braces, widths = VGroup(), VGroup()
        for i, n in ((0, 2), (3, 3)):
            brace = Brace(bars[i][:n], DOWN, color=MUTED, buff=.06)
            braces.add(brace)
            widths.add(math(str(n), 26).next_to(brace, DOWN, buff=.07))
        eq = math(r"3dm=2d\,d_{\rm ff}", 37).move_to((4.27, .85, 0))
        ratio = math(r"m=\tfrac{2}{3}d_{\rm ff}", 43, QUERY_BLUE).move_to((4.27, -.62, 0))
        play(2, .32, FadeIn(braces), FadeIn(widths))
        play(2, .65, *(Transform(t, math(v, 27).next_to(b, DOWN, buff=.07))
                         for t,b,v in zip(widths, braces, ("m", r"d_{\rm ff}"))), FadeIn(eq))
        play(2, .95, ReplacementTransform(eq.copy(), ratio))

        begin(3)
        plates, counts = VGroup(), VGroup()
        for n, width, y, palette in ((3, 2048, 1.45, colors[:3]), (2, 3072, -.85, colors[3:])):
            row = VGroup(*(block(.69*width/768, .69, c) for c in palette)).arrange(RIGHT, buff=.10)
            row.move_to((-1.0, y, 0))
            plates.add(*row)
            counts.add(math(rf"{n}\times768\times{width}", 31).next_to(row, UP, buff=.17))
        common = math(r"4{,}718{,}592", 43, VALUE_GREEN).move_to((4.18, .28, 0))
        common_title = label("每层权重").next_to(common, UP, buff=.22)
        play(3, .72, *(ReplacementTransform(b,p) for b,p in zip(bars,plates)),
             FadeOut(VGroup(braces,widths,totals,anchors,eq)), ReplacementTransform(ratio, common),
             FadeIn(common_title), FadeIn(counts), Transform(badge, source("Shazeer, 2020 · §3.1")))
        budget = VGroup(models, plates, counts, common, common_title)

        begin(4)
        panels = VGroup(*(Rectangle(width=w, height=4.88, color=RULE_LINE, stroke_width=1.2)
                          .move_to((x, .25, 0)) for w,x in ((5.92,-3.38),(6.15,3.28))))
        # Reflow the two equal-area rows before the evidence occupies the right panel.
        small_rows = VGroup()
        for row, title, count in ((plates[:3],models[0],counts[0]),(plates[3:],models[1],counts[1])):
            small_rows.add(VGroup(VGroup(title.copy().scale(.87),count.copy().scale(.80)).arrange(RIGHT,buff=.27),
                                  row.copy().scale(.83)).arrange(DOWN,buff=.18))
        compact = VGroup(*small_rows, common.copy().scale(.90)).arrange(DOWN,buff=.43).move_to(panels[0])
        def chip(s, color):
            t = label(s, 24, color)
            return VGroup(block(t.width+.32, .57, color), t)
        prompt = VGroup(label("春风"), chip("甲",QUERY_BLUE), label("吹过"), chip("乙",KEY_AMBER))
        prompt.arrange(RIGHT,buff=.20).move_to((3.29,1.0,0))
        spans = VGroup()
        for idx, word, c in ((1,"轻轻",QUERY_BLUE),(3,"山谷",KEY_AMBER)):
            target = chip(word,c).next_to(prompt[idx],DOWN,buff=.96)
            spans.add(VGroup(Arrow(prompt[idx].get_bottom(),target.get_top(),buff=.06,color=c),target))
        task = VGroup(label("缺段预测", 27).move_to((3.28,2.05,0)),prompt,spans)
        play(4,.47,ReplacementTransform(budget,compact),Create(panels),
             Transform(badge,source("C4 留出集")))
        play(4,.87,FadeIn(task[:2]),LaggedStart(*(FadeIn(g) for g in spans),lag_ratio=.4))

        begin(5)
        short, short_marks = result_scale(r"65{,}536",1.90,2.02,
            (("ReLU",1.997,MUTED,UP),("SwiGLU",1.944,QUERY_BLUE,DOWN)))
        play(5,.41,ReplacementTransform(task,short),Transform(badge,source("Shazeer, 2020 · Table 1")))
        play(5,.85,LaggedStart(*(FadeIn(m) for m in short_marks),lag_ratio=.55))

        begin(6)
        long, long_marks = result_scale(r"524{,}288",1.62,1.69,
            (("ReLU",1.677,MUTED,UP),("SwiGLU",1.636,QUERY_BLUE,UP),("GEGLU",1.633,HEAD_PLUM,DOWN)))
        play(6,.18,FadeOut(VGroup(short,short_marks)))
        play(6,.36,FadeIn(long))
        play(6,.94,LaggedStart(*(FadeIn(m) for m in long_marks),lag_ratio=.7))

        begin(7)
        node = chip("Table 1",MUTED).move_to((1.34,.25,0))
        branches = VGroup()
        for i,(s,y) in enumerate((("GLUE",1.58),("SuperGLUE",.25),("SQuAD v1.1",-1.08)),2):
            tag = VGroup(chip(s,VALUE_GREEN),label(f"Table {i}",19,MUTED)).arrange(RIGHT,buff=.17)
            tag.move_to((4.42,y,0))
            branches.add(VGroup(Line(node.get_right(),tag.get_left(),color=RULE_LINE),tag))
        dev = label("开发集").move_to((4.42,2.24,0))
        play(7,.15,ReplacementTransform(VGroup(long,long_marks),node),FadeIn(branches),FadeIn(dev))
        self.wait_until(beats[7]["start"]+1.95)
        shared = VGroup(block(1.14,.92,HEAD_PLUM),math("W",46,HEAD_PLUM)).move_to((-4.65,.24,0))
        layers = VGroup(*(chip(s,QUERY_BLUE).move_to((-2.05,y,0)) for s,y in (("第一层",1.12),("第二层",-.64))))
        links = VGroup(*(Arrow(shared.get_right(),layer.get_left(),buff=.07,color=MUTED) for layer in layers))
        play(7,.62,FadeOut(VGroup(branches,node,dev,panels[1])),ReplacementTransform(compact,shared),
             Transform(badge,source("下集 ALBERT")))
        play(7,.84,Create(links),FadeIn(layers))
        self.wait_until(scene_duration)
