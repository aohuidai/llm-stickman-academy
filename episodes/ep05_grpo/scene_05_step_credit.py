"""From outcome credit to step-end rewards, then from branches to KV pages."""
import json
from pathlib import Path

from manim import (
    Arrow, Brace, Create, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, Line,
    MathTex, Rectangle, ReplacementTransform, RIGHT, RoundedRectangle,
    SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene05StepCredit(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_step_credit")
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

        self.add_section_header("EP 05 / GRPO", "奖励沿哪几步回传")
        badge = make_paper_badge("DeepSeekMath · §4.1.3 · Table 5").shift(LEFT*.25 + UP*.12)

        def math(tex, size=35, color=INK):
            return MathTex(tex, font_size=size, color=color)

        def label(words, size=23, color=MUTED):
            return Text(words, font=SANS_FONT, font_size=size, color=color)

        def panel(w, h, color=RULE_LINE, fill=CARD_BG):
            return RoundedRectangle(width=w, height=h, corner_radius=.08,
                                    stroke_width=1.3, stroke_color=color,
                                    fill_opacity=1, fill_color=fill)

        ys = (1.65, .70, -.25, -1.20)
        paths = [(r"16-3-4=9", r"9\times2=18"), (r"3+4=7", r"(16-7)\times2=18"),
                 (r"16-3=13", r"13\times2=26"), (r"16-3-4=9", r"9+2=11")]
        title = label("示例").move_to((-5.87, 2.68, 0))
        root = math("q", 39, QUERY_BLUE).move_to((-6.03, .22, 0))
        rows, branches = VGroup(), VGroup()
        for i, (y, pair) in enumerate(zip(ys, paths)):
            card = panel(6.38, .74, KEY_AMBER if i == 3 else RULE_LINE).move_to((-2, y, 0))
            row = VGroup(card, math(f"o_{i+1}", 25, QUERY_BLUE).move_to((-4.85, y, 0)),
                         math(pair[0], 30).move_to((-3.47, y, 0)),
                         math(r"\to", 25, MUTED).move_to((-2.08, y, 0)),
                         math(pair[1], 30).move_to((-.57, y, 0)))
            rows.add(row)
            branches.add(Line(root.get_right()+RIGHT*.08, card.get_left(),
                              color=QUERY_BLUE, stroke_width=1.4))
        outcome = math(r"\hat A_{4,t}=-1", 42, ACCENT_RED).move_to((3.72, .22, 0))
        outcome_tag = label("结果监督").next_to(outcome, UP, buff=.30)
        steps = (rows[3][2], rows[3][4])
        arrows = VGroup(*(Arrow(obj.get_bottom()+DOWN*.04, obj.get_bottom()+DOWN*.54,
                                buff=0, color=ACCENT_RED, stroke_width=3) for obj in steps))
        braces = VGroup(*(Brace(obj, DOWN, buff=.07, color=KEY_AMBER) for obj in steps))
        endpoint = VGroup(*(math(value, 31, KEY_AMBER).next_to(br, DOWN, buff=.09)
                            for value, br in zip(("1", "0"), braces)))
        begin(0)
        self.add(title, root, branches, rows, badge)
        play(0, .31, FadeIn(outcome_tag), FadeIn(outcome), Create(arrows))
        play(0, .80, ReplacementTransform(arrows, braces), FadeOut(outcome_tag), FadeOut(outcome))
        play(0, .97, FadeIn(endpoint))

        begin(1)
        xs = (2.94, 4.93)
        raw = ((1, 1), (1, 1), (0, 0), (1, 0))
        score_rows, standardized = VGroup(), VGroup()
        for y, values in zip(ys, raw):
            row = VGroup()
            for x, v in zip(xs, values):
                cell = panel(1.65, .65).move_to((x, y, 0))
                row.add(VGroup(cell, math(str(v), 33, KEY_AMBER).move_to(cell)))
                standardized.add(math("+0.77" if v else "-1.29", 33,
                                      VALUE_GREEN if v else ACCENT_RED).move_to(cell))
            score_rows.add(row)
        frame = SurroundingRectangle(score_rows, buff=.16, color=KEY_AMBER, stroke_width=2)
        mean = math(r"\mu=5/8,\quad\sigma=\sqrt{15}/8", 31, KEY_AMBER).move_to((3.93, 2.70, 0))
        play(1, .23, LaggedStart(*(FadeIn(r) for r in score_rows[:3]), lag_ratio=.16),
             ReplacementTransform(endpoint, score_rows[3]), FadeOut(braces))
        play(1, .42, Create(frame), FadeIn(mean))
        play(1, .63, *(Transform(cell[1], z) for row, zs in zip(score_rows,
             (standardized[i:i+2] for i in range(0, 8, 2))) for cell, z in zip(row, zs)))
        span = Brace(score_rows[3], DOWN, color=HEAD_PLUM, buff=.10)
        formula = math(r"\hat A_{i,t}=\sum_{j:\,e_{i,j}\ge t}\widetilde r_{i,j}",
                       31, HEAD_PLUM).move_to((-2.1, -2.25, 0))
        play(1, .82, FadeOut(frame), FadeOut(mean), Create(span), FadeIn(formula),
             *(r.animate.set_opacity(.50) for r in score_rows[:3]))
        play(1, .99, Transform(span, Brace(score_rows[3][1], DOWN, color=HEAD_PLUM, buff=.10)))

        begin(2)
        advantages = VGroup(*(math(v, 32, ACCENT_RED).next_to(step, DOWN, buff=.33)
                              for v, step in zip(("-0.52", "-1.29"), steps)))
        play(2, .19, TransformFromCopy(score_rows[3], advantages[0]), FadeOut(formula))
        play(2, .31, TransformFromCopy(score_rows[3][1][1], advantages[1]))
        example = VGroup(branches, root, rows, advantages)
        left_box = panel(6.05, 3.95, fill=PAPER_BG).move_to((-3.25, .05, 0)).set_z_index(-2)
        play(2, .48, FadeOut(span), FadeOut(score_rows), FadeIn(left_box),
             example.animate.scale_to_fit_width(5.68).move_to(left_box))
        report = panel(5.60, 3.95).move_to((3.30, .05, 0))
        tab = VGroup(label("Table 5", 25, INK), label("实测", 22)).arrange(RIGHT, buff=.27)
        tab.move_to((1.54, 2.68, 0))
        model = label("DeepSeekMath-RL 7B", 31, INK).move_to((3.30, 1.36, 0))
        rule = Line((.89, .87, 0), (5.71, .87, 0), color=RULE_LINE)
        metric = label("MATH", 29, MUTED).move_to((3.30, .41, 0))
        result = math(r"51.7\%", 71, INK).move_to((3.30, -.57, 0))
        play(2, .73, FadeIn(report), FadeIn(tab), FadeIn(model), Create(rule))
        play(2, .96, FadeIn(metric), FadeIn(result))

        begin(3)
        # Each logical block holds three token positions. Blank slots are unallocated.
        lengths = (5, 3, 6, 4)
        bands, links = VGroup(), VGroup()
        colors = (QUERY_BLUE, VALUE_GREEN, HEAD_PLUM, KEY_AMBER)
        for y, n, color in zip(ys, lengths, colors):
            band = VGroup()
            for offset in range(0, n, 3):
                cells = VGroup()
                for j in range(3):
                    used = offset+j < n
                    cells.add(Rectangle(width=.50, height=.48, color=color, stroke_width=1.5,
                                        fill_color=color, fill_opacity=.38 if used else .02))
                band.add(cells.arrange(RIGHT, buff=.025))
            bands.add(band.arrange(RIGHT, buff=.23).move_to((-4.75, y, 0), aligned_edge=LEFT))
            links.add(Line((-5.86, .22, 0), band.get_left(), color=QUERY_BLUE, stroke_width=1.5))
        kv = label("KV 缓存", 25, QUERY_BLUE).move_to((-3.45, 2.68, 0))
        play(3, .39, FadeOut(VGroup(report, tab, model, rule, metric, result, advantages, left_box)),
             FadeOut(title), FadeIn(kv), root.animate.move_to((-6.03, .22, 0)),
             Transform(branches, links), *(ReplacementTransform(row, band) for row, band in zip(rows, bands)))
        pages, wires, marks = VGroup(), VGroup(), VGroup()
        # Map each logical block to a separate nonconsecutive physical page.
        for i, band in enumerate(bands):
            for j, block in enumerate(band):
                x = (4.65, 1.78)[j]
                page = block.copy().move_to((x, ys[i], 0))
                pages.add(page)
                mark = math(f"p_{{{(9, 2, 13, 5)[i] + 6*j}}}", 24, colors[i])
                marks.add(mark.next_to(page, DOWN, buff=.035))
                # Route the first block above its row and the second directly across.
                if j == 0:
                    a, b = block.get_top(), page.get_top()
                    lift = UP*.13
                    wire = VGroup(Line(a, a+lift), Line(a+lift, b+lift), Line(b+lift, b))
                else:
                    wire = VGroup(Line(block.get_right(), page.get_left()))
                wires.add(wire.set_stroke(colors[i], width=1.6))
        memory = label("物理页").move_to((3.25, 2.68, 0))
        outro = label("PagedAttention", 30, HEAD_PLUM).move_to((0, -2.24, 0))
        play(3, .76, FadeIn(memory), LaggedStart(*(Create(w) for w in wires), lag_ratio=.09),
             *(TransformFromCopy(block, page) for block, page in
               zip((b for band in bands for b in band), pages)))
        play(3, .97, FadeIn(marks), FadeIn(outro))
        self.wait_until(scene_duration)
