"""Vector-wise INT8 accumulation and the FP16 outlier product."""
import json
from pathlib import Path

from manim import (
    Create, DOWN, FadeIn, FadeOut, LEFT, MathTex, Rectangle,
    ReplacementTransform, RIGHT, SurroundingRectangle, Transform, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    QUERY_BLUE, RULE_LINE, VALUE_GREEN,
)


def formula(tex, x=0, color=INK):
    return MathTex(tex, color=color, font_size=35).move_to((x, -1.75, 0))


def matrix(values, title, x, color, *, indexed=False, decimals=None):
    rows, cols = len(values), len(values[0])
    cells = VGroup()
    for i, row in enumerate(values):
        for j, value in enumerate(row):
            tile = Rectangle(width=1.67, height=.79, stroke_width=1.4,
                             stroke_color=RULE_LINE, fill_color=color, fill_opacity=.12)
            label = format(value, f".{decimals}f" if decimals else ".10g")
            number = MathTex(label, font_size=32, color=INK)
            if number.width > 1.45:
                number.scale_to_fit_width(1.45)
            cell = VGroup(tile, number)
            if indexed:
                index = MathTex(f"{i+1},{j+1}", font_size=16, color=color)
                index.move_to(tile.get_corner(LEFT+UP) + RIGHT*.09 + DOWN*.045,
                              aligned_edge=LEFT+UP)
                cell.add(index)
                number.shift(DOWN*.075)
            cell.move_to((x + (j-(cols-1)/2)*1.67, .55 + ((rows-1)/2-i)*.79, 0))
            cells.add(cell)
    heading = MathTex(title, font_size=36, color=color).next_to(cells, UP, buff=.22)
    return VGroup(cells, heading)


def outline(cells, color):
    return SurroundingRectangle(cells, buff=-.025, color=color, stroke_width=3)


class Scene04TwoProducts(AcademicScene):
    scene_id = "scene_04_two_products"

    def construct(self):
        root = Path(__file__).parent
        audio_dir = root / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == self.scene_id)
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction*(beat["end"]-beat["start"]), *animations)

        backdrop = self.add_paper_backdrop(show_grid=True)
        for line in backdrop:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 29 / LLM.int8()", "两路乘积")
        badge = make_paper_badge("示例 · Dettmers et al., 2022").shift(LEFT*.2 + UP*.1)

        example = json.loads((root / "paper_brief.json").read_text("utf-8-sig"))["running_example"]
        regular = example["regular"]
        keep = [k-1 for k in example["R"]]
        left, right = -3.15, 3.15
        x = matrix([[row[k] for k in keep] for row in example["X"]],
                   "X_R", left, QUERY_BLUE)
        w = matrix([example["W"][k] for k in keep], "W_R", right, KEY_AMBER)
        caption = formula("R=(1,2,4)")
        begin(0)
        self.add(x, w, badge)
        play(0, .55, FadeIn(caption))

        begin(1)
        rows = VGroup(*(outline(x[0][k:k+3], QUERY_BLUE) for k in (0, 3)))
        play(1, .70, Create(rows), Transform(caption, formula(
            r"m_t=\max_k |(X_R)_{tk}|,\quad m=\binom{1}{1}", left, QUERY_BLUE)))

        begin(2)
        cols = VGroup(*(outline(w[0][j::2], KEY_AMBER) for j in range(2)))
        play(2, .65, FadeOut(rows), Create(cols), Transform(caption, formula(
            r"n_j=\max_k |(W_R)_{kj}|,\quad n=(1,2)", right, KEY_AMBER)))

        begin(3)
        emphasis = outline(x[0][:2], QUERY_BLUE)
        play(3, .70, FadeOut(cols), Create(emphasis),
             Transform(x, matrix(regular["X_i8"], r"Q_X\quad\mathrm{INT8}", left, QUERY_BLUE)),
             Transform(w, matrix(regular["W_i8"], r"Q_W\quad\mathrm{INT8}", right, KEY_AMBER)),
             Transform(caption, formula(
                 r"(Q_X)_{tk}=\mathrm{round}_{\rm even}(127(X_R)_{tk}/m_t),\quad"
                 r"(Q_W)_{kj}=\mathrm{round}_{\rm even}(127(W_R)_{kj}/n_j)").scale_to_fit_width(11.9)))

        begin(4)
        acc = matrix(regular["acc_i32"], r"A=Q_X Q_W\quad\mathrm{INT32}", 0, HEAD_PLUM)
        play(4, .34, FadeOut(emphasis), x.animate.scale(.72).shift(RIGHT*1.35),
             w.animate.scale(.72).shift(LEFT*1.35), FadeOut(caption))
        caption = formula(r"A_{11}=16\cdot127+32\cdot127+127\cdot127=22225")
        focus = outline(acc[0][0], HEAD_PLUM)
        play(4, .76, ReplacementTransform(VGroup(x, w), acc), FadeIn(caption))
        play(4, .92, Create(focus))

        begin(5)
        main = matrix(regular["regular_f16"], r"C_R\quad(\approx)", left, QUERY_BLUE,
                      indexed=True, decimals=5)
        play(5, .72, FadeOut(focus), ReplacementTransform(acc, main), Transform(caption, formula(
            r"(C_R)_{tj}=\mathrm{FP16}\!\left(A_{tj}\,{m_t n_j\over127^2}\right)")))

        begin(6)
        outlier = matrix(example["outlier_f16"], r"C_O\quad\mathrm{FP16}", right,
                         ACCENT_RED, indexed=True)
        play(6, .60, FadeIn(outlier), Transform(caption, formula(
            r"C_O=X_{:,3} W_{3,:}=\binom{64}{32}\begin{pmatrix}1/2 & -1/4\end{pmatrix}",
            color=ACCENT_RED)))

        begin(7)
        plus = MathTex("+", font_size=46, color=MUTED).move_to((0, .55, 0))
        result = matrix(example["mixed"], r"C_{\rm mix}", 0, VALUE_GREEN, indexed=True)
        play(7, .25, FadeIn(plus), Transform(caption, formula(
            r"(C_{\rm mix})_{tj}=\mathrm{FP16}\!\left((C_R)_{tj}+(C_O)_{tj}\right)")))
        play(7, .80, FadeOut(plus), FadeOut(main[1]), FadeOut(outlier[1]),
             *(cell.animate.move_to(target) for branch in (main, outlier)
               for cell, target in zip(branch[0], result[0])))
        self.remove(main, outlier, *main[0], *outlier[0])
        self.add(result)
        self.wait_until(scene_duration)
