"""From question-global attention to an annotated extractive answer."""
import json
from pathlib import Path

from manim import (
    Brace, Create, Dot, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, Line,
    MathTex, Rectangle, ReplacementTransform, RIGHT, Square, SurroundingRectangle,
    Text, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def label(word, size=23, color=INK):
    return Text(word, font=SANS_FONT, font_size=size, color=color)


def math(tex, size=32, color=INK):
    return MathTex(tex, font_size=size, color=color)


def matrix(n, global_count=2, *, mode="combined", side=4.48, x=-3.05, y=.17):
    pitch = side / n
    cells = VGroup()
    for i in range(n):
        for j in range(n):
            local = abs(i-j) <= 1
            global_cell = min(i, j) < global_count
            if mode == "combined":
                active = local or global_cell
                color = HEAD_PLUM if global_cell else VALUE_GREEN
                opacity = .64 if i < global_count or not global_cell else .40
            else:
                active = (mode == "dense" or mode == "local" and local
                          or mode == "dilated" and abs(i-j) in (0, 2)
                          or mode == "global" and (local or global_cell))
                color, opacity = VALUE_GREEN, .66
            cell = Square(side_length=pitch, stroke_color=RULE_LINE, stroke_width=.55,
                          fill_color=color if active else CARD_BG,
                          fill_opacity=opacity if active else .73)
            cells.add(cell.move_to((x+(j+.5-n/2)*pitch, y+(n/2-i-.5)*pitch, 0)))
    return cells


class Scene05QuestionSpan(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_question_span")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction*(beat["end"]-beat["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())

        self.add_section_header("EP 17 / FIG. 2", "从问题定位答案")
        badge = make_paper_badge("Beltagy et al., 2020").shift(.18*LEFT+.06*UP)
        example = label("示例", 20, MUTED).move_to((5.95, 2.82, 0))
        single, full, prefix = matrix(16, 1), matrix(16), matrix(8)

        def dividers(cells, n):
            corner = cells[2*n+2].get_corner(UP+LEFT)
            return VGroup(Line((cells.get_left()[0], corner[1], 0),
                               (cells.get_right()[0], corner[1], 0)),
                          Line((corner[0], cells.get_bottom()[1], 0),
                               (corner[0], cells.get_top()[1], 0))).set_stroke(INK, 2)

        rules, short_rules = dividers(full, 16), dividers(prefix, 8)
        leaders = VGroup()
        for i, word in enumerate(("首位", "作者")):
            cell = full[i*16]
            tag = label(word, 16, HEAD_PLUM).next_to(cell, LEFT, buff=.35)
            leaders.add(VGroup(tag, Line(tag.get_right()+RIGHT*.05, cell.get_left(),
                                         color=HEAD_PLUM, stroke_width=1.6)))
        prompt = VGroup(label("首位", 39, HEAD_PLUM), label("作者", 39, HEAD_PLUM))
        prompt.arrange(RIGHT, buff=.28).move_to((2.64, .55, 0))
        begin(0)
        self.add_to_stage(badge, example, single, prompt)
        play(0, .78, ReplacementTransform(single, full), TransformFromCopy(prompt, leaders),
             FadeIn(rules))

        begin(1)
        ids = (1, 2, 9, 10, 11)
        boxes, tiles = VGroup(), VGroup()
        for k, j in enumerate(ids):
            cell = full[9*16+j-1]
            boxes.add(SurroundingRectangle(cell, buff=0, color=INK, stroke_width=2.6))
            color = HEAD_PLUM if k < 2 else VALUE_GREEN
            tile = Square(.66, color=color, fill_color=color, fill_opacity=.13)
            tile.move_to((1+k*.78+(.38 if k >= 2 else 0), .25, 0))
            tiles.add(VGroup(tile, math(str(j), 29, color).move_to(tile)))
        keys = VGroup(label("问题", 22, HEAD_PLUM).next_to(tiles[:2], UP),
                      label("局部", 22, VALUE_GREEN).next_to(tiles[2:], UP))
        row = math("i=10").next_to(tiles, DOWN, buff=.43)
        play(1, .34, FadeOut(prompt), LaggedStart(*(Create(b) for b in boxes), lag_ratio=.22))
        play(1, .85, LaggedStart(*(TransformFromCopy(b, t) for b,t in zip(boxes, tiles)),
                                 lag_ratio=.13), FadeIn(keys), FadeIn(row))

        begin(2)
        def region(cells, color):
            return SurroundingRectangle(cells, buff=0, color=color, stroke_width=2.2)

        top = region(full[:32], HEAD_PLUM)
        left = region(VGroup(*(full[i*16+j] for i in range(2,16) for j in (0,1))), HEAD_PLUM)
        cross = region(VGroup(full[0], full[17]), INK)
        terms = VGroup(math("2n", 36, HEAD_PLUM), math("+"), math("2(n-2)", 36, HEAD_PLUM),
                       math("+"), math("3(n-2)-2", 36, VALUE_GREEN))
        terms.arrange(RIGHT, buff=.13).move_to((2.7,.5,0))
        play(2, .55, FadeOut(VGroup(boxes, tiles, keys, row)), Create(top), Create(left))
        play(2, .9, Create(cross), FadeIn(terms))

        def counts(n):
            values = (2*n, 2*(n-2), 3*(n-2)-2)
            colors = (HEAD_PLUM, "#A284CF", VALUE_GREEN)
            bars = VGroup(*(Rectangle(width=v*.047, height=.32, stroke_width=0,
                                      fill_color=c, fill_opacity=.78) for v,c in zip(values,colors)))
            bars.arrange(RIGHT,buff=.025).move_to((.42,.49,0),aligned_edge=LEFT)
            equation = math("+".join(map(str,values))+"="+str(sum(values)),42)
            equation.next_to(bars,DOWN,buff=.26).align_to(bars,LEFT)
            return VGroup(bars, equation, math(f"n={n}").next_to(bars,UP,buff=.28).align_to(bars,LEFT))

        begin(3)
        small_count, large_count = counts(8), counts(16)
        play(3,.8, FadeOut(VGroup(top,left,cross,leaders)), ReplacementTransform(full,prefix),
             ReplacementTransform(rules,short_rules), ReplacementTransform(terms,small_count))
        begin(4)
        full, rules = matrix(16), dividers(full,16)
        byline = label("Iz Beltagy   Matthew E. Peters   Arman Cohan",19,MUTED)
        byline.next_to(large_count,DOWN,buff=.41).align_to(large_count,LEFT)
        play(4,.8, ReplacementTransform(prefix,full), ReplacementTransform(short_rules,rules),
             ReplacementTransform(small_count,large_count), FadeIn(byline))

        begin(5)
        # Map the two measured (length, count) pairs using a common linear scale.
        def point(n,count):
            return (.62+.24*n,-.72+.023*count,0)
        a,b = point(8,44),point(16,100)
        plot = VGroup(Line(point(0,0),point(19,0)),Line(point(0,0),point(0,109))).set_stroke(MUTED,1.5)
        trend = Line(a,b,color=VALUE_GREEN,stroke_width=3.4)
        for p,tex in ((a,"(8,44)"),(b,"(16,100)")):
            plot.add(Dot(p,radius=.065,color=VALUE_GREEN),math(tex,25).next_to(p,UP,buff=.14))
        increments = VGroup()
        for k in range(7):
            color = HEAD_PLUM if k<4 else VALUE_GREEN
            increments.add(Square(.22,stroke_width=0,fill_color=color,fill_opacity=.72)
                           .move_to((.79+.26*k+.14*(k>=2)+.14*(k>=4),-1.39,0)))
        slope = math(r"\Delta C=2+2+3=7",30).next_to(increments,RIGHT,buff=.25)
        play(5,.54, ReplacementTransform(large_count,plot), FadeOut(byline), Create(trend))
        play(5,.9, FadeIn(increments), FadeIn(slope))

        begin(6)
        play(6,.19, FadeOut(VGroup(plot,trend,increments,slope)))
        def track(y,color):
            dots = VGroup(*(Dot((1.06+i*.356,y,0),radius=.051,color=color) for i in range(14)))
            return VGroup(Line(dots[0],dots[-1],color=color,stroke_width=1.4),dots)
        states,starts,ends = track(1.45,MUTED),track(.49,HEAD_PLUM),track(-.22,VALUE_GREEN)
        outputs = VGroup(*(Dot((-.59,full[i*16].get_y(),0),radius=.043,color=MUTED)
                           for i in range(2,16)))
        labels = VGroup(*(label(word,20,color).next_to(t,LEFT,buff=.21)
                          for word,t,color in (("正文",states,MUTED),("起点",starts,HEAD_PLUM),
                                               ("终点",ends,VALUE_GREEN))))
        head = label("预测层",19,MUTED).move_to((3.38,.98,0))
        play(6,.49,FadeIn(outputs),TransformFromCopy(outputs,states),FadeIn(labels[0]))
        play(6,.92,TransformFromCopy(states,starts),TransformFromCopy(states,ends),
             FadeIn(labels[1:]),FadeIn(head))

        begin(7)
        marks = VGroup()
        for index,t,color in ((9,starts,HEAD_PLUM),(10,ends,VALUE_GREEN)):
            dot = Dot((1.06+(index-3)*.356, t.get_y(), 0), radius=.051)
            marks.add(VGroup(Dot(dot.get_center(),radius=.093,color=color),
                             math(str(index),23,color).next_to(dot,DOWN,buff=.09)))
        name = label("Iz Beltagy",36).move_to((3.37,-1.36,0))
        brace = Brace(name,DOWN,buff=.06,color=INK)
        annotation = label("标注",18,MUTED).next_to(brace,DOWN,buff=.06)
        play(7,.38,FadeIn(marks))
        play(7,.87,TransformFromCopy(marks,brace),FadeIn(name),FadeIn(annotation))

        begin(8)
        mini = [matrix(16,mode=mode,side=2.32,x=x,y=.35) for mode,x in
                zip(("dense","local","dilated","global"),(-4.8,-1.6,1.6,4.8))]
        captions = VGroup(*(label(s,22).next_to(m,DOWN,buff=.23) for s,m in
                          zip(("(a) 全连","(b) 滑窗","(c) 空洞滑窗","(d) 组合"),mini)))
        play(8,.49,FadeOut(VGroup(outputs,states,starts,ends,labels,head,marks,name,brace,annotation,rules)),
             ReplacementTransform(full,mini[3]))
        play(8,.75,*(FadeIn(m) for m in mini[:3]),FadeIn(captions))
        selected = VGroup(*(region(mini[2][8*16+j],KEY_AMBER) for j in (6,8,10)))
        play(8,.95,Create(region(mini[2],KEY_AMBER)),Create(selected))
        self.wait_until(scene_duration)

