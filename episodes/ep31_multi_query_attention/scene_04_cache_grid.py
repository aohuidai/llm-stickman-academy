"""Count the live KV cache for one layer and one sequence."""
import json
from pathlib import Path

from manim import (
    Arrow, Brace, Circle, Create, DashedVMobject, DOWN, FadeIn, FadeOut,
    LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform,
    RIGHT, SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def math_at(expr, x, y, color=INK, size=30):
    return MathTex(expr, font_size=size, color=color).move_to((x, y, 0))


def label(words, x, y, size=22):
    return Text(words, font=SANS_FONT, font_size=size, color=MUTED).move_to((x, y, 0))


def rule(x1, y1, x2, y2, color=MUTED, width=1.3):
    return Line((x1, y1, 0), (x2, y2, 0), color=color, stroke_width=width)


class Scene04CacheGrid(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_cache_grid")
        beats = scene["beats"]
        scene_duration = scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            b = beats[i]
            self.play_timed(b["start"] + fraction * (b["end"] - b["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 31 / 04", "逐格计数")
        badge = make_paper_badge("Shazeer, 2019 · §3").shift(.24 * LEFT + .14 * UP)
        tokens = VGroup(label("示例", 0, 0, 21),
                        *(make_token_pill(w) for w in ("Fast", "Transformer", "Decoding")),
                        DashedVMobject(Rectangle(width=.86, height=.49, color=MUTED,
                                                stroke_width=1.4), num_dashes=18))
        tokens.arrange(RIGHT, buff=.23).move_to((-6.22, 2.58, 0), aligned_edge=LEFT)
        self.add(tokens, badge)

        colors = (KEY_AMBER, VALUE_GREEN)
        # Carry the preceding scene's shared cache, two queries and outputs into the comparison.
        data = json.loads((Path(__file__).parent / "paper_brief.json").read_text("utf-8"))["running_example"]
        former = VGroup()
        old_rows = VGroup()
        for i, (x, values) in enumerate(zip((-1.30, .79), (data["K_shared"], data["V_shared"]))):
            former.add(math_at("KV"[i], x, 1.16, colors[i], 34))
            for j, values_j in enumerate(values):
                y = .57 - .55*j
                for k, n in enumerate(values_j):
                    cx = x + (k-.5)*.745
                    old_rows.add(Rectangle(width=.745, height=.55, color=colors[i], stroke_width=1.2,
                                           fill_opacity=.09, fill_color=colors[i]).move_to((cx,y,0)))
                    former.add(math_at(str(n), cx, y, colors[i]))
        former.add(SurroundingRectangle(old_rows, buff=.27, color=HEAD_PLUM, stroke_width=1.5),
                   math_at("O=AV", -.30, -2.15, size=36))
        queries = VGroup()
        for i, y in enumerate((1.10, -.82)):
            query = math_at(rf"q_{i+1}", -3.95, y+.40, QUERY_BLUE)
            arrow = Arrow(LEFT*.24, RIGHT*.24 if i == 0 else LEFT*.24+UP*.48,
                          color=QUERY_BLUE, buff=0, stroke_width=3, tip_length=.15)
            queries.add(VGroup(query, arrow.move_to((-4.75,y,0))))
            result = "0.79,0.42" if i == 0 else "0.42,0.79"
            former.add(math_at(rf"o_{i+1}=({result})",4.28,y,VALUE_GREEN,38))
            indices = VGroup(*(math_at(str(n),0,0,MUTED,24) for n in (1,2,3)))
            indices.arrange(RIGHT,buff=.36).move_to((4.28,y-.50,0))
            former.add(indices, Circle(radius=.18,color=ACCENT_RED,stroke_width=1.8).move_to(indices[i]))
        self.add(former, old_rows, queries)

        headings = VGroup(label("MHA", -3.15, 1.99), label("MQA", 3.15, 1.99))
        rows, cells, rulers, dims, symbolic, names, breaks = (VGroup() for _ in range(7))
        for track, y in enumerate((.96, -.77, .10)):
            xs = (-3.86,-1.75) if track < 2 else (2.23,4.48)
            for i, x in enumerate(xs):
                c = colors[i]
                name = "KV"[i] + (rf"_{track+1}" if track < 2 else "")
                names.add(math_at(name,x,y+.57,c))
                board_rows, board_cells = VGroup(), VGroup()
                for j in range(3):
                    cy = y + (1-j)*.245
                    board_rows.add(Rectangle(width=1.40,height=.245,color=c,stroke_width=1.4,
                                             fill_color=c,fill_opacity=.09).move_to((x,cy,0)))
                    for dx in (-.35,.35):
                        board_cells.add(Rectangle(width=.70,height=.245,color=c,stroke_width=1.4,
                                                  fill_color=c,fill_opacity=.09).move_to((x+dx,cy,0)))
                rows.add(board_rows)
                cells.add(board_cells)
                # Capped exterior rulers measure exactly the three rows and two columns.
                rx, ry = x-.80, y-.47
                rulers.add(rule(rx,y-.3675,rx,y+.3675),rule(x-.70,ry,x+.70,ry))
                for sign in (-1,1):
                    ey, ex = y+sign*.3675, x+sign*.70
                    rulers.add(rule(rx-.045,ey,rx+.045,ey),rule(ex,ry-.045,ex,ry+.045))
                for a,b,px,py in (("3","t",rx-.17,y),("2","d",x,ry-.17)):
                    dims.add(math_at(a,px,py,MUTED,23))
                    symbolic.add(math_at(b,px,py,MUTED,25))
                # Paper knockouts and diagonal cuts mark elided positions on both rulers.
                for px,py,angle in ((rx,y,0),(x,ry,1.5708)):
                    glyph = VGroup(Rectangle(width=.14,height=.13,stroke_width=0,
                                             fill_color=PAPER_BG,fill_opacity=1),
                                   rule(-.06,-.05,.06,.005),rule(-.06,.01,.06,.065))
                    breaks.add(glyph.rotate(angle).move_to((px,py,0)))

        begin(0)
        play(0,.42,FadeOut(former),ReplacementTransform(old_rows,VGroup(*rows[4:])),
             FadeIn(headings), *(Transform(q,q.copy().arrange(DOWN,buff=.12).move_to((-5.82,y,0)))
                                for q,y in zip(queries,(.96,-.77))))
        guides = VGroup(*(rule(p.get_left()[0],2.28,p.get_right()[0],2.28,HEAD_PLUM) for p in tokens[1:4]))
        play(0,.52,Create(guides))
        play(0,1,FadeIn(names),LaggedStart(*(ReplacementTransform(guides[j],VGroup(*(r[j] for r in rows[:4])))
                                            for j in range(3)),lag_ratio=.32))
        begin(1)
        play(1,1,ReplacementTransform(rows,cells),Create(rulers),FadeIn(dims))

        left = MathTex("2",r"\times",r"2\times3\times2","=24",color=INK,font_size=38).move_to((-3.15,-2.11,0))
        right = MathTex(r"2\times3\times2","=12",color=INK,font_size=38).move_to((2.65,-2.11,0))
        left[0].set_color(HEAD_PLUM)

        def scan(boards):
            return LaggedStart(*(cell.animate.set_fill(opacity=.46) for board in boards for cell in board),
                               lag_ratio=.32)

        begin(2)
        play(2,.87,scan(cells[:4]))
        play(2,1,FadeIn(left))
        begin(3)
        play(3,.74,scan(cells[4:]))
        play(3,1,TransformFromCopy(left[2],right[0]),FadeIn(right[1]))
        begin(4)
        play(4,1,ReplacementTransform(dims,symbolic),FadeIn(breaks))
        begin(5)
        brace = Brace(VGroup(*cells[:4]),LEFT,buff=.46,color=HEAD_PLUM)
        h = MathTex("h",color=HEAD_PLUM,font_size=31).next_to(brace,LEFT,buff=.07)
        generic = VGroup(math_at("2htd",-3.15,-2.11,size=41),math_at("2td",2.65,-2.11,size=41))
        query_range = math_at(r"q_1,\ldots,q_h", -5.83,.43,QUERY_BLUE,25)
        play(5,1,Create(brace),FadeIn(h),ReplacementTransform(left,generic[0]),
             ReplacementTransform(right,generic[1]),ReplacementTransform(VGroup(*(q[0] for q in queries)),query_range))

        begin(6)
        frames = VGroup(*(SurroundingRectangle(VGroup(*cells[a:b],*names[a:b],*symbolic[2*a:2*b]),
                                               color=RULE_LINE,buff=.09,stroke_width=2)
                          for a,b in ((0,4),(4,6))))
        scope = VGroup(label("单层",0,0,19),label("单序列",0,0,19)).arrange(RIGHT,buff=.49)
        scope.move_to((3.25,1.25,0))
        scope.add(SurroundingRectangle(scope[0],color=RULE_LINE,buff=.08,stroke_width=1.4),
                  Brace(scope[1],DOWN,buff=.04,color=MUTED).stretch_to_fit_height(.11))
        play(6,1,Create(frames),FadeIn(scope))

        begin(7)
        unit = .29
        base = -3.86
        bars = VGroup()
        for boards,y in ((cells[:4],.78),(cells[4:],-.52)):
            bar = VGroup()
            for i,board in enumerate(boards):
                for _ in board:
                    bar.add(Rectangle(width=unit,height=.46,stroke_color=PAPER_BG,stroke_width=1.2,
                                      fill_opacity=.80,fill_color=colors[i%2]))
            bar.arrange(RIGHT,buff=0).move_to((base,y,0),aligned_edge=LEFT)
            bars.add(bar)
        play(7,.26,FadeOut(VGroup(frames,scope,rulers,symbolic,breaks,brace,h,names)),
             *(cell.animate.stretch_to_fit_width(unit).stretch_to_fit_height(.16)
               for board in cells for cell in board))
        zero = rule(base,-1.01,base,1.28)
        ratio = math_at(r"\frac{2td}{2htd}=\frac{1}{h}",4.59,-.52,size=39)
        play(7,.80,*(ReplacementTransform(cell,block) for boardset,bar in zip((cells[:4],cells[4:]),bars)
                   for cell,block in zip((c for board in boardset for c in board),bar)),
             *(title.animate.next_to(bar,LEFT,buff=.35) for title,bar in zip(headings,bars)),
             FadeOut(query_range),FadeOut(VGroup(*(q[1] for q in queries))),
             Create(zero),generic[0].animate.next_to(bars[0],RIGHT,buff=.22),
             generic[1].animate.next_to(bars[1],RIGHT,buff=.22),FadeIn(ratio))
        self.wait_until(scene_duration)

