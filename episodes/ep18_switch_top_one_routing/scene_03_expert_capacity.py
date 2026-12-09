"""Expert capacity, overflow and residual addition in a four-token group."""
import json
from pathlib import Path

from manim import (
    Create, DOWN, Ellipse, FadeIn, FadeOut, LaggedStart, Line, MathTex,
    MoveAlongPath, Rectangle, RIGHT, Text, Transform, TransformFromCopy,
    UP, VGroup, VMobject,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene03ExpertCapacity(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_expert_capacity")
        beats = scene["beats"]
        scene_duration = scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        def formula(tex, x, y, color=INK, size=34):
            return MathTex(tex, color=color, font_size=size).move_to((x, y, 0))

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 18 / FIG. 3", "容量截断")
        self.add(make_paper_badge("Fedus et al., 2021 · Fig. 3 / Eq. 3")
                 .move_to((6.36, -2.53, 0), aligned_edge=RIGHT + DOWN))
        self.add(Text("示例", font=SANS_FONT, color=MUTED, font_size=20).move_to((6, 2.78, 0)))

        columns = (-1.7, 1.7)
        experts = VGroup(*(formula(fr"E_{j+1}", x, 2.1, HEAD_PLUM) for j, x in enumerate(columns)))
        values = ((".80", ".20"), (".60", ".40"), (".70", ".30"), (".30", ".70"))
        tokens, rows, rings = VGroup(), VGroup(), VGroup()
        for i, pair in enumerate(values):
            y = 1.36 - .77*i
            tokens.add(formula(fr"x_{i+1}", -3.7, y, QUERY_BLUE))
            row = VGroup(*(formula(p, x, y, KEY_AMBER) for p, x in zip(pair, columns)))
            rows.add(row)
            winner = row[0 if i < 3 else 1]
            rings.add(Ellipse(width=1.16, height=.58, color=HEAD_PLUM, stroke_width=2).move_to(winner))

        begin(0)
        play(0, .44, FadeIn(experts), LaggedStart(*(FadeIn(VGroup(t, r)) for t, r in zip(tokens, rows)), lag_ratio=.18))
        play(0, .93, LaggedStart(*(Create(r) for r in rings), lag_ratio=.48))

        # Queue labels begin beside their slots so admission is a visible step.
        ys = [-1.5 + .77*(k+.5) for k in range(3)]
        destinations = [(columns[0], y, 0) for y in ys] + [(columns[1], ys[0], 0)]
        begin(1)
        play(1, .88, FadeOut(rows), FadeOut(rings), experts.animate.set_y(-1.87),
             LaggedStart(*(t.animate.move_to((x-1.24, y, z))
                           for t, (x, y, z) in zip(tokens, destinations)), lag_ratio=.16))

        def slot(x, k):
            return Rectangle(width=1.64, height=.77, color=MUTED, stroke_width=1.5).move_to((x, ys[k], 0))

        slots = [[slot(x, k) for k in range(3)] for x in columns]
        cap_y = -1.5 + 2*.77
        limit = Line((-2.65, cap_y, 0), (2.65, cap_y, 0), color=ACCENT_RED, stroke_width=2.5)
        ratio = formula(r"\frac{T}{N}=\frac{4}{2}=2", -4.72, 1.53)
        begin(2)
        play(2, .52, FadeIn(ratio), *(Create(s) for col in slots for s in col[:2]))
        play(2, .92, Create(limit))

        cap = formula("C=2", 3.18, cap_y, ACCENT_RED, 30)
        factor = formula(r"c=1.00", -4.72, .74, KEY_AMBER)
        begin(3)
        play(3, .32, FadeIn(factor), FadeIn(cap))
        accepted = (0, 1, 3)
        play(3, .92, LaggedStart(*(tokens[i].animate.move_to(destinations[i]) for i in accepted), lag_ratio=.48),
             *(slots[j][k].animate.set_fill(QUERY_BLUE, .10) for j, k in ((0, 0), (0, 1), (1, 0))))

        begin(4)
        play(4, .4, tokens[2].animate.move_to(destinations[2]).set_color(ACCENT_RED))
        overflow = Ellipse(width=.89, height=.54, color=ACCENT_RED, stroke_width=2).move_to(tokens[2])
        play(4, .86, Create(overflow), slots[1][1].animate.set_stroke(KEY_AMBER, 2.6))

        # The bypass follows the outside margin before it returns to output row three.
        output_y = [1.32-.74*i for i in range(4)]
        bypass = VMobject(color=ACCENT_RED, stroke_width=2)
        bypass.start_new_path(tokens[2].get_center())
        bypass.add_cubic_bezier_curve_to((-.7, 2.18, 0), (5.9, 2.26, 0), (5.9, .89, 0))
        bypass.add_cubic_bezier_curve_to((5.9, .41, 0), (5.53, output_y[2], 0), (4.22, output_y[2], 0))
        residual = tokens[2].copy().set_z_index(2)
        begin(5)
        play(5, .70, FadeOut(cap), Create(bypass), MoveAlongPath(residual, bypass))
        zero = formula("+0", 0, 0, MUTED).next_to(residual, RIGHT, buff=.14)
        play(5, .96, FadeOut(bypass), FadeIn(zero))

        begin(6)
        outputs = VGroup()
        arrivals = []
        for i in accepted:
            base = formula(fr"x_{i+1}+", 4.36, output_y[i], QUERY_BLUE)
            term = formula(values[i][0 if i < 3 else 1] + fr"E_{1 if i < 3 else 2}(x_{i+1})",
                           0, 0, VALUE_GREEN, 28).next_to(base, RIGHT, buff=.10)
            outputs.add(base, term)
            arrivals.append(TransformFromCopy(tokens[i], term))
        play(6, .36, *(FadeIn(base) for base in outputs[::2]))
        play(6, .92, LaggedStart(*arrivals, lag_ratio=.35))

        begin(7)
        expanded = formula("C=3", 3.18, cap_y+.77, ACCENT_RED, 30)
        play(7, .35, FadeOut(outputs), FadeOut(residual), FadeOut(zero), FadeOut(overflow),
             limit.animate.shift(UP*.77), FadeIn(expanded),
             Transform(factor, formula("c=1.50", -4.72, .74, KEY_AMBER)),
             tokens[2].animate.set_color(QUERY_BLUE))
        play(7, .57, Create(slots[0][2].set_fill(QUERY_BLUE, .10)), Create(slots[1][2]),
             slots[1][1].animate.set_stroke(MUTED, 1.5))
        play(7, 1, limit.animate.shift(DOWN*.77), Transform(expanded, cap),
             Transform(factor, formula("c=1.00", -4.72, .74, KEY_AMBER)),
             FadeOut(slots[0][2]), FadeOut(slots[1][2]), FadeIn(overflow),
             tokens[2].animate.set_color(ACCENT_RED))
        self.wait_until(scene_duration)
