"""One Transformer feature row, Table 4, and the handoff to LoRA."""
import json
from pathlib import Path

from manim import (
    Arrow, Brace, Create, DOWN, FadeIn, FadeOut, GrowFromEdge, LEFT, Line,
    MathTex, Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle,
    Text, TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_formula_card, make_paper_badge, make_token_pill
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, MUTED, QUERY_BLUE,
    RULE_LINE, SERIF_FONT, VALUE_GREEN,
)


def label(value, size=28, color=INK):
    return Text(value, font=SERIF_FONT, font_size=size, color=color)


def math(value, size=34, color=INK):
    return MathTex(value, font_size=size, color=color)


def pair(values, color=QUERY_BLUE):
    cells = VGroup()
    for value in values:
        box = Rectangle(width=0.96, height=0.76, color=color, stroke_width=1.5,
                        fill_color=color, fill_opacity=0.12)
        cells.add(VGroup(box, math(value, color=color)))
    return cells.arrange(RIGHT, buff=0.05)


def link(a, b):
    return Arrow(a, b, buff=0.08, stroke_width=2.2, color=MUTED,
                 max_tip_length_to_length_ratio=0.18)


class Scene05TransformerEvidence(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_transformer_evidence")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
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
        self.add_section_header("EP 11 / 05", "从一行特征到训练实测")
        badge = make_paper_badge("Zhang & Sennrich, 2019").shift(LEFT * 0.2 + UP * 0.22)
        self.add(badge)

        begin(0)
        title = label("Transformer", 40).move_to((-4.3, 2.35, 0))
        example = make_token_pill("示例", QUERY_BLUE).move_to((5.6, 2.35, 0))
        seed = pair(("3", "1")).move_to((-3.7, 1, 0))
        first = pair(("a_1", "a_2")).move_to(seed)
        dots = math(r"\cdots", 46).move_to((-1.5, 1, 0))
        last = pair(("a_{511}", "a_{512}")).move_to((0.7, 1, 0))
        self.add(title, example, seed)
        play(0, .72, ReplacementTransform(seed, first), FadeIn(dots), FadeIn(last))

        begin(1)
        raw = pair(("3", "1")).move_to(first)
        tail = raw.copy().move_to(last)
        brace = Brace(raw, DOWN, color=MUTED)
        repeat = math(r"\times256", color=MUTED).next_to(last, RIGHT, buff=.42)
        play(1, .4, ReplacementTransform(first, raw), Create(brace))
        play(1, .85, FadeOut(last), TransformFromCopy(raw, tail), FadeIn(repeat))

        begin(2)
        squares = [pair(("9", "1"), VALUE_GREEN).move_to(p) for p in (raw, tail)]
        row = SurroundingRectangle(VGroup(raw, tail, repeat), buff=.16, color=RULE_LINE)
        mean = make_formula_card(r"\frac{(9+1)\times256}{512}=5", font_size=38).move_to((3.7,-.8,0))
        branches = VGroup(*(link(p.get_bottom(), mean.get_left()) for p in squares))
        play(2, .42, FadeOut(brace), Create(row),
             *(ReplacementTransform(a,b) for a,b in zip((raw,tail), squares)))
        play(2, .91, Create(branches), FadeIn(mean))

        begin(3)
        rms = make_formula_card(r"\sqrt{5}", font_size=40).move_to((3.7,-.35,0))
        divide = make_formula_card(r"\div", font_size=36).move_to((-1.5,-.35,0))
        gains = VGroup(math(r"\odot", color=HEAD_PLUM), pair(("2",r"1/2"),HEAD_PLUM),
                       math(r"\times256", 26, HEAD_PLUM)).arrange(RIGHT,buff=.14).move_to((-1.5,-1.8,0))
        output = math(r"z_{1:2}=\frac{(6,\,1/2)}{\sqrt5}",32,HEAD_PLUM).move_to((3.55,-1.8,0))
        flow = VGroup(link(row.get_bottom(), divide.get_top()), link(rms.get_left(), divide.get_right()),
                      link(divide.get_bottom(), gains.get_top()), link(gains.get_right(), output.get_left()))
        play(3,.33, FadeOut(branches), ReplacementTransform(mean,rms),
             *(ReplacementTransform(a,b) for a,b in zip(squares,(raw,tail))))
        play(3,.60, Create(flow[0]), Create(flow[1]), FadeIn(divide))
        play(3,.94, Create(flow[2]), FadeIn(gains), Create(flow[3]), FadeIn(output))

        begin(4)
        self.play_timed(beats[4]["start"]+.72, FadeOut(VGroup(raw, tail, dots, row, repeat, rms,
                                                           divide, gains, output, flow, example)))
        heading = label("Table 4   ·   WMT14 EN–DE",34).move_to((-3.85,2.55,0))
        setup = label("TensorFlow   /   300k steps   /   Tesla V100",21,MUTED).move_to((-3.6,1.88,0))
        ys = (.8,-.75)
        names = VGroup(*(label(name,24).move_to((-5.48,y,0)) for name,y in zip(("LayerNorm","RMSNorm"),ys)))
        x0, width = -2.40, 3.65
        axis = Line((x0,-1.22,0),(x0,1.22,0),color=MUTED,stroke_width=1.5)
        tracks = VGroup(*(Rectangle(width=width,height=.32,stroke_width=0, fill_color=CARD_BG,
                                    fill_opacity=1).move_to((x0+width/2,y,0)) for y in ys))
        unit = math(r"\mathrm{s}/10^3\ \mathrm{steps}",26,MUTED).move_to((-1.4,-1.72,0))
        play(4,.60, ReplacementTransform(title,heading), FadeIn(setup), FadeIn(names),
             Create(axis), FadeIn(tracks), FadeIn(unit))

        begin(5)
        bars = VGroup()
        values = VGroup()
        for y,v,error,color in zip(ys,(248,231),("1.31","0.04"),(QUERY_BLUE,VALUE_GREEN)):
            w = width*v/248
            bars.add(Rectangle(width=w,height=.32,stroke_width=0,fill_color=color,
                               fill_opacity=.86).move_to((x0+w/2,y,0)))
            values.add(math(fr"{v}\pm{error}",27,color).move_to((-3.58,y,0)))
        play(5,.62, *(GrowFromEdge(bar,LEFT) for bar in bars), FadeIn(values))
        gap = Line(bars[1].get_right(),tracks[1].get_right(),color=ACCENT_RED,stroke_width=5)
        saving = math(r"6.9\%",30,ACCENT_RED).move_to((1,-1.72,0))
        leader = Line(gap.get_center()+DOWN*.08,saving.get_top()+UP*.07,color=ACCENT_RED,stroke_width=1.4)
        play(5,.94, Create(gap), Create(leader), FadeIn(saving))

        begin(6)
        metric = label("SacreBLEU",34).move_to((4.35,2.55,0))
        divider = Line((2.15,-1.65,0),(2.15,2.85,0),color=RULE_LINE,stroke_width=1)
        def column(x, name, scores):
            return VGroup(label(name,23,MUTED).move_to((x,1.82,0)),
                          *(math(score,35).move_to((x,y,0)) for score,y in zip(scores,ys)))
        c14 = column(3.45,"Test14",("26.6","26.8"))
        play(6,.42, Create(divider), FadeIn(metric), FadeIn(c14[0]), FadeIn(c14[1]))
        play(6,.81, FadeIn(c14[2]))
        begin(7)
        c17 = column(5.35,"Test17",("27.7","27.7"))
        frame = SurroundingRectangle(c17[1:],buff=.17,color=VALUE_GREEN,stroke_width=1.6)
        play(7,.58, FadeIn(c17), Create(frame))

        begin(8)
        panel = VGroup(heading, setup, names, tracks, axis, unit, bars, values, gap, saving,
                       leader, metric, divider, c14, c17, frame)
        play(8,.18, FadeOut(panel))
        paper = label("Root Mean Square Layer Normalization",42).move_to((0,2.06,0))
        tags = VGroup(*(make_token_pill(t,c,font_size=30) for t,c in
                        zip(("翻译","问答","图像分类"),(QUERY_BLUE,VALUE_GREEN,HEAD_PLUM))))
        tags.arrange(RIGHT,buff=1.45).move_to((0,.59,0))
        refs = VGroup(*(label(f"Table {n}",20,MUTED).next_to(t,DOWN,buff=.22)
                        for n,t in zip((4,6,10),tags)))
        folded = VGroup(raw.copy(), dots.copy(), tail.copy()).arrange(RIGHT,buff=.15).scale(.68)
        folded.next_to(refs[0],DOWN,buff=.48)
        tether = link(refs[0].get_bottom(), folded.get_top())
        play(8,.48, FadeIn(paper), FadeIn(tags), FadeIn(refs))
        play(8,.86, Create(tether), FadeIn(folded))

        begin(9)
        gain = pair(("2",r"1/2"),HEAD_PLUM).scale(1.25).move_to((-3.3,.15,0))
        gain_title = label("逐维增益",32,HEAD_PLUM).next_to(gain,UP,buff=.6)
        update = math(r"\Delta W=BA",46).move_to((3.25,1.65,0))
        def matrix(rows, cols, color):
            return VGroup(*(Rectangle(width=.39,height=.39,color=color,stroke_width=1,
                                      fill_color=color,fill_opacity=.23)
                            for _ in range(rows*cols))).arrange_in_grid(rows=rows,cols=cols,buff=.04)
        factors = VGroup(matrix(5,2,QUERY_BLUE), math(r"\times"), matrix(2,5,VALUE_GREEN))
        factors.arrange(RIGHT,buff=.26).move_to((3.25,-.35,0))
        ep = make_paper_badge("EP 12 · LoRA").move_to(badge,aligned_edge=RIGHT)
        play(9,.37, FadeOut(VGroup(tags,refs,tether)), ReplacementTransform(folded,gain),
             ReplacementTransform(paper,gain_title), ReplacementTransform(badge,ep))
        play(9,.65, FadeIn(update), Create(factors))
        play(9,.88, factors[0].animate.set_fill(opacity=.52), factors[2].animate.set_fill(opacity=.52))
        self.wait_until(scene_duration)
