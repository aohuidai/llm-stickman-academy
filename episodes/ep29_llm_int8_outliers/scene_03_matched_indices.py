"""Match hidden indices across the two factors of a linear projection."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, Line,
    Rectangle, ReplacementTransform, RIGHT, Transform, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import AcademicScene, INK
from projection import AMBER, BLUE, RED, W, X, box, grid, math


class Scene03MatchedIndices(AcademicScene):
    scene_id = "scene_03_matched_indices"

    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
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
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        backdrop = self.add_paper_backdrop(show_grid=True)
        for line in backdrop:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 29 / 03", "示例 · 内积拆分")
        badge = make_paper_badge("Dettmers et al., 2022 · Fig. 2").shift(LEFT*.22 + UP*.10)

        x = grid(X, -3.15, .65, BLUE, r"X", heat=64)
        w = grid(W, 3.15, .65, AMBER, r"W")
        x_col = VGroup(x[2], x[6])
        w_row = VGroup(w[4], w[5])
        xc, wr = box(x_col, RED), box(w_row, RED)
        criterion = math(r"O=\{k:\max_t |X_{tk}|>6\}", size=39)
        begin(0)
        play(0, .35, FadeIn(x), FadeIn(badge))
        play(0, .85, Create(xc), FadeIn(criterion))

        begin(1)
        sets = math(r"O=\{3\},\qquad R=\{1,2,4\}", size=39)
        play(1, .62, Transform(criterion, sets))

        # Route the leader below X so the fourth column remains legible.
        a, b = xc.get_bottom(), wr.get_left()
        knee = a + DOWN*.34
        elbow = knee.copy()
        elbow[0] = -.45
        link = VGroup(Line(a, knee), Line(knee, elbow),
                      Arrow(elbow, b, buff=.03, tip_length=.14)).set_color(RED)
        link.set_stroke(width=2)
        begin(2)
        play(2, .38, FadeIn(w))
        play(2, .85, Create(link), Create(wr))

        begin(3)
        # Open space beside the third column before sliding it out.
        last_col = VGroup(x[3], x[7])
        play(3, .27, FadeOut(link), last_col.animate.shift(RIGHT*.63))
        play(3, .82, x_col.animate.shift(RIGHT*.515), xc.animate.shift(RIGHT*.515),
             w_row.animate.shift(LEFT*.515), wr.animate.shift(LEFT*.515),
             Transform(criterion, math(r"X_{:,3}\,W_{3,:}:\quad(2\times1)(1\times2)", size=37)))

        begin(4)
        play(4, .26, x_col.animate.shift(LEFT*.515), xc.animate.shift(LEFT*.515),
             w_row.animate.shift(RIGHT*.515), wr.animate.shift(RIGHT*.515),
             last_col.animate.shift(LEFT*.63))
        # Keep the destination visible as the four summands regroup.
        output = VGroup()
        for row in range(2):
            for col in range(2):
                active = row == 0 and col == 0
                tile = Rectangle(width=.78, height=.47, stroke_color=BLUE,
                                 stroke_width=2 if active else 1.2, fill_color=BLUE,
                                 fill_opacity=.50 if active else .16)
                tile.move_to((-5.35 + .78*col, -1.37 - .47*row, 0))
                output.add(tile)
        output.add(math("C", color=INK).next_to(output, UP, buff=.15))
        first_row = box(x[:4], BLUE)
        first_col = box([w[j] for j in (0, 2, 4, 6)], AMBER)
        play(4, .85, ReplacementTransform(xc, first_row), ReplacementTransform(wr, first_col), FadeIn(output),
             Transform(criterion, math(r"C_{11}=X_{1,:}\,W_{:,1}", size=39)))

        begin(5)
        products = [r"\tfrac18\cdot1", r"\tfrac14\cdot1", r"64\cdot\tfrac12", r"1\cdot1"]
        positions = [-4.6, -1.55, 1.55, 4.6]
        terms = [math(tex, pos, .65, RED if k == 2 else BLUE, 46)
                 for k, (tex, pos) in enumerate(zip(products, positions))]
        pairs = [VGroup(x[k][1], w[2*k][1]) for k in range(4)]
        remaining = VGroup(x[-1], w[-1], first_row, first_col, *x[4:8],
                           *(w[j] for j in (1, 3, 5, 7)),
                           *(x[k][0] for k in range(4)), *(w[2*k][0] for k in range(4)))
        play(5, .22, FadeOut(remaining))
        pluses = VGroup(*(math("+", pos, .65, INK, 34) for pos in (-3.075, 0, 3.075)))
        play(5, .88, LaggedStart(*(ReplacementTransform(pair, term)
                                  for pair, term in zip(pairs, terms)), lag_ratio=.16),
             FadeIn(pluses))

        begin(6)
        regular = math(r"\tfrac18+\tfrac14+1", -3.15, .65, BLUE, 46)
        outlier = math(r"64\cdot\tfrac12=32", 3.15, .65, RED, 46)
        play(6, .23, FadeOut(pluses), terms[3].animate.shift(DOWN*.85))
        play(6, .85, ReplacementTransform(VGroup(terms[0], terms[1], terms[3]), regular),
             ReplacementTransform(terms[2], outlier),
             Transform(criterion, math(r"C_{11}=\square+32", size=39)))

        begin(7)
        plus = math("+", 0, .65, INK, 42)
        play(7, .55, Transform(regular, math("1.375", -1.05, .65, BLUE, 46)),
             Transform(outlier, math("32", .82, .65, RED, 46)), FadeIn(plus))
        play(7, .92, Transform(criterion, math(r"C_{11}=1.375+32=33.375", size=43)))
        self.wait_until(scene_duration)

