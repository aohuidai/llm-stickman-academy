"""Standard attention materializes and revisits both quadratic intermediates."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DashedVMobject, Dot, DOWN, FadeIn, FadeOut, LaggedStart,
    LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT, Square,
    SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def math(tex, size=32, color=INK):
    return MathTex(tex, font_size=size, color=color)


def tiles(nrows, side, color, x, y):
    rows = VGroup()
    for i in range(nrows):
        row = VGroup()
        for j in range(4):
            cell = Square(side_length=side, stroke_color=RULE_LINE, stroke_width=1.3,
                          fill_color=color, fill_opacity=.10)
            row.add(cell.move_to((x + (j-1.5)*side, y + ((nrows-1)/2-i)*side, 0)))
        rows.add(row)
    return rows


def memory(name, x):
    frame = Rectangle(width=3.5, height=2.9, stroke_color=MUTED, stroke_width=1.5,
                      fill_color=CARD_BG, fill_opacity=.58).move_to((x, .18, 0))
    label = Text(name, font=SANS_FONT, font_size=26, color=INK).next_to(frame, UP, buff=.12)
    return VGroup(frame, label)


class Scene02HbmTraffic(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_hbm_traffic")
        beats = scene["beats"]
        scene_duration = scene["scene_duration"]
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
        self.add_section_header("EP 02 / FlashAttention", "显存往返")
        badge = make_paper_badge("Dao et al., 2022 · Algorithm 0").shift(LEFT*.2+UP*.1)
        example = make_token_pill("示例", font_size=18).move_to((-5.92, 2.65, 0))
        hbm, sram = memory("HBM", 4.5), memory("SRAM", 0)
        self.add(badge, example, hbm, sram)

        begin(0)
        play(0, .17, hbm.animate.shift(LEFT*9), sram.animate.shift(RIGHT*4.5))
        matrix = tiles(4, .69, QUERY_BLUE, 0, .18)
        words = VGroup(*(make_token_pill(w, KEY_AMBER, font_size=17).scale_to_fit_width(.58)
                         .set_x(c.get_x()).set_y(1.91) for w, c in zip("风吹过桥", matrix[0])))
        title = math(r"S=QK^\top").move_to((0, 2.64, 0))
        play(0, .34, FadeIn(matrix, scale=.65), FadeIn(words), FadeIn(title))
        rowmark = SurroundingRectangle(matrix[0], buff=.009, stroke_width=2, color=QUERY_BLUE)
        colmark = SurroundingRectangle(VGroup(*(row[0] for row in matrix)), buff=.015,
                                       stroke_width=2, color=KEY_AMBER)
        play(0, .43, Create(rowmark), Create(colmark))
        for i, row in enumerate(matrix):
            play(0, .49+.085*i, rowmark.animate.set_y(row.get_y()),
                 LaggedStart(*(c.animate.set_fill(QUERY_BLUE, (.16,.30,.50,.16)[j] if i%2 else .16)
                               for j, c in enumerate(row)), lag_ratio=.3))
        bridge = Text("桥", font=SANS_FONT, font_size=22, color=QUERY_BLUE).next_to(matrix[-1], LEFT)
        scores = VGroup(*(math(t, 23).move_to(c) for t, c in
                          zip(("0",r"\ln 2",r"\ln 4","0"), matrix[-1])))
        for j, score in enumerate(scores):
            anims = [colmark.animate.set_x(score.get_x()), FadeIn(score)]
            if j == 0:
                anims.append(FadeIn(bridge))
            play(0, .80+j*.06, *anims)

        # Both paths use the same memory ports. Four short arrows keep the
        # transfer history legible without sending a line through the grid.
        def route(symbol, write, y):
            a, b = (-1.64,y,0), (-2.64,y,0)
            arrow = Arrow(a if write else b, b if write else a, buff=0, color=ACCENT_RED,
                          stroke_width=2.3, tip_length=.12)
            return VGroup(arrow, math(symbol, 19, ACCENT_RED).next_to(arrow, UP, buff=.025))

        paths = VGroup(route("S", True, 1.12), route("S", False, .46),
                       route("P", True, -.20), route("P", False, -.86))
        s_store = tiles(4, .31, QUERY_BLUE, -5.30, .12)
        p_store = tiles(4, .31, KEY_AMBER, -3.70, .12)
        for store, color in ((s_store, QUERY_BLUE), (p_store, KEY_AMBER)):
            for i, row in enumerate(store):
                for j, cell in enumerate(row):
                    cell.set_fill(color, (.22,.42,.66,.22)[j] if i%2 else .32)
        slot_labels = VGroup(*(math(t, 30).next_to(slot, UP, buff=.15)
                               for t, slot in zip(("S","P"), (s_store,p_store))))
        begin(1)
        play(1,.14, FadeOut(rowmark), FadeOut(colmark), FadeOut(bridge),
             FadeIn(slot_labels), FadeIn(paths[0]))
        play(1,.39, LaggedStart(*(TransformFromCopy(row, dest) for row,dest in zip(matrix,s_store)),
                                lag_ratio=.38))
        scratch = tiles(1, .56, QUERY_BLUE, 4.5, .46)[0]
        def read_rows(i, store, start, span):
            # Reuse one SRAM row. Retire its previous contents at each load.
            for j, src in enumerate(store):
                loaded = src.copy().replace(scratch, stretch=True)
                anims = [TransformFromCopy(src, loaded)]
                if j:
                    anims.append(FadeOut(previous))
                play(i, start+span*(j+1)/4, *anims)
                previous = loaded
            return previous

        play(1,.45, FadeIn(paths[1]))
        loaded = read_rows(1, s_store, .45, .24)
        bars = VGroup()
        for cell, weight in zip(scratch, (1,2,4,1)):
            bar = Rectangle(width=.40, height=.30*weight, stroke_width=0,
                            fill_color=KEY_AMBER, fill_opacity=.80)
            bar.move_to((cell.get_x(), -.48+bar.height/2, 0))
            bars.add(VGroup(bar, math(str(weight), 23).next_to(bar, UP, buff=.07)))
        denom = math(r"L_4=1+2+4+1=8").set_y(-2.02)
        play(1,.96, ReplacementTransform(loaded, bars), FadeIn(denom))

        begin(2)
        probs = VGroup(*(VGroup(cell.copy().set_fill(KEY_AMBER,.15), math(r"\frac{"+str(w)+"}{8}",25)
                                .move_to(cell)) for cell,w in zip(scratch,(1,2,4,1))))
        ptitle = math(r"P=\operatorname{softmax}_{\rm row}(S)").move_to(title)
        play(2,.18, ReplacementTransform(bars, probs), Transform(title, ptitle),
             Transform(denom, math(r"\sum_j P_{4j}=1").move_to(denom)),
             FadeOut(scores), matrix.animate.set_fill(KEY_AMBER,.16))
        play(2,.29, FadeIn(paths[2]))
        play(2,.49, LaggedStart(*(TransformFromCopy(matrix[j] if j<3 else probs, row)
                                 for j,row in enumerate(p_store)), lag_ratio=.4), FadeOut(probs))
        play(2,.54, FadeIn(paths[3]))
        loaded = read_rows(2, p_store, .54, .16)
        values = VGroup(*(VGroup(cell.copy().set_fill(VALUE_GREEN,.20), math(str(v),25,VALUE_GREEN)
                                 .move_to(cell)) for cell,v in zip(scratch,(0,2,3,0)))).shift(DOWN*.83)
        vlabel = math("V",24,VALUE_GREEN).next_to(values,LEFT,buff=.12)
        result = math(r"o_4=\frac{0+4+12+0}{8}=2",36,HEAD_PLUM).move_to(denom)
        play(2,.79, ReplacementTransform(loaded,probs), FadeIn(values), FadeIn(vlabel))
        out = tiles(1,.30,HEAD_PLUM,-4.50,-.88)[0]
        olabel = math(r"O^\top",24,HEAD_PLUM).next_to(out,LEFT,buff=.13)
        play(2,.90, FadeOut(denom), TransformFromCopy(VGroup(probs,values),result),
             FadeIn(out), FadeIn(olabel))
        dot = Dot(out[-1].get_center(), radius=.093, color=HEAD_PLUM)
        play(2,.99, TransformFromCopy(result[-1][-1], dot))

        begin(3)
        # Anchor the solid example in one quadrant of the doubled square.
        small = matrix.copy().scale_to_fit_width(1.45).move_to((-.725,.925,0))
        play(3,.22, Transform(matrix,small), FadeOut(words), FadeOut(result),
             FadeOut(values), FadeOut(probs), FadeOut(vlabel),
             Transform(title, math(r"S,P\in\mathbb{R}^{N\times N}").move_to(title)))
        outline = DashedVMobject(Square(2.90, color=MUTED, stroke_width=2),num_dashes=44)
        outline.move_to((0,.20,0))
        dividers = VGroup(*(DashedVMobject(Line(a,b,color=MUTED,stroke_width=1.5))
                            for a,b in [((0,.20,0),(0,-1.25,0)),((0,.20,0),(1.45,.20,0))]))
        side = math("N",26).next_to(matrix,UP,buff=.08)
        play(3,.31, FadeIn(side))
        play(3,.61, TransformFromCopy(matrix,outline), Create(dividers),
             Transform(side,math("2N",26).next_to(outline,UP,buff=.08)))
        traffic = math(r"4N^2\ \longrightarrow\ 4(2N)^2=16N^2",35,ACCENT_RED).set_y(-2.02)
        play(3,.78, FadeIn(traffic))
        play(3,.99, outline.animate.scale(.5).move_to(matrix), FadeOut(dividers),
             FadeOut(side), FadeOut(paths), FadeOut(traffic))
        self.remove(outline)
        self.wait_until(scene_duration)

