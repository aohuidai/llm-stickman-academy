"""Compare the two marginalizations under a shared retrieval-weight change."""
import json
from pathlib import Path

from manim import (
    Arrow, Circle, Create, DashedLine, DOWN, FadeIn, FadeOut, Indicate, LEFT,
    Line, MathTex, Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle,
    Text, Transform, TransformFromCopy, UP, VGroup, ValueTracker, always_redraw,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    RULE_LINE, SERIF_FONT, VALUE_GREEN,
)


class Scene05EvidencePaths(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_evidence_paths")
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
        self.add_section_header("EP 27 / RAG", "权重与证据路径")
        badge = make_paper_badge("Lewis et al., 2020 · Fig. 1 / §2.1").shift(LEFT*.26 + DOWN*.12)

        def math(tex, x, y, color=INK, size=29):
            return MathTex(tex, font_size=size, color=color).move_to((x, y, 0))

        def label(word, x, y, size=22, color=INK):
            return Text(word, font=SERIF_FONT, font_size=size, color=color).move_to((x, y, 0))

        def box(content, width, height, color):
            frame = Rectangle(width=width, height=height, color=color, stroke_width=1.4,
                              fill_color=CARD_BG, fill_opacity=1).move_to(content)
            return VGroup(frame, content)

        colors = (KEY_AMBER, VALUE_GREEN)
        def stack(values, x, y, scale, height=.13):
            bars = VGroup()
            for value, color in zip(values, colors):
                width = scale*value
                bars.add(Rectangle(width=width, height=height, stroke_width=0,
                                   fill_color=color, fill_opacity=.85).move_to((x+width/2, y, 0)))
                x += width
            return bars

        weight = ValueTracker(.60)
        ruler = always_redraw(lambda: stack((weight.get_value(), 1-weight.get_value()), -2, 2.25, 4, .20))
        def weights(a):
            return VGroup(math(rf"A\;{a:.2f}", -2.88, 2.25, colors[0]),
                          math(rf"B\;{1-a:.2f}", 2.88, 2.25, colors[1]))
        shares = weights(.6)
        headings = VGroup(label("Sequence", -5.35, 2.25, 28), label("Token", 5.38, 2.25, 28))
        headings.add(Line((0, 1.86, 0), (0, -2.32, 0), color=RULE_LINE, stroke_width=1))
        cols = (1.76, 4.48)
        for word, lx, rx in zip(("柯南", "道尔"), (-4.95, -3.71), cols):
            headings.add(label(word, lx, 1.72), label(word, rx, 1.72))

        probs = ((.90, .20), (.30, .80))
        docs, left_rows, right_rows, weighted, terms, edges = (VGroup() for _ in range(6))
        for i, (row, y, c) in enumerate(zip(probs, (1.10, .10), colors)):
            docs.add(box(math("AB"[i], -6.02, y, c), .46, .46, c))
            left_rows.add(math(rf"{row[0]:.2f}\times {row[1]:.2f} = {row[0]*row[1]:.2f}", -3.71, y))
            for j, x in enumerate(cols):
                right_rows.add(box(math(f"{row[j]:.2f}", x-.45, y), .82, .48, c))
                edge = Line((x+.02, y, 0), (x+.39, y, 0), color=c)
                edges.add(edge)
                terms.add(math(f"{(.6,.4)[i]*row[j]:.2f}", x+.82, y, c, 25))
            weighted.add(math(rf"{(10.8,9.6)[i]:.2f}\%", -.99, y, c))
            edges.add(Line((-2.38, y, 0), (-1.85, y, 0), color=c))
            for edge in edges[-3:]:
                edge.add_updater(lambda m, row_id=i: m.set_stroke(
                    width=1+8*(weight.get_value() if row_id == 0 else 1-weight.get_value())))

        result_origins = (-5.90, .65)
        def score(value, x):
            return math(rf"{100*value:.2f}\%", x+4.70, -1.43, HEAD_PLUM, 36)
        seqbar = stack((.108,.096), result_origins[0], -1.43, 12, .22)
        tokbar = stack((.2904,), result_origins[1], -1.43, 12, .22).set_color(HEAD_PLUM)
        seqnum, toknum = (score(v,x) for v,x in zip((.204,.2904), result_origins))
        colbars, sums = VGroup(), VGroup()
        for x, values in zip(cols, ((.54,.12),(.12,.32))):
            colbars.add(stack(values, x-.83, -.49, 2.05))
            sums.add(math(f"{sum(values):.2f}", x, -.85))
        multiply = VGroup(Circle(radius=.19, color=HEAD_PLUM, stroke_width=1.5),
                          math(r"\times", 0, 0, HEAD_PLUM)).move_to((3.12,-.85,0))
        links = VGroup(*(Line(a,b,color=RULE_LINE,stroke_width=2) for a,b in
                         ((sums[0].get_right()+RIGHT*.12,multiply.get_left()),
                          (multiply.get_right(),sums[1].get_left()+LEFT*.12))))
        begin(0)
        self.add(badge, ruler)
        play(0,.43,FadeIn(headings),FadeIn(shares),FadeIn(docs),FadeIn(left_rows),FadeIn(right_rows))
        play(0,.92,FadeIn(edges),FadeIn(weighted),FadeIn(terms),FadeIn(colbars),FadeIn(sums),
             FadeIn(links),FadeIn(multiply),FadeIn(seqbar),FadeIn(tokbar),FadeIn(seqnum),FadeIn(toknum))
        begin(1)
        play(1,.85,weight.animate.set_value(.20),Transform(shares,weights(.20)))
        begin(2)
        play(2,.82,*(Transform(obj,math(rf"{v:.2f}\%",obj.get_x(),obj.get_y(),c))
                     for obj,v,c in zip(weighted,(3.60,19.20),colors)))
        def old_end(bar):
            p = bar.get_right()
            return DashedLine(p+DOWN*.22,p+UP*.29,dash_length=.065,color=MUTED,stroke_width=2)
        marks = VGroup(old_end(seqbar),old_end(tokbar)).set_z_index(1)
        begin(3)
        play(3,.22,Create(marks[0]))
        play(3,.88,Transform(seqbar,stack((.036,.192),-5.90,-1.43,12,.22)),
             Transform(seqnum,score(.228,-5.90)))
        begin(4)
        play(4,.86,*(Transform(t,math(f"{v:.2f}",t.get_x(),t.get_y(),colors[i//2],25))
                     for i,(t,v) in enumerate(zip(terms,(.18,.04,.24,.64)))),
             *(Transform(b,stack(v,x-.83,-.49,2.05)) for b,v,x in
               zip(colbars,((.18,.24),(.04,.64)),cols)),FadeOut(sums),FadeOut(links))
        sums = VGroup(*(math(v,x,-.85) for x,v in zip(cols,("0.42","0.68"))))
        begin(5)
        play(5,.38,TransformFromCopy(colbars,sums),Create(links),Create(marks[1]))
        play(5,.87,Indicate(multiply,color=HEAD_PLUM),Transform(toknum,score(.2856,.65)),
             Transform(tokbar,stack((.2856,),.65,-1.43,12,.22).set_color(HEAD_PLUM)))

        def path_cell(pair, value, x):
            letters = VGroup(*(math(k,0,0,colors["AB".index(k)],24) for k in pair)).arrange(RIGHT,buff=.03)
            content = VGroup(letters,math(rf"{value:.2f}\%",0,0,size=20)).arrange(DOWN,buff=.025)
            return box(content.move_to((x,-2.02,0)),1.18,.52,RULE_LINE)
        paths = VGroup(*(path_cell(p,v,x) for p,v,x in zip(
            ("AA","BB","AA","AB","BA","BB"),(3.60,19.20,.72,11.52,.96,15.36),
            (-4.9,-2.3,1.12,2.50,3.88,5.26))))
        begin(6)
        play(6,.15,FadeOut(marks),FadeOut(terms),FadeOut(weighted))
        play(6,.56,*(TransformFromCopy(row,p) for row,p in zip(left_rows,paths[:2])),
             *(TransformFromCopy(VGroup(edges[3*a],edges[3*b+1]),p)
               for (a,b),p in zip(((0,0),(0,1),(1,0),(1,1)),paths[2:])))
        highlight = SurroundingRectangle(paths[3],color=HEAD_PLUM,buff=.035,stroke_width=2)
        play(6,.75,Create(highlight),Indicate(right_rows[0],color=colors[0]))
        play(6,.98,Indicate(right_rows[3],color=colors[1]))

        def card(word,x,y,w,color=INK):
            return box(label(word,x,y),w,.67,color)
        question = card("谁写福尔摩斯", -5.38,.2,1.89)
        encoder = card("查询编码",-3.1,1.25,1.58)
        index = card("索引",-.69,1.25,1.25,KEY_AMBER)
        passages = VGroup(*(box(math(k,1.17,y,c),.60,.50,c)
                            for k,y,c in zip("AB",(1.62,.85),colors)))
        generator = card("BART",2.62,-.35,1.36,HEAD_PLUM)
        answer = card("柯南·道尔",5.38,-.35,1.76)
        def arrow(a,b,c=MUTED):
            return Arrow(a,b,buff=.045,stroke_width=2,color=c,tip_length=.13)
        wires = VGroup(arrow(question.get_right(),encoder.get_left()),
                       arrow(encoder.get_right(),index.get_left()),
                       *(arrow(index.get_right(),p.get_left(),c) for p,c in zip(passages,colors)),
                       *(arrow(p.get_right(),generator.get_top()+RIGHT*dx,c)
                         for p,dx,c in zip(passages,(.43,-.43),colors)),
                       arrow(question.get_bottom(),generator.get_left()))
        # The two conditional predictions share parameters and merge at the answer.
        for sign,c in zip((1,-1),colors):
            mid = (4.01,-.35+sign*.33,0)
            wires.add(Line(generator.get_right(),mid,color=c,stroke_width=2),
                      arrow(mid,answer.get_left(),c))
        inner = math(r"\mathbf d^\top\mathbf q",-1.83,1.62,KEY_AMBER,23)
        begin(7)
        play(7,.31,ReplacementTransform(docs,index),TransformFromCopy(paths[0],passages),
             ReplacementTransform(VGroup(headings[-4],headings[-3]),answer),
             FadeOut(VGroup(*headings[:-4],*headings[-2:],left_rows,right_rows,edges,
                            seqbar,tokbar,seqnum,toknum,sums,multiply,links,colbars,
                            paths,highlight,ruler,shares)),FadeIn(question))
        play(7,.75,FadeIn(encoder),FadeIn(generator),Create(wires),FadeIn(inner))
        spare = card("?",-.44,2.11,1.25,KEY_AMBER)
        play(7,.98,TransformFromCopy(index,spare))
        self.wait_until(scene_duration)
