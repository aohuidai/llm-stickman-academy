"""A planar DPR example, from a question to its two nearest passages by score."""
import json
from math import log
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Brace, Circle, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut,
    GrowArrow, LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform,
    RIGHT, RoundedRectangle, SurroundingRectangle, Text, TransformFromCopy,
    UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SERIF_FONT,
)


class Scene01InnerProduct(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_inner_product")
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
        self.add_section_header("EP 27", "RAG")
        example = Text("示例", font=SERIF_FONT, font_size=19, color=MUTED)
        self.add(example.move_to((6.42, 3.59, 0), aligned_edge=RIGHT))
        self.add(make_paper_badge("Lewis et al., 2020").shift(LEFT*.20 + DOWN*.06))

        def math(tex, size=32, color=INK):
            return MathTex(tex, font_size=size, color=color)

        def slot(word, x):
            title = Text(word, font=SERIF_FONT, font_size=39, color=QUERY_BLUE)
            box = RoundedRectangle(width=2.65, height=.94, corner_radius=.12,
                                   color=QUERY_BLUE, stroke_width=2,
                                   fill_color="#E1E8F3", fill_opacity=1)
            return VGroup(box, title).move_to((x, .38, 0))

        author, detective = slot("作家", -2.25), slot("福尔摩斯", 2.25)
        edge = Line(author.get_right(), detective.get_left(), color=QUERY_BLUE)
        question = math("?", 40, QUERY_BLUE).next_to(edge, UP, buff=.10)
        begin(0)
        self.add(author, detective)
        play(0, .54, Create(edge), FadeIn(question))

        origin = np.array([-3.25, .10, 0])
        unit = 1.45
        axes = VGroup(Line((-6.12,.1,0),(-.52,.1,0)), Line((-3.25,-2.07,0),(-3.25,2.43,0)))
        for axis in (RIGHT, UP):
            perp = UP if axis is RIGHT else RIGHT
            for i in (-1, 1):
                p = origin + i*unit*axis
                axes.add(Line(p-.07*perp, p+.07*perp))
        axes.set_stroke(MUTED, 1.6)
        q = Arrow(origin, origin+unit*RIGHT, buff=0, color=QUERY_BLUE, tip_length=.18)
        qlabel = math("q", 37, QUERY_BLUE).next_to(q, RIGHT, buff=.12)
        begin(1)
        play(1, .58, Create(axes), FadeOut(author), FadeOut(detective),
             ReplacementTransform(VGroup(edge, question), q), FadeIn(qlabel))

        coords = [(log(1.5), 1), (0, -1), (-1, .5)]
        rows = [1.50, .30, -.90]
        excerpts = ["创造者名为阿瑟·柯南…", "道尔笔下的福尔摩斯", "住在贝克街"]
        panels, ids, texts, arrows, labels, guides, feet, targets = ([] for _ in range(8))
        for i, ((x, y), row, excerpt) in enumerate(zip(coords, rows, excerpts)):
            panels.append(RoundedRectangle(width=5.15, height=.83, corner_radius=.09,
                          stroke_color=RULE_LINE, stroke_width=1.5, fill_color=CARD_BG,
                          fill_opacity=1).move_to((2.96, row, 0)))
            ident = math("ABC"[i], 35, PAPER_BG)
            disk = Circle(radius=.245, fill_opacity=1, fill_color=KEY_AMBER,
                          stroke_width=0)
            ids.append(VGroup(disk, ident).move_to((.82,row,0)))
            texts.append(Text(excerpt, font=SERIF_FONT, font_size=27, color=INK)
                         .next_to(ids[-1], RIGHT, buff=.25))
            tip = origin + unit*(x*RIGHT+y*UP)
            foot = origin + unit*x*RIGHT
            arrows.append(Arrow(origin, tip, buff=0, color=KEY_AMBER, tip_length=.18))
            labels.append(math("d_"+ "ABC"[i], 32, KEY_AMBER)
                          .next_to(tip, (UP, DOWN, LEFT)[i], buff=.15))
            guide = DashedLine(tip, foot, dash_length=.085, color=KEY_AMBER, stroke_width=2)
            # B projects back along its own shaft. Paper dashes keep this path legible.
            if i == 1:
                guide.set_stroke(PAPER_BG, 1.8)
            guides.append(guide)
            feet.append(Circle(radius=.073, color=KEY_AMBER, stroke_width=2.3,
                               fill_color=PAPER_BG, fill_opacity=1).move_to(tip))
            targets.append(foot)
        begin(2)
        play(2, .40, LaggedStart(*(FadeIn(VGroup(p, n, t)) for p,n,t in zip(panels,ids,texts)),
                                  lag_ratio=.22))
        play(2, .94, *(GrowArrow(a) for a in arrows),
             *(TransformFromCopy(n[1], label) for n,label in zip(ids, labels)))
        begin(3)
        for i in range(3):
            self.add(feet[i])
            play(3, (i+1)/3, Create(guides[i]), feet[i].animate.move_to(targets[i]))

        norm = math(r"\|q\|=1", 28, QUERY_BLUE).move_to((-1.64,.61,0))
        formula = math(r"s_z=d_z^\top q", 39).move_to((2.96,2.48,0))
        zero, scale, ruler_y = 3.85, 2.1, -1.62
        ruler = Line((.65,ruler_y,0),(5.52,ruler_y,0),color=MUTED,stroke_width=1.8)
        ticks, numbers = [], []
        for (x,_), tex in zip(coords, (r"\ln(3/2)", "0", "-1")):
            point = np.array([zero+x*scale,ruler_y,0])
            tick = Line(point-.08*UP,point+.08*UP,color=KEY_AMBER,stroke_width=2.6)
            ticks.append(tick)
            numbers.append(math(tex, 25).next_to(tick, DOWN, buff=.08))
        begin(4)
        play(4, .42, FadeIn(norm), FadeIn(formula), Create(ruler))
        play(4, .94, LaggedStart(*(TransformFromCopy(f,t) for f,t in zip(feet,ticks)),lag_ratio=.3))
        begin(5)
        play(5, .53, feet[0].animate.scale(1.5), feet[2].animate.scale(1.5),
             *(FadeIn(n) for n in numbers))
        marks = VGroup(*(SurroundingRectangle(numbers[i],buff=.06,color=ACCENT_RED,stroke_width=1.4)
                         for i in (0,2)))
        play(5, .86, Create(marks))

        bars = []
        for i, ((x,_), y) in enumerate(zip(coords,rows)):
            start = np.array([zero,y,0])
            end = start+x*scale*RIGHT
            tick = Line(start-.18*UP,start+.18*UP,color=MUTED,stroke_width=1.7)
            marker = Circle(radius=.066, color=KEY_AMBER, stroke_width=2,
                            fill_color=PAPER_BG if i==1 else KEY_AMBER,fill_opacity=1).move_to(end)
            bar = VGroup(tick)
            if x:
                bar.add(Line(start,end,color=KEY_AMBER,stroke_width=6))
            bars.append(bar.add(marker))
        begin(6)
        play(6, .32, *(FadeOut(t) for t in texts), FadeOut(marks))
        play(6, .95, LaggedStart(*(TransformFromCopy(f,b) for f,b in zip(feet,bars)),lag_ratio=.25))
        begin(7)
        brace = Brace(VGroup(panels[0],panels[1]), RIGHT, buff=.08,color=ACCENT_RED)
        k = math("K=2", 28, ACCENT_RED).next_to(brace, UP, buff=.08)
        play(7, .68, Create(brace), FadeIn(k), panels[2].animate.set_fill(opacity=0)
             .set_stroke(width=1), ids[2].animate.set_opacity(.36), bars[2].animate.set_opacity(.36))
        self.wait_until(scene_duration)
