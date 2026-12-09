"""Figure 1, first round: serial proposals and one parallel verification."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, CurvedArrow, DashedLine, DOWN, FadeIn, FadeOut, LaggedStart,
    LEFT, Line, MathTex, Rectangle, RIGHT, Text, Transform, TransformFromCopy,
    UP, VGroup,
)

from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, INK, KEY_AMBER, MUTED, PAPER_BG, QUERY_BLUE,
    SANS_FONT, VALUE_GREEN,
)


class Scene02DraftVerification(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_draft_verification")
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

        self.add_section_header("EP 07", "并行验证")
        badge = make_paper_badge("Leviathan et al., 2023 · Fig. 1 / Alg. 1").shift(LEFT*.25 + UP*.13)
        words = ("[START]", "japan", "'", "s", "benchmark", "bond")
        rail = VGroup(*(make_token_pill(w, INK if i == 0 else KEY_AMBER,
                                       PAPER_BG if i == 0 else "#F6DFBC", 30)
                        for i, w in enumerate(words)), MathTex(r"\cdots", color=MUTED))
        rail.arrange(RIGHT, buff=.48).scale_to_fit_width(12.20).set_y(2.40)
        links = VGroup(*(CurvedArrow(a.get_right()+RIGHT*.035, b.get_left()+LEFT*.035,
                                    angle=-.85, tip_length=.095, stroke_width=2, color=KEY_AMBER)
                         for a, b in zip(rail, rail[1:])))
        draft = MathTex(r"x_i\sim", r"q_i", r"(\,\cdot\mid x_{<i})", font_size=42, color=INK)
        draft[1].set_color(KEY_AMBER)
        draft.move_to((0, .25, 0))
        begin(0)
        self.add(badge, rail[0], draft)
        for i in range(1, len(rail)):
            play(0, i/6, Create(links[i-1]), TransformFromCopy(rail[i-1], rail[i]))

        # Keep a common scale and origin so successive prefixes align by token.
        mini = rail.copy().scale(.395).arrange(RIGHT, buff=.065)
        ys = (1.00, .58, .16, -.26, -.68, -.99, -1.30)
        left_rows, arrows, distributions = VGroup(), VGroup(), VGroup()
        for i, y in enumerate(ys):
            if i == 5:
                prefix = MathTex(r"\vdots", font_size=21, color=MUTED)
                prefix.move_to((-3.45, y, 0))
                dist = prefix.copy().set_x(3.5)
            else:
                prefix = mini[:i+1].copy()
                prefix.move_to((-6.18, y, 0), aligned_edge=LEFT)
                sub = str(i+1) if i < 5 else r"\gamma+1"
                label = MathTex("p_{"+sub+"}", font_size=26, color=QUERY_BLUE)
                label.move_to((.98, y, 0))
                cells = VGroup(*(Rectangle(width=.73, height=.27, stroke_width=1.3,
                                          color=QUERY_BLUE, fill_color="#DCE6FA", fill_opacity=1)
                                 for _ in range(4)),
                               MathTex(r"\cdots", font_size=24, color=QUERY_BLUE),
                               Rectangle(width=.73, height=.27, stroke_width=1.3,
                                         color=QUERY_BLUE, fill_color="#DCE6FA", fill_opacity=1))
                cells.arrange(RIGHT, buff=.08).move_to((1.78, y, 0), aligned_edge=LEFT)
                dist = VGroup(label, cells)
                arrows.add(Arrow((-.43,y,0), (.44,y,0), buff=.025, tip_length=.13,
                                 stroke_width=1.8, color=QUERY_BLUE))
            left_rows.add(prefix)
            distributions.add(dist)
        headings = VGroup(Text("条件前缀", font=SANS_FONT, font_size=23, color=INK),
                          MathTex(r"(\gamma+1)\times V", font_size=31, color=QUERY_BLUE))
        headings[0].move_to((-6.18, 1.55, 0), aligned_edge=LEFT)
        headings[1].move_to((3.91, 1.55, 0))
        begin(1)
        play(1, .22, FadeOut(draft), FadeIn(headings[0]))
        play(1, .67, LaggedStart(*(TransformFromCopy(rail[:len(row)] if i != 5 else rail[-1], row)
                                  for i, row in enumerate(left_rows)), lag_ratio=.12))
        play(1, .92, Create(arrows), FadeIn(distributions), FadeIn(headings[1]))

        begin(2)
        branch = Text("全过", font=SANS_FONT, font_size=22, color=QUERY_BLUE).move_to((-2.52,-2.03,0))
        last = distributions[-1][0].copy().next_to(branch, RIGHT, buff=.36)
        slot = Rectangle(width=.85, height=.44, color=QUERY_BLUE, stroke_width=1.5)
        slot.next_to(last, RIGHT, buff=1.48)
        guide = DashedLine(last.get_right()+RIGHT*.12, slot.get_left()+LEFT*.08,
                           dash_length=.12, color=QUERY_BLUE, stroke_width=2)
        guide.add_tip(tip_length=.13)
        play(2, .25, TransformFromCopy(distributions[-1][0], last), FadeIn(branch),
             Create(guide), FadeIn(slot))
        play(2, .40, FadeOut(VGroup(last, branch, guide, slot)))

        def accepted(token):
            result = token.copy()
            result[0].set_stroke(VALUE_GREEN).set_fill(VALUE_GREEN, opacity=1)
            result[1].set_color(PAPER_BG)
            return result

        play(2, .73, LaggedStart(*(Transform(t, accepted(t)) for t in rail[1:5]), lag_ratio=.55))
        strike = Line(rail[5].get_left()+RIGHT*.07, rail[5].get_right()+LEFT*.07,
                      color=ACCENT_RED, stroke_width=2.5)
        focus = MathTex("p_5", r",\quad", "q_5", font_size=37, color=INK).set_y(-2.03)
        focus[0].set_color(QUERY_BLUE)
        focus[2].set_color(KEY_AMBER)
        obsolete = VGroup(left_rows[-2:], distributions[-2:], arrows[-1], rail[-1], links[-1])
        play(2, .98, rail[5][0].animate.set_stroke(ACCENT_RED, 2.8), Create(strike),
             obsolete.animate.set_color(MUTED).set_opacity(.42),
             TransformFromCopy(distributions[4][0], focus[0]), FadeIn(focus[1]),
             TransformFromCopy(rail[5][1], focus[2]))
        self.wait_until(scene_duration)