"""Length extrapolation, measured perplexity, and evaluation windows."""
import json
from pathlib import Path

from manim import (
    Circle, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, LaggedStart,
    LEFT, Line, MathTex, Rectangle, RIGHT, Text, Transform, UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SERIF_FONT, VALUE_GREEN,
)


class Scene05LengthExtrapolation(AcademicScene):
    def construct(self):
        episode = Path(__file__).parent
        audio_dir = episode / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_length_extrapolation")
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
        self.add_section_header("EP 32 / 05", "跨过训练长度以后")

        def label(s, size=24, color=INK):
            return Text(s, font=SERIF_FONT, font_size=size, color=color)

        def num(s, size=29, color=INK):
            return MathTex(str(s), font_size=size, color=color)

        def badge(s):
            return make_paper_badge(s).shift(LEFT*.22 + UP*.12)

        pitch = 1.54
        def x(i):
            return (i-3.5)*pitch

        def window(i, n, y, color=QUERY_BLUE):
            return Rectangle(width=pitch*n-.05, height=.84, color=color, stroke_width=2.6
                             ).move_to((x(i+(n-1)/2), y, 0))

        words = "The big gray cat sat on the mat".split()
        def token(i, y):
            word = label(words[i], 30)
            if i in (0, 2):
                mark = Circle(radius=.055, color=QUERY_BLUE, stroke_width=2,
                              fill_color=QUERY_BLUE, fill_opacity=float(i == 0))
                word = VGroup(mark, word).arrange(RIGHT, buff=.07)
            cell = Rectangle(width=1.44, height=.67, color=RULE_LINE, stroke_width=1.2,
                             fill_color=CARD_BG, fill_opacity=1)
            return VGroup(cell, word).move_to((x(i), y, 0))

        row = VGroup(*(token(i, 1.72) for i in range(8)))
        box = window(0, 4, 1.72)
        query = label("查询", 22, QUERY_BLUE).next_to(row[3], UP, buff=.21)
        slope = num(r"m=\tfrac12", 36, HEAD_PLUM).move_to((-5.45, 2.65, 0))
        example = badge("示例")
        begin(0)
        self.add(row[:4], box, query, slope, example)
        play(0, .92, FadeIn(row[4:]), Transform(box, window(0, 8, 1.72)),
             query.animate.set_x(x(7)))

        def p(d):
            return (x(7-d), .14-.35*d, 0)
        def tick(d):
            center = (x(7-d), .82, 0)
            stick = Line(center, (center[0], .72, 0), color=MUTED)
            return VGroup(stick, num(d, 24).next_to(stick, DOWN, buff=.07))

        ticks = VGroup(*(tick(d) for d in range(8)))
        ruler = Line((x(7), .82, 0), (x(4), .82, 0), color=MUTED)
        boundary = DashedLine((0, 1.18, 0), (0, -2.35, 0), color=MUTED, stroke_width=1.5)
        lengths = VGroup(*(num(f"L={n}", 30, HEAD_PLUM).move_to((cx, -.15, 0))
                           for n, cx in [(8,-3.3),(4,2.2)]))
        solid = Line(p(0), p(3), color=HEAD_PLUM, stroke_width=4)
        begin(1)
        play(1, .40, Create(ruler), FadeIn(ticks[:4]), Create(solid))
        play(1, .90, Transform(ruler, Line((x(7), .82, 0), (x(0), .82, 0), color=MUTED)),
             FadeIn(ticks[4:]), Create(boundary), FadeIn(lengths))
        extension = DashedLine(p(3), p(7), color=HEAD_PLUM, stroke_width=4, dash_length=.16)
        endpoint = Dot(p(7), radius=.065, color=HEAD_PLUM)
        value = num("-3.50", 34, HEAD_PLUM).next_to(endpoint, UP, buff=.13)
        begin(2)
        play(2, .76, Create(extension))
        play(2, .96, FadeIn(endpoint), FadeIn(value))

        data = json.loads((episode / "paper_brief.json").read_text("utf-8-sig"))["measurement"]["points"]
        def chart(length, ppl):
            return (-5.5 + 11*(length-512)/500, -1.30 + 3.5*(ppl-18)/27, 0)

        axes = VGroup(Line(chart(512,18), chart(1012,18), color=MUTED))
        for v in (18,25,35,45):
            axis_tick = num(v, 24).next_to(chart(512,v), LEFT, buff=.14)
            axes.add(axis_tick)
            if v != 18:
                axes.add(Line(chart(512,v),chart(1012,v), color=RULE_LINE, stroke_width=1.3))
        for v in (512,612,712,812,912,1012):
            axes.add(num(v,24).next_to(chart(v,18), DOWN, buff=.12))
        title = label("WikiText-103 验证集", 30).move_to((-4.03,2.75,0))
        metric = VGroup(label("困惑度",22), label("越低越好",18,MUTED)).arrange(RIGHT,buff=.17)
        metric.move_to((-3.9,1.89,0))
        axes.add(title, metric, label("验证长度",24).move_to((0,-2.10,0)))
        citation = badge("Press et al. · Fig. 1 / Table 2")
        begin(3)
        play(3, .34, FadeOut(VGroup(row,box,query,slope,example,ticks,ruler,boundary,
                                     lengths,solid,extension,endpoint,value)))
        play(3, .91, FadeIn(axes), FadeIn(citation))

        train = DashedLine(chart(512,18), chart(512,45), color=MUTED, stroke_width=2)
        train_tag = label("训练长度",20,MUTED).next_to(chart(512,33),RIGHT,buff=.11)
        legend = VGroup()
        for name, color, cls in [("Sinusoidal",KEY_AMBER,DashedLine),("ALiBi",VALUE_GREEN,Line)]:
            sample = cls(LEFT*.36, RIGHT*.36, color=color, stroke_width=3.5)
            legend.add(VGroup(sample,label(name,24,color)).arrange(RIGHT,buff=.13))
        legend.arrange(RIGHT,buff=.48).move_to((3.35,2.75,0))
        curves = VGroup()
        starts = VGroup()
        for col,color in [(1,KEY_AMBER),(2,VALUE_GREEN)]:
            pts = [chart(r[0],r[col]) for r in data]
            starts.add(Dot(pts[0],radius=.041,color=color))
            segments = VGroup()
            for a,b in zip(pts,pts[1:]):
                segment = (DashedLine(a,b,dash_length=.11,dashed_ratio=.68) if col==1 else Line(a,b))
                segments.add(VGroup(segment.set_stroke(color,3.3), Dot(b,radius=.032,color=color)))
            curves.add(segments)

        begin(4)
        play(4,.47,Create(train),FadeIn(train_tag),FadeIn(legend))
        play(4,.90,FadeIn(starts,shift=DOWN*.25))
        high = num("43.54",30,KEY_AMBER).next_to(chart(1012,43.54), LEFT,buff=.19)
        high.shift(UP*.09)
        begin(5)
        play(5,.85,LaggedStart(*(Create(seg) for seg in curves[0]),lag_ratio=.50))
        play(5,.98,FadeIn(high))
        projection = DashedLine(chart(1012,18),chart(1012,43.54),color=MUTED,stroke_width=1.4)
        notes = VGroup()
        for length,reading,dx in [(512,19.73,.62),(1012,18.73,-.60)]:
            a = chart(length,reading)
            b = (a[0]+dx,a[1]+.66,0)
            notes.add(Line(a,b,color=VALUE_GREEN,stroke_width=1.6),
                      num(f"{reading:.2f}",30,VALUE_GREEN).next_to(b,UP,buff=.06))
        begin(6)
        play(6,.83,Create(projection),LaggedStart(*(Create(seg) for seg in curves[1]),lag_ratio=.5))
        play(6,.97,FadeIn(notes))

        # Shade each cell by the number of earlier words in its own block.
        band = VGroup(*(token(i,0) for i in range(8)))
        halves = VGroup(window(0,4,0),window(4,4,0))
        for i,cell in enumerate(band):
            cell[0].set_fill(VALUE_GREEN,.06+.07*(i%4))
        heads = VGroup(*(label("块首",24,KEY_AMBER).next_to(band[i],DOWN,buff=.29) for i in (0,4)))
        context = label("可见前文",23,MUTED).move_to((-5.2,1.75,0))
        counts = VGroup(*(num(i%4,26,VALUE_GREEN).move_to((x(i),.90,0)) for i in range(8)))
        source = badge("Press et al. · Fig. 10")
        begin(7)
        play(7,.23,FadeOut(VGroup(axes,citation,train,train_tag,legend,starts,curves,
                                  high,projection,notes)))
        play(7,.52,FadeIn(band),FadeIn(halves),FadeIn(heads),FadeIn(counts),FadeIn(context),FadeIn(source))
        play(7,.96,Transform(halves[0],window(0,8,0)),FadeOut(halves[1]),FadeOut(heads[1]),
             *(band[i][0].animate.set_fill(VALUE_GREEN,.06+.07*i) for i in range(4,8)),
             *(Transform(counts[i],num(i,26,VALUE_GREEN).move_to(counts[i])) for i in range(4,8)))

        ghosts = VGroup(window(0,4,0,MUTED),window(4,4,0,MUTED)).set_stroke(opacity=.38)
        ghosts.stretch(1.17,1)
        active = halves[0]
        begin(8)
        play(8,.21,Transform(active,window(0,4,0)),FadeIn(ghosts),FadeOut(heads[0]),
             FadeOut(context),FadeOut(counts),*(c[0].animate.set_fill(CARD_BG,1) for c in band))
        marks = VGroup(*(Line((x(i)-.30,-.76,0),(x(i)+.30,-.76,0),
                              color=VALUE_GREEN,stroke_width=5) for i in range(8)))
        play(8,.34,FadeIn(marks[:4]))
        for i in range(1,5):
            play(8,.34+.13*i,Transform(active,window(i,4,0)),Create(marks[i+3]))
        play(8,.98,FadeIn(label("滑窗评估",32,QUERY_BLUE).move_to((0,1.48,0))))
        self.wait_until(scene_duration)
