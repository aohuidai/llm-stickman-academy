"""From a distance axis to one head's causal attention bias."""
import json
from pathlib import Path

from manim import (
    Arrow, Circle, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, LaggedStart,
    LEFT, Line, MathTex, Rectangle, RIGHT, Square, Text, Transform,
    TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE,
)


class Scene02DistanceBias(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_distance_bias")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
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
        self.add_section_header("EP 32 / FIG. 3", "把距离写进因果矩阵")
        self.add(make_paper_badge("示例  ·  Press et al.  ·  Fig. 3").shift(.2*LEFT + .1*UP))

        def math(tex, size=31, color=INK):
            return MathTex(tex, font_size=size, color=color)

        def word(label, size=24):
            return Text(label, font="Georgia", font_size=size, color=INK)

        words = ["The", "big", "gray", "cat"]
        origin = 5.7*LEFT + 1.28*UP
        ticks = [origin + r*1.39*RIGHT for r in range(4)]
        points = [p + .73*r*DOWN for r, p in enumerate(ticks)]
        axis = Arrow(origin + .17*LEFT, ticks[-1] + .55*RIGHT, buff=0, color=MUTED,
                     stroke_width=2, tip_length=.12)
        ruler = VGroup(axis, math("r").next_to(axis, RIGHT, buff=.07))
        for r, p in enumerate(ticks):
            ruler.add(Line(p+.07*DOWN, p+.07*UP, color=MUTED),
                      math(str(r)).move_to(p+.28*UP + (.24*RIGHT if r == 0 else 0*RIGHT)))

        def marker(r):
            return Circle(radius=.09, color=KEY_AMBER, stroke_width=3,
                          fill_color=PAPER_BG if r == 1 else KEY_AMBER, fill_opacity=1)

        ends = VGroup(*(marker(r).move_to(ticks[r]+.86*UP) for r in (1, 3)))
        names = VGroup(*(word(w).next_to(m, UP, buff=.12) for w, m in zip(("gray", "The"), ends)))
        begin(0)
        play(0, .35, Create(ruler), FadeIn(ends), FadeIn(names))
        play(0, .95, ends.animate.shift(.86*DOWN))
        begin(1)
        vertical = Arrow(origin+2.65*DOWN, origin+.68*UP, buff=0, color=MUTED,
                         stroke_width=2, tip_length=.12)
        ylabel = math("b").next_to(vertical, LEFT, buff=.1).align_to(vertical, UP)
        zero = math("b(0)=0", 28).next_to(origin + 1.65*DOWN, RIGHT, buff=.16)
        side = .85

        def center(i, j):
            return (3.2+(j-1.5)*side)*RIGHT + (.2+(1.5-i)*side)*UP

        cells = [[Square(side_length=side, stroke_color=RULE_LINE, stroke_width=1.3,
                         fill_color=CARD_BG, fill_opacity=.7).move_to(center(i, j))
                  for j in range(4)] for i in range(4)]
        table = VGroup(*(c for row in cells for c in row))
        labels = VGroup(*(word(w).next_to(cells[0][j], UP, buff=.15) for j,w in enumerate(words)),
                        *(word(w).next_to(cells[i][0], LEFT, buff=.17) for i,w in enumerate(words)))
        play(1, .90, Create(vertical), FadeIn(ylabel), FadeIn(zero), FadeIn(table), FadeIn(labels))
        begin(2)
        segments, guides, nodes = VGroup(), VGroup(), VGroup()
        for r,p in enumerate(points):
            nodes.add((marker(r) if r in (1, 3) else Dot(radius=.055, color=ACCENT_RED)).move_to(p))
            if r:
                segments.add(Line(points[r-1], p, color=ACCENT_RED, stroke_width=3))
                guides.add(DashedLine(ticks[r], p, color=MUTED, stroke_width=1.4, dash_length=.07))
        formula = math(r"b=-r/2", 36, ACCENT_RED).move_to((-3.65,-1.25,0))
        play(2, .94, LaggedStart(*(Create(s) for s in segments), lag_ratio=.85),
             LaggedStart(*(Create(g) for g in guides), lag_ratio=.85), FadeIn(nodes), FadeIn(formula))
        begin(3)
        drops, values = VGroup(), VGroup()
        for r in (1, 3):
            drops.add(Arrow(ticks[r]+.16*RIGHT, points[r]+.16*RIGHT, buff=.03,
                            color=ACCENT_RED, stroke_width=2.4, tip_length=.13))
            values.add(math(f"{-r/2:.2f}", 29, ACCENT_RED).next_to(nodes[r], DOWN, buff=.14))
        play(3, .92, *(TransformFromCopy(guides[r-1], a) for r,a in zip((1,3), drops)), FadeIn(values))
        begin(4)
        graph = VGroup(ruler, vertical, ylabel, segments, nodes, guides, formula)
        play(4, .32, FadeOut(VGroup(ends, names, drops, values, zero)),
             graph.animate.scale(.68).move_to((-3.35,1.56,0)))

        baseline = -1.75
        xs = [-5.54,-4.24,-2.94,-1.64]
        base = Line((xs[0]-.54,baseline,0),(xs[-1]+.54,baseline,0), color=MUTED, stroke_width=2)

        def column(x, score):
            height = .78*score
            if score:
                shape = Rectangle(width=.56, height=height, stroke_width=1.5, color=KEY_AMBER,
                                  fill_color=KEY_AMBER, fill_opacity=.55)
                shape.move_to((x,baseline+height/2,0))
            else:
                shape = Line((x-.28,baseline,0),(x+.28,baseline,0),color=KEY_AMBER,stroke_width=3)
            return VGroup(shape, math(f"{score:g}", 29).next_to(shape, UP, buff=.10))

        bars = [column(x,s) for x,s in zip(xs,(2,1,2,0))]
        tokens = VGroup(*(word(w).move_to((x,baseline-.30,0)) for w,x in zip(words,xs)))
        for j in (0,2):
            tokens.add(marker(3 if j==0 else 1).scale(.65).next_to(tokens[j], LEFT, buff=.09))
        play(4, .58, Create(base), FadeIn(tokens), *(FadeIn(b) for b in bars))
        play(4, .97, *(Transform(b, column(x,s)) for b,x,s in zip(bars,xs,(.5,0,1.5,0))))
        begin(5)

        def entry(i,j):
            r = i-j
            tile = cells[i][j].copy().set_fill(["#E4EAF0","#EFDBCD","#E6C1AB","#DBAA90"][r],1)
            return VGroup(tile, math(f"{-r/2:g}" if r else "0").move_to(tile))

        last = [entry(3,j) for j in range(4)]
        play(5, .96, LaggedStart(*(TransformFromCopy(nodes[r],last[3-r]) for r in range(4)),lag_ratio=.72))
        begin(6)
        for r in range(3):
            play(6,(r+1)*.32,LaggedStart(*(TransformFromCopy(last[3-r],entry(i,i-r))
                                           for i in range(2,r-1,-1)), lag_ratio=.42))
        begin(7)
        masks = []
        for i in range(4):
            for j in range(i+1,4):
                tile = cells[i][j]
                hatch = VGroup()
                for k in range(-3,4):
                    offset = k*side/4
                    lo, hi = max(-side/2,-side/2-offset), min(side/2,side/2-offset)
                    hatch.add(Line(center(i,j)+lo*RIGHT+(lo+offset)*UP,
                                   center(i,j)+hi*RIGHT+(hi+offset)*UP,
                                   color=RULE_LINE, stroke_width=.95))
                masks.append(VGroup(hatch,math(r"-\infty",30,MUTED).move_to(tile)))
        play(7,.61,LaggedStart(*(FadeIn(m) for m in masks),lag_ratio=.26))
        outline = Rectangle(width=4*side,height=side,color=QUERY_BLUE,stroke_width=3).move_to(
            (center(3,0)+center(3,3))/2)
        link = Arrow(labels[-1].get_left()+.09*LEFT, (xs[-1]+.27,baseline+.12,0),
                     buff=.04,color=QUERY_BLUE,stroke_width=2,tip_length=.13)
        play(7,.94,Create(outline),Create(link),labels[-1].animate.set_color(QUERY_BLUE),
             tokens[3].animate.set_color(QUERY_BLUE))
        self.wait_until(scene_duration)
