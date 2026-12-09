"""Invert the optimal policy, cancel the prompt constant, and score one ranking."""
import json
import math
from pathlib import Path

from manim import (
    Arrow, Axes, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, LEFT, Line,
    MathTex, ReplacementTransform, RIGHT, SurroundingRectangle, Text,
    TransformFromCopy, TransformMatchingTex, UP, VGroup, VMobject,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene03RewardDifference(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_reward_difference")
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

        def tex(*parts, size=38, color=INK):
            return MathTex(*parts, font_size=size, color=color)

        def label(value, color=MUTED):
            return Text(value, font=SANS_FONT, font_size=22, color=color)

        def outline(obj, color):
            return SurroundingRectangle(obj, buff=.12, color=color, stroke_width=1.6)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 08", "奖励之差")
        badge = make_paper_badge("Rafailov et al., 2023").shift(LEFT*.28 + UP*.10)
        divider = Line((-1.94, -2.18, 0), (-1.94, 2.90, 0), color=RULE_LINE, stroke_width=1)
        example = label("示例").move_to((-5.84, 2.65, 0))
        prompt = tex(r"x", size=32, color=QUERY_BLUE)
        prompt_tag = VGroup(prompt, label("low-cal", QUERY_BLUE)).arrange(RIGHT, buff=.16)
        prompt_tag.move_to((-3.87, 2.65, 0))
        beta = tex(r"\beta=1,\quad Z(x)=2", size=32).move_to((-4.32, -1.90, 0))
        indices = VGroup()
        for y, sub, prob, color in [(1.25, "w", "0.75", VALUE_GREEN), (-.35, "l", "0.25", ACCENT_RED)]:
            name = tex("y_"+sub, color=color).move_to((-5.74, y, 0))
            ratio = tex(r"\frac{\pi_r}{\pi_{\rm ref}}=", rf"\frac{{{prob}}}{{0.50}}", size=36)
            ratio.move_to((-3.99, y, 0))
            ratio[1].set_color(color)
            indices.add(name, ratio)
        check = VMobject(color=VALUE_GREEN, stroke_width=3).set_points_as_corners(
            [(-6.33, 1.25, 0), (-6.25, 1.16, 0), (-6.07, 1.39, 0)])
        self.add(divider, example, prompt_tag, outline(prompt_tag, QUERY_BLUE), indices, check, beta, badge)

        title = label("奖励反解").move_to((-.96, 2.65, 0))
        center = (2.28, .70, 0)
        policy = tex(r"\pi_r", "=", r"\frac{\pi_{\rm ref}e^{r/\beta}}{Z(x)}").move_to(center)
        ratio_eq = tex(r"Z(x)", r"\frac{\pi_r}{\pi_{\rm ref}}", "=", r"e^{r/\beta}").move_to(center)
        reward = tex("r(x,y)", "=", r"\beta\log\frac{\pi_r(y\mid x)}{\pi_{\rm ref}(y\mid x)}",
                     "+", r"\beta\log Z(x)").move_to(center)
        reward[-1].set_color(HEAD_PLUM)
        common_box = outline(reward[-1], HEAD_PLUM)
        begin(0)
        play(0, .18, FadeIn(title), FadeIn(policy))
        play(0, .44, TransformMatchingTex(policy, ratio_eq))
        play(0, .77, TransformMatchingTex(ratio_eq, reward))
        play(0, 1, Create(common_box))

        begin(1)
        play(1, .23, VGroup(reward, common_box).animate.scale(.73).move_to((2.38, 2.05, 0)))
        rows = []
        for y, sub, value, color in [(1.25, "w", "1.50", VALUE_GREEN), (-.35, "l", "0.50", ACCENT_RED)]:
            lhs = tex("r_"+sub, "=", size=39).move_to((.13, y, 0))
            log = tex(r"\log "+value, color=color).move_to((1.93, y, 0))
            plus = tex("+").move_to((3.15, y, 0))
            shared = tex(r"\log 2", color=HEAD_PLUM).move_to((4.53, y, 0))
            rows.append((lhs, log, plus, VGroup(outline(shared, HEAD_PLUM), shared)))
        for fraction, row in zip((.54, .82), rows):
            play(1, fraction, TransformFromCopy(reward, VGroup(*row)))
        play(1, 1, FadeOut(reward), FadeOut(common_box))

        begin(2)
        a, b = rows
        minus = tex(r"-\big(").next_to(b[1], LEFT, buff=.16)
        close = tex(r"\big)").next_to(b[3], RIGHT, buff=.12)
        play(2, .20, FadeOut(b[0]), FadeOut(a[0]), FadeIn(minus), FadeIn(close))
        zero = tex("0", color=HEAD_PLUM).move_to((4.53, .45, 0))
        play(2, .47, ReplacementTransform(a[3], zero), ReplacementTransform(b[3], zero.copy()),
             FadeOut(a[2]), FadeOut(b[2]))
        # Both blocks share the same endpoint; retire both overlaid zero glyphs.
        zeros = VGroup(*(obj for obj in self.mobjects if isinstance(obj, MathTex)
                         and obj.tex_strings == ["0"]))
        delta = tex(r"\Delta", "=", r"\log 1.50", "-", r"\log 0.50", "=", r"\log 3")
        delta[2].set_color(VALUE_GREEN)
        delta[4].set_color(ACCENT_RED)
        delta.move_to((2.30, 1.25, 0))
        play(2, .73, ReplacementTransform(VGroup(a[1], minus, b[1], close), delta), FadeOut(zeros))
        prob = tex(r"p^*(y_w\succ y_l\mid x)", "=", r"\sigma(\Delta)", size=38).move_to((2.30, -.85, 0))
        arrow = Arrow(delta.get_bottom(), prob.get_top(), buff=.13, color=MUTED, stroke_width=2)
        play(2, 1, Create(arrow), TransformFromCopy(delta[-1], prob))

        begin(3)
        play(3, .13, FadeOut(delta), FadeOut(arrow), prob.animate.move_to((2.30, -1.68, 0)),
             ReplacementTransform(title, label("偏好概率").move_to(title)))
        axes = Axes(x_range=[-3, 3, 1], y_range=[0, 1, .25], x_length=5.8, y_length=2.45,
                    tips=False, axis_config={"color": MUTED, "stroke_width": 1.5, "include_ticks": False})
        axes.move_to((2.48, .95, 0))
        graph = axes.plot(lambda d: 1/(1+math.exp(-d)), color=QUERY_BLUE, stroke_width=3)
        x = math.log(3)
        pt = axes.c2p(x, .75)
        base = axes.c2p(x, 0)
        intercept = axes.c2p(0, .75)
        guides = VGroup(DashedLine(base, pt, color=KEY_AMBER), DashedLine(pt, intercept, color=KEY_AMBER))
        xlab = tex(r"\log 3", size=29).next_to(base, DOWN, buff=.12)
        ylab = tex("0.75", size=30, color=VALUE_GREEN).next_to(intercept, LEFT, buff=.14)
        axis_label = tex(r"\Delta", size=29).next_to(axes.x_axis, RIGHT, buff=.12)
        play(3, .33, Create(axes), Create(graph), FadeIn(axis_label))
        play(3, .52, Create(guides), FadeIn(Dot(pt, color=VALUE_GREEN, radius=.064)), FadeIn(xlab), FadeIn(ylab))
        model = tex(r"p_\theta(y_w\succ y_l\mid x)", "=", r"\sigma(\Delta_\theta)").move_to(prob)
        frame = outline(model, QUERY_BLUE)
        play(3, .75, TransformMatchingTex(prob, model), Create(frame))
        loss = tex(r"\ell", "=", r"-\log", r"\sigma(\Delta_\theta)").move_to(model)
        play(3, 1, TransformMatchingTex(model, loss), ReplacementTransform(frame, outline(loss, INK)))
        self.wait_until(scene_duration)
