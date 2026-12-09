"""Factorized word embeddings, from table sizes to the row space of P."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Brace, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, Indicate,
    LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT,
    SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, INK, KEY_AMBER, MUTED, PAPER_BG, QUERY_BLUE, SANS_FONT,
    VALUE_GREEN,
)


def math(tex, size=35, color=INK):
    return MathTex(tex, font_size=size, color=color)


def table(rows, cols, width, height, color, selected=None):
    """Schematic stripes with the active word row in saturated ink."""
    stripes = VGroup()
    for i in range(rows):
        cells = VGroup(*(Rectangle(
            width=width / cols, height=height / rows,
            stroke_color=PAPER_BG, stroke_width=1.4, fill_color=color,
            fill_opacity=.85 if i == selected else .21 + .055 * ((i + j) % 3),
        ) for j in range(cols))).arrange(RIGHT, buff=0)
        stripes.add(cells)
    return stripes.arrange(DOWN, buff=0)


class Scene02EmbeddingRank(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_embedding_rank")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *anims):
            b = beats[i]
            self.play_timed(b["start"] + fraction * (b["end"] - b["start"]), *anims)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())

        self.add_section_header("EP 15 / ALBERT", "Factorized embedding parameterization")
        badge = make_paper_badge("Lan et al. / ICLR 2020").shift(.24 * LEFT + .14 * UP)
        u = table(6, 8, 3.05, 2.3, QUERY_BLUE, 2).move_to((-4.05, .35, 0))
        narrow = table(6, 3, 1.48, 2.3, QUERY_BLUE, 2).move_to(u, aligned_edge=LEFT)
        def dimension(block, tex):
            brace = Brace(block, UP, buff=.08, color=MUTED)
            return VGroup(brace, math(tex, 32).next_to(brace, UP, buff=.10))

        cap = dimension(u, "H=768")
        uname = math(r"U\;:\;V\times E", 33, QUERY_BLUE).next_to(narrow, DOWN)
        self.add(badge, u, cap)
        begin(0)
        play(0, .78, Transform(u, narrow), Transform(cap, dimension(narrow, "E=128")),
             FadeIn(uname))

        p = table(3, 8, 2.95, 1.18, VALUE_GREEN).move_to((-.2, .53, 0))
        pname = math(r"P\;:\;E\times H", 33, VALUE_GREEN).next_to(p, DOWN)
        fan = VGroup(*(Line(u[2].get_right(), row.get_left(), color=QUERY_BLUE,
                            stroke_width=1.4) for row in p))
        # The fan starts at the row boundary, clear of the coefficient cells.
        out = table(1, 8, 3.25, .44, VALUE_GREEN, 0).move_to((4.25, .53, 0))
        outcap = dimension(out, "H=768")
        arrow = Arrow(p.get_right(), out.get_left(), buff=.12, color=MUTED, stroke_width=2)
        begin(1)
        play(1, .48, FadeIn(p, scale=.6), FadeIn(pname), Create(fan))
        play(1, .90, Create(arrow), TransformFromCopy(p, out), FadeIn(outcap))

        count = math("VE+EH").move_to((0, -2.13, 0))
        begin(2)
        play(2, .15, FadeIn(count))
        for fraction, tex in ((.40, "3{,}840{,}000+98{,}304"), (.62, "3{,}938{,}304"),
                              (.86, r"3{,}938{,}304\,/\,23{,}040{,}000\approx17.09\%")):
            play(2, fraction, Transform(count, math(tex).move_to(count)))

        # Pin miniatures above their respective work columns during the example.
        pins = VGroup()
        for block, letter, x, color in ((u, "U", -4, QUERY_BLUE), (p, "P", -.2, VALUE_GREEN)):
            icon = block.copy().scale_to_fit_height(.43)
            pins.add(VGroup(icon, math(letter, 30, color)).arrange(RIGHT, buff=.16)
                     .move_to((x, 2.15, 0)))
        example = Text("示例", font=SANS_FONT, font_size=23, color=MUTED).move_to((-5.96, 2.15, 0))
        colors = (QUERY_BLUE, KEY_AMBER)
        scalars = VGroup(*(math(f"{v:.2f}", 40, c) for v, c in zip((1, 2), colors)))
        scalars.arrange(DOWN, buff=.48).move_to((-3.72, .1, 0))
        words = VGroup(*(Text(w, font="Georgia", font_size=26, color=c)
                         .next_to(n, LEFT, buff=.38) for w, c, n in
                         zip(("model", "size"), colors, scalars)))
        bracket = lambda obj: math(r"\left[\vphantom{\begin{matrix}0\\0\end{matrix}}\right.", 40).stretch_to_fit_height(obj.height+.24)
        left = bracket(scalars).next_to(scalars, LEFT, buff=.08)
        right = left.copy().rotate(np.pi).next_to(scalars, RIGHT, buff=.08)
        begin(3)
        play(3, .36, TransformFromCopy(u, pins[0]), ReplacementTransform(p, pins[1]),
             FadeOut(VGroup(fan, arrow, out, outcap, cap, pname, uname, count)))
        play(3, .82, ReplacementTransform(u, scalars), FadeIn(VGroup(left, right, words, example)))

        def row(v, c):
            return math(r"\left[\," + r"\quad ".join(f"{n:.2f}" for n in (v, 0, v))
                        + r"\,\right]", 32, c)
        direction = row(1, VALUE_GREEN).move_to((-.2, .1, 0))
        times = math(r"\times", 28, MUTED).move_to((-2.21, .1, 0))
        equals = math("=", 30, MUTED).move_to((1.75, .1, 0))
        products = VGroup(*(row(i+1, c).move_to((4.2, n.get_y(), 0))
                            for i, (c, n) in enumerate(zip(colors, scalars))))
        begin(4)
        play(4, .29, TransformFromCopy(pins[1], direction), FadeIn(times), FadeIn(equals))
        for i, fraction in enumerate((.58, .92)):
            play(4, fraction, Indicate(scalars[i], color=colors[i]),
                 TransformFromCopy(direction, products[i]))

        origin = np.array([3.24, -.79, 0])
        dx, dy, dz = (np.array(a) for a in ((.83, -.13, 0), (-.40, -.26, 0), (0, .88, 0)))
        axes = VGroup()
        for vec, sym, length in ((dx, "x", 2.75), (dy, "y", 1.78), (dz, "z", 2.75)):
            axis = Arrow(origin, origin + length*vec, buff=0, color=MUTED, stroke_width=1.6,
                         max_tip_length_to_length_ratio=.09)
            axes.add(axis, math(sym, 24, MUTED).move_to(axis.get_end()+.21*vec/np.linalg.norm(vec)))
        axes.add(math("0", 23, MUTED).next_to(origin, DOWN, buff=.08))
        step = dx + dz
        points = VGroup(*(Dot(origin + i*step, radius=.086, color=c).set_z_index(3)
                          for i, c in zip((1, 2), colors)))
        line = Line(origin-.37*step, origin+2.65*step, color=VALUE_GREEN, stroke_width=2.4)
        coords = VGroup(*(math(f"({i},0,{i})", 27, c).next_to(dot, RIGHT, buff=.11)
                          for i, c, dot in zip((1, 2), colors, points)))
        begin(5)
        play(5, .36, *(ReplacementTransform(r, d) for r, d in zip(products, points)), FadeOut(equals))
        play(5, .84, Create(axes), Create(line), FadeIn(coords))

        bound = math(r"\operatorname{rank}(UP)\le E").move_to((0, -2.14, 0))
        span = math(r"\mathrm{Row}(P)", 30, VALUE_GREEN).move_to((4.22, 2.18, 0))
        begin(6)
        play(6, .45, Transform(line, DashedLine(line.get_start(), line.get_end(),
             color=VALUE_GREEN, dash_length=.10, stroke_width=1.8)), FadeIn(span))
        play(6, .86, FadeIn(bound))

        plot = VGroup(axes, line, points, coords, span)
        begin(7)
        play(7, .36, FadeOut(VGroup(pins, scalars, words, left, right, direction, times)),
             plot.animate.shift(6.2*LEFT))
        title = math("W=UP", 34).next_to(plot, UP, buff=.16)
        inner = bound.copy().next_to(plot, DOWN, buff=.18)
        frame = SurroundingRectangle(VGroup(plot, title, inner), buff=.16,
                                     color=VALUE_GREEN, stroke_width=1.5)
        encoder = Text("编码块", font=SANS_FONT, font_size=30, color=INK).move_to((3.1,.2,0))
        box = SurroundingRectangle(encoder, buff=.35, color=MUTED, stroke_width=1.5)
        link = Arrow(frame.get_right(), box.get_left(), buff=.12, color=MUTED, stroke_width=2)
        play(7, .65, Create(frame), FadeIn(title), Transform(bound, inner))
        play(7, .90, Create(link), Create(box), FadeIn(encoder))
        self.wait_until(scene_duration)
