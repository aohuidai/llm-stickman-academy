"""Three tasks share one T5 text-generation interface."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DOWN, FadeIn, FadeOut, LaggedStart, LEFT,
    Line, MathTex, Rectangle, ReplacementTransform, RIGHT, Text, Transform,
    UP, VGroup, Write,
)

from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED, PAPER_BG, QUERY_BLUE,
    RULE_LINE, VALUE_GREEN,
)


def lettering(words, size=26, color=INK):
    return Text(words, font="Georgia", font_size=size, color=color,
                disable_ligatures=True)


def panel(width, height, x, y, stroke=RULE_LINE, fill=CARD_BG):
    return Rectangle(width=width, height=height, color=stroke, stroke_width=1.4,
                     fill_color=fill, fill_opacity=1).move_to((x, y, 0))


def fitted_text(words, box, size=21, color=INK):
    """Render complete, unclipped text scaled cleanly inside a panel."""
    label = Text(words, font="Georgia", font_size=size, color=color,
                 line_spacing=0.85, disable_ligatures=True)
    max_w = box.width - .26
    max_h = box.height - .14
    scale = min(1.0, max_w / max(label.width, .01), max_h / max(label.height, .01))
    return label.scale(scale).move_to(box)


class Scene01TextToText(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_text_to_text")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        example = json.loads((audio_dir.parent.parent / "paper_brief.json").read_text("utf-8-sig"))["running_example"]
        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())

        self.add_section_header("EP 22 / FIG. 1", "文本生成")
        badge = make_paper_badge("Raffel et al.  ·  Fig. 1 / App. D.7").shift(LEFT*.23 + UP*.12)
        ys = (2.05, .45, -1.15)
        prefixes, inputs, exits = VGroup(), VGroup(), VGroup()
        for phrase, y in zip(("translate English\nto German:", "summarize:", example["prefix"]), ys):
            box = panel(2.55, .78, -5.075, y, QUERY_BLUE)
            label = lettering(phrase, 23, QUERY_BLUE)
            label.scale(min(1, 2.3/label.width, .59/label.height)).move_to(box)
            prefixes.add(VGroup(box, label))
            inputs.add(Line((-3.80, y, 0), (-.45, y, 0), color=MUTED, stroke_width=2))
            exits.add(Arrow((.55, y, 0), (1.18, y, 0), buff=0, stroke_width=2,
                            color=MUTED, tip_length=.12))

        model = panel(1, 4.25, .05, .45, MUTED)
        name = lettering("T5", 34).move_to(model)
        begin(0)
        play(0, .94, FadeIn(badge), FadeIn(model), FadeIn(name),
             LaggedStart(*(FadeIn(VGroup(prefixes[j], inputs[j], exits[j]))
                           for j in range(3)), lag_ratio=.55))
        windows = [panel(3.05, .69, -2.125, y, fill=PAPER_BG) for y in ys]
        english = lettering("That is good.").move_to(windows[0])
        german = VGroup(*(make_token_pill(w, VALUE_GREEN) for w in ("Das", "ist", "gut.")))
        german.arrange(RIGHT, buff=.10).move_to((1.28, ys[0], 0), aligned_edge=LEFT)
        begin(1)
        play(1, .34, FadeIn(windows[0]), Write(english))
        play(1, .90, LaggedStart(*(FadeIn(w, shift=RIGHT*.15) for w in german), lag_ratio=.55))

        summary_box = panel(5.0, .69, 3.78, ys[1], VALUE_GREEN, PAPER_BG)
        article = fitted_text(
            "state authorities dispatched\nemergency crews tuesday …", windows[1], 20)
        summary = fitted_text(
            "six people hospitalized after\na storm in attala county.", summary_box, 21)
        short = fitted_text("six people hospitalized …", summary_box, 23)
        begin(2)
        play(2, .22, FadeIn(windows[1]), Write(article))
        play(2, .62, FadeIn(summary_box), Write(summary))
        play(2, .96, FadeOut(summary), FadeIn(short))

        upper = VGroup(*prefixes[:2], *inputs[:2], *exits[:2], *windows[:2],
                       english, german, article, summary_box, short)
        # Tint the completed rows with paper, keeping their opaque window fills.
        veil = panel(12.80, 2.60, 0, 1.25, fill=PAPER_BG).set_stroke(width=0)
        veil.set_fill(opacity=.70)
        review = fitted_text(
            "it confirms fincher 's status …\n… psychological insight .", windows[2], 20)
        begin(3)
        play(3, .28, FadeIn(veil), FadeIn(windows[2]))
        self.bring_to_front(model, name)
        play(3, .92, Write(review))

        detail = lettering("technical know-how   …   psychological insight", 32)
        detail.move_to((0, ys[2], 0))
        wide = panel(12.68, .82, 0, ys[2], KEY_AMBER, PAPER_BG)
        underline = Line(detail.get_corner(DOWN+LEFT), detail.get_corner(DOWN+RIGHT),
                         color=KEY_AMBER, stroke_width=2).shift(DOWN*.07)
        compact = windows[2].copy()
        tail = review.copy()
        lower = VGroup(prefixes[2], inputs[2], exits[2])
        begin(4)
        play(4, .18, FadeOut(lower), FadeOut(review),
             Transform(model, panel(1, 2.58, .05, 1.25, MUTED)),
             name.animate.set_y(1.25))
        play(4, .45, Transform(windows[2], wide), FadeIn(detail))
        play(4, .64, Create(underline))
        play(4, .84, FadeOut(underline), FadeOut(detail),
             Transform(windows[2], compact))
        play(4, .99, FadeIn(lower), FadeIn(tail),
             Transform(model, panel(1, 4.25, .05, .45, MUTED)),
             name.animate.set_y(.45))
        self.bring_to_front(windows[2], tail)

        positive = make_token_pill(example["processed_target"], VALUE_GREEN)
        positive.move_to((1.28, ys[2], 0), aligned_edge=LEFT)
        digit = MathTex(str(example["original_target"]), color=KEY_AMBER, font_size=36)
        digit.move_to((positive.get_x(), -2.19, 0))
        lift = Arrow(digit.get_top()+UP*.08, positive.get_bottom(), buff=0,
                     color=KEY_AMBER, stroke_width=2, tip_length=.10)
        begin(5)
        play(5, .46, Write(digit))
        play(5, .86, Create(lift))
        begin(6)
        play(6, .64, FadeOut(lift), ReplacementTransform(digit, positive))
        play(6, .92, FadeOut(veil))

        tokens = VGroup(*(make_token_pill(w, INK, PAPER_BG, 24) for w in example["source_cells"]))
        tokens.arrange(RIGHT, buff=.09).scale_to_fit_width(12.70).set_y(1.45)
        begin(7)
        play(7, .37, FadeOut(upper), FadeOut(lower), FadeOut(model), FadeOut(name), FadeOut(positive))
        play(7, .85, FadeOut(VGroup(windows[2], tail)), FadeIn(tokens))
        self.wait_until(scene_duration)
