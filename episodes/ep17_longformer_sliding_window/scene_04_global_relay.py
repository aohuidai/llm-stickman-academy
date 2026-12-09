"""Figure 2(d): a global position relays information across two updates."""
import json
from pathlib import Path

from manim import (
    Arrow, BraceBetweenPoints, Circle, Create, Dot, DOWN, FadeIn, FadeOut,
    LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT,
    Square, Text, Transform, TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, MUTED, PAPER_BG, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene04GlobalRelay(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_global_relay")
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
        self.add_section_header("EP 17 / FIG. 2d", "全局中继")
        badge = make_paper_badge("Beltagy et al., 2020 · Fig. 2(d)").shift(.26*LEFT+.06*UP)

        def math(tex, size=29, color=INK):
            return MathTex(tex, font_size=size, color=color)

        def label(value):
            return Text(value, font=SANS_FONT, font_size=22, color=MUTED)

        def cell(row, col, color, opacity):
            return Square(.28, stroke_color=RULE_LINE, stroke_width=.8, fill_color=color,
                          fill_opacity=opacity).move_to((-5.85+.28*(col-.5), 2.42-.28*(row-.5), 0))

        matrix = VGroup(*(VGroup(*(cell(i, j, QUERY_BLUE if abs(i-j)<=1 else CARD_BG,
                                         .47 if abs(i-j)<=1 else .8) for j in range(1, 17)))
                          for i in range(1, 17)))
        axis = VGroup(*(Dot(radius=.045, color=MUTED) for _ in range(16)))
        axis.arrange(RIGHT, buff=.22).move_to((-3.55, .1, 0))
        xs, ys = (2., 3.6, 5.35), (-1.65, .05, 1.75)
        nodes = [[Circle(radius=.13, color=HEAD_PLUM if j==1 else MUTED, stroke_width=2.3,
                         fill_color=PAPER_BG, fill_opacity=1).move_to((x, y, 0))
                  for j, x in enumerate(xs)] for y in ys]
        source, relay, target = (nodes[i][i] for i in range(3))
        titles = VGroup(*(VGroup(math(str(n)), label(word)).arrange(DOWN, buff=.09)
                          .move_to((x, 2.48, 0)) for x, n, word in
                          zip(xs, (10, 1, 16), ("Beltagy", "首位", "末尾"))))
        sources = label("来源").move_to((-4.58, 2.77, 0))
        queries = label("查询").scale(.84).move_to((-6.14, .25, 0))
        ring = Circle(radius=.20, color=HEAD_PLUM, stroke_width=2.6).move_to(matrix[0][0])
        self.add(axis, badge, source, target)
        begin(0)
        play(0, .63, ReplacementTransform(axis, matrix), FadeIn(titles), FadeIn(sources), FadeIn(queries))
        play(0, .94, Create(ring), FadeIn(relay))

        def outline(row, col, color):
            return Square(.28, color=color, stroke_width=3.4).move_to(matrix[row-1][col-1])

        focus = outline(1, 10, VALUE_GREEN)
        dest = outline(16, 1, QUERY_BLUE)
        read = Arrow(matrix[0][9].get_top()+UP*.29, matrix[0][0].get_top()+UP*.29,
                     buff=0, color=VALUE_GREEN, stroke_width=2, tip_length=.13)
        begin(1)
        play(1, .55, LaggedStart(*(c.animate.set_fill(HEAD_PLUM, .53) for c in matrix[0]),
                                 lag_ratio=.13), FadeOut(sources))
        play(1, .91, Create(focus), Create(read))
        begin(2)
        play(2, .71, LaggedStart(*(row[0].animate.set_fill(HEAD_PLUM, .53)
                                   for row in matrix[1:]), lag_ratio=.13))
        play(2, .94, Create(dest))

        def edge(a, b, color):
            return Arrow(a.get_center(), b.get_center(), buff=.165, color=color,
                         stroke_width=3.3, tip_length=.16)

        first, second = edge(source, relay, VALUE_GREEN), edge(relay, target, VALUE_GREEN)
        levels = VGroup(*(math(r"\ell="+str(i), 25, MUTED).move_to((.61, y, 0))
                          for i, y in enumerate(ys)))
        extra = VGroup(*(nodes[i][j] for i in range(3) for j in range(3) if i!=j))
        context = VGroup(*(edge(nodes[i][j], nodes[i+1][j], RULE_LINE)
                           for i in range(2) for j in range(3)))
        spark = Dot(source.get_center(), radius=.088, color=VALUE_GREEN)
        begin(3)
        play(3, .47, FadeOut(read), FadeIn(sources), FadeIn(levels), FadeIn(extra), FadeIn(context),
             dest.animate.set_stroke(opacity=.45))
        play(3, .92, TransformFromCopy(focus, spark), Create(first), context.animate.set_opacity(.38))
        begin(4)
        play(4, .79, spark.animate.move_to(relay))
        play(4, .96, relay.animate.set_fill(VALUE_GREEN, .72))
        begin(5)
        play(5, .44, Transform(focus, dest.copy().set_stroke(opacity=1)), FadeOut(dest), Create(second))
        play(5, .95, spark.animate.move_to(target))
        begin(6)
        braces = VGroup(*(BraceBetweenPoints((5.69, a+.13, 0), (5.69, b-.13, 0),
                                             direction=RIGHT, color=MUTED)
                          for a, b in zip(ys, ys[1:])))
        path = math(r"10^{(0)}\to1^{(1)}\to16^{(2)}", 29).move_to((3.55, -2.13, 0))
        play(6, .77, target.animate.set_fill(VALUE_GREEN, .72), Create(braces), FadeIn(path))

        begin(7)
        layer_diagram = VGroup(source, relay, target, spark, titles, levels, extra,
                               context, first, second, braces, path)
        selection = VGroup(*(outline(16, j, QUERY_BLUE) for j in (1, 15, 16)))
        play(7, .24, FadeOut(layer_diagram), Transform(focus, selection[0]),
             Create(selection[1]), Create(selection[2]))
        bars, indices, links = VGroup(), VGroup(), VGroup()
        total = math(r"\sum", 49, HEAD_PLUM).move_to((3.45, -.58, 0))
        for x, j, h in zip((1.85, 3.45, 5.05), (1, 15, 16), (.78, .44, 1.12)):
            bar = Rectangle(width=.57, height=h, stroke_width=1.2, color=QUERY_BLUE,
                            fill_color=QUERY_BLUE, fill_opacity=.52).move_to((x, .78+h/2, 0))
            bars.add(bar)
            indices.add(math(str(j), 27).next_to(bar, DOWN, buff=.09))
            links.add(Line(indices[-1].get_bottom()+DOWN*.09, total.get_top()+UP*.09,
                           color=MUTED, stroke_width=1.4))
        caption = label("权重示意").move_to((3.45, 2.53, 0))
        formula = math(r"\sum_j a_{16j}v_j", 39).next_to(total, DOWN, buff=.34)
        play(7, .62, *(TransformFromCopy(matrix[15][j-1], bar)
                      for j, bar in zip((1, 15, 16), bars)), FadeIn(indices), FadeIn(caption))
        play(7, .94, Create(links), FadeIn(total), FadeIn(formula))
        self.wait_until(scene_duration)

