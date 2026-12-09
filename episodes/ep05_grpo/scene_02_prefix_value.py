"""Prefix values under outcome supervision, DeepSeekMath section 4.1.1."""
import json
from pathlib import Path

from manim import (
    Arrow, Circle, Create, DashedLine, DOWN, FadeIn, FadeOut, LaggedStart,
    LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT, Text,
    TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT,
)


class Scene02PrefixValue(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_prefix_value")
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

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())

        self.add_section_header("EP 05 / FIG. 4", "分叉之前值多少")
        badge = make_paper_badge("Shao et al., 2024 · §4.1.1").shift(.2 * LEFT + .1 * UP)

        def label(word, color=MUTED):
            return Text(word, font=SANS_FONT, font_size=22, color=color)

        def box(width, height, color):
            return Rectangle(width=width, height=height, color=color, stroke_width=1.6,
                             fill_color=PAPER_BG, fill_opacity=1)

        def math(tex, color=INK):
            return MathTex(tex, color=color, font_size=34)

        def slot(y):
            return box(3.35, .68, RULE_LINE).move_to((3.32, y, 0))

        row_y = (1.65, .70, -.25, -1.20)
        slots = VGroup(*(slot(y) for y in row_y))
        row_ids = VGroup(*(math(fr"o_{{{i}}}", MUTED).scale(.78).next_to(s, LEFT, buff=.20)
                           for i, s in enumerate(slots, 1)))
        ppo = label("PPO", INK).move_to((-5.92, 2.66, 0))
        example = make_token_pill("示例", font_size=19).move_to((5.84, 2.66, 0))
        xs = (-4.90, -1.85)
        colors = (QUERY_BLUE, HEAD_PLUM)
        names = VGroup(*(label(name, color).move_to((x, 1.62, 0))
                         for x, color, name in zip(xs, colors, ("Policy Model", "Value Model"))))
        frames = VGroup(*(box(2.45, 1.03, c).move_to((x, .65, 0)) for x, c in zip(xs, colors)))
        symbols = VGroup(*(math(t, c).move_to(f) for f, t, c in zip(frames, (r"\pi_\theta", r"V_\psi"), colors)))
        self.add_to_stage(badge, ppo, example, slots, row_ids, names, frames, symbols)

        def array(x, color):
            cells = VGroup(*(box(.26, .23, color).set_fill(color, .15 + .09 * ((j*5+j//8) % 4))
                             for j in range(32)))
            return cells.arrange_in_grid(rows=4, cols=8, buff=.035).move_to((x, .65, 0))

        arrays = VGroup(*(array(x, c) for x, c in zip(xs, colors)))
        approx = math(r"\approx").move_to((-3.375, .65, 0))
        begin(0)
        play(0, .62, *(ReplacementTransform(f, a) for f, a in zip(frames, arrays)),
             FadeOut(symbols), slots.animate.set_stroke(opacity=.42), FadeIn(approx))

        prefix = VGroup(*(math(t) for t in ("16", "-", "3", "-", "4", "=", "9")))
        prefix.arrange(RIGHT, buff=.12).move_to((-3.45, .225, 0))
        root = box(prefix.width + .55, .82, QUERY_BLUE).move_to(prefix)
        prefix_tag = VGroup(label("共享前缀", QUERY_BLUE), math("s", QUERY_BLUE))
        prefix_tag.arrange(RIGHT, buff=.16).next_to(root, UP, buff=.24)
        begin(1)
        play(1, .29, ReplacementTransform(arrays, root), FadeOut(VGroup(names, approx, ppo)),
             FadeIn(prefix), FadeIn(prefix_tag), FadeOut(VGroup(slots[1], slots[2], row_ids[1], row_ids[2])))
        branches, answers = VGroup(), VGroup()
        for index, tex in ((0, r"9\times2=18"), (3, "9+2=11")):
            row = slots[index]
            end = row_ids[index].get_left() + LEFT*.16
            branches.add(Arrow(root.get_right(), end, buff=.04, color=MUTED, stroke_width=2.4))
            answers.add(math(tex).move_to(row))
        for i, fraction in enumerate((.59, .89)):
            play(1, fraction, Create(branches[i]), FadeIn(answers[i]))

        other = math(r"\cdots", MUTED).move_to((1.1, .225, 0))
        stub = DashedLine(root.get_right(), other.get_left()+LEFT*.12, color=MUTED, stroke_width=1.4)
        scores = VGroup()
        for i, answer in enumerate(answers):
            ring = Circle(radius=.255, color=KEY_AMBER, stroke_width=2,
                          fill_color=KEY_AMBER, fill_opacity=1 if i == 0 else .08)
            ring.move_to((5.64, answer.get_y(), 0))
            scores.add(VGroup(ring, math(str(1-i), PAPER_BG if i == 0 else KEY_AMBER).scale(.85).move_to(ring)))
        only = make_token_pill("仅末奖", accent=KEY_AMBER, font_size=18).next_to(example, LEFT)
        formula = math(r"V_\psi(s)\approx\mathbb{E}_{\pi}\!\left[R_{\mathrm{end}}\mid s\right]", HEAD_PLUM)
        formula.move_to((-3.45, -2.25, 0))
        back = VGroup(*(Arrow(b.get_end(), b.get_start(), buff=.04, color=HEAD_PLUM, stroke_width=2)
                        for b in branches))
        begin(2)
        play(2, .34, FadeIn(only), LaggedStart(*(FadeIn(s) for s in scores), lag_ratio=.55))
        play(2, .53, Create(stub), FadeIn(other))
        play(2, .79, FadeOut(branches), *(Create(b) for b in back))
        play(2, .94, TransformFromCopy(prefix_tag[1], formula))

        paths, nodes = VGroup(), VGroup()
        for arrow in back:
            path = DashedLine(arrow.get_start(), arrow.get_end(), color=MUTED, stroke_width=2)
            paths.add(path)
            nodes.add(VGroup(*(Circle(radius=.075, color=MUTED, stroke_width=1.6,
                                      fill_color=PAPER_BG, fill_opacity=1)
                               .move_to((1-t)*arrow.get_start() + t*arrow.get_end()).set_z_index(1)
                               for t in (.15, .38, .61, .84))))
        begin(3)
        play(3, .30, FadeOut(back), FadeIn(nodes), FadeOut(VGroup(other, stub)))
        play(3, .61, *(Create(p) for p in paths))
        play(3, .98, FadeOut(VGroup(paths, nodes, answers, only, formula, slots[0], slots[3])),
             *(ReplacementTransform(score, slot(row_y[k])) for score, k in zip(scores, (0, 3))),
             *(FadeIn(slot(row_y[k])) for k in (1, 2)), FadeIn(VGroup(row_ids[1], row_ids[2])))
        self.wait_until(scene_duration)

