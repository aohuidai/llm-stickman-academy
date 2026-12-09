"""Score complete SST2 label strings, including the conditional end token."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, Dot, DOWN, FadeIn, FadeOut, Indicate, LEFT, Line, MathTex,
    Rectangle, ReplacementTransform, RIGHT, RoundedRectangle, Text, Transform,
    TransformFromCopy, UP, VGroup, VMobject,
)
from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def card(word, x, y, color=INK):
    return make_token_pill(word, color, font_size=24).move_to((x, y, 0))


def segment(a, b, color=MUTED):
    return Line((*a, 0), (*b, 0), color=color, stroke_width=2)


def arrow(a, b, color):
    return Arrow(a, b, color=color, buff=.06, stroke_width=2, tip_length=.12)


def number(tex, x, y, color):
    return MathTex(tex, color=color, font_size=30).move_to((x, y, 0))


def stack(name, x, color):
    front = card(name, x, -1.15, color)
    layers = VGroup(*(front[0].copy().shift(UP*d + RIGHT*d) for d in (.12, .06)))
    return VGroup(layers, front)


class Scene05LabelGeneration(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_label_generation")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, part, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + part*(beat["end"]-beat["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 22 / SST2", "完整标签的生成概率")
        badge = make_paper_badge("Raffel et al.  ·  App. D.7").shift(LEFT*.23 + UP*.12)

        # Wrap the complete appendix example inside its own fixed reading column.
        prefix = card("sst2 sentence:", -4.03, 2.03, QUERY_BLUE)
        copy = Text("it confirms fincher 's status\nas a film maker who artfully\nbends technical know-how to the\nservice of psychological insight .",
                    font="Georgia", font_size=22, color=INK, line_spacing=.8)
        copy.scale_to_fit_width(4.12).move_to((-4.03, .68, 0))
        frame = RoundedRectangle(width=4.48, height=2.92, corner_radius=.12,
                                 fill_color=PAPER_BG, fill_opacity=1,
                                 color=RULE_LINE, stroke_width=1.4).move_to((-4.03, 1.03, 0))
        review = VGroup(frame, prefix, copy)
        encoder = stack("encoder", -4.03, QUERY_BLUE)
        decoder = stack("decoder", -.62, KEY_AMBER)
        feed = arrow(frame.get_bottom(), encoder.get_top(), QUERY_BLUE)
        base = VMobject(color=KEY_AMBER, stroke_width=4).set_points_as_corners(
            [(-.9, -1.95, 0), (.95, -1.95, 0), (-.76, -1.88, 0), (.8, -1.88, 0)])
        begin(0)
        self.add(base)
        play(0, .38, Transform(base, segment((-4.03, -1.15), (4.65, -1.15))), FadeIn(badge))
        play(0, .88, FadeIn(review), Create(feed), FadeIn(encoder, shift=RIGHT*.28),
             FadeIn(decoder, shift=LEFT*.28))

        colors = (VALUE_GREEN, KEY_AMBER)
        ys = (1.30, -.85)
        labels = [card(s, 1.20, y, c) for s, y, c in zip(("positive", "negative"), ys, colors)]
        eos = [card("</s>", 4.65, y, c) for y, c in zip(ys, colors)]
        targets = VGroup(card("positive", 2.00, 1.30, VALUE_GREEN), card("</s>", 4.65, 1.30))
        context = VGroup(card("<pad>", 2.00, .12), card("positive", 4.65, .12, VALUE_GREEN))
        captions = VGroup(*(Text(s, font=SANS_FONT, font_size=20, color=MUTED)
                            .next_to(row, LEFT, buff=.28)
                            for s, row in (("目标", targets), ("前缀", context))))
        gradient = VGroup(*(arrow((t.get_x(), 1.00, 0), decoder.get_right(), ACCENT_RED)
                            for t in targets), arrow(decoder.get_left(), encoder.get_right(), ACCENT_RED))
        # Route supervision around the shifted inputs.
        for i, t in enumerate(targets):
            gradient[i].become(arrow(t.get_top(), (t.get_x()-.65, 2.06, 0), ACCENT_RED))
        bus = segment((targets[1].get_x()-.65, 2.06), (-.62, 2.06), ACCENT_RED)
        back = arrow((-.62, 2.06, 0), decoder.get_top(), ACCENT_RED)
        begin(1)
        play(1, .35, FadeIn(targets), FadeIn(captions))
        play(1, .61, TransformFromCopy(targets[0], context[1]), FadeIn(context[0]))
        play(1, .96, Create(gradient), Create(bus), Create(back),
             Indicate(encoder, color=ACCENT_RED), Indicate(decoder, color=ACCENT_RED))

        origin = Dot((-1.05, .25, 0), radius=.085, color=INK)
        pad = card("<pad>", -1.05, .78).scale(.75)
        branches = [arrow(origin.get_center(), t.get_left(), c) for t, c in zip(labels, colors)]
        slots = [e[0].copy().set_stroke(RULE_LINE).set_fill(opacity=0) for e in eos]
        begin(2)
        play(2, .32, FadeOut(VGroup(gradient, bus, back, captions, context, decoder, base)),
             FadeIn(origin), FadeIn(pad))
        connector = arrow(encoder.get_right(), origin.get_center(), MUTED)
        play(2, .93, Create(connector), ReplacementTransform(targets[0], labels[0]),
             ReplacementTransform(targets[1], slots[0]), FadeIn(slots[1]), FadeIn(labels[1]),
             *(Create(edge) for edge in branches))

        sample = card("单词元标签示例", 2.90, 2.48, MUTED)
        first = [number(v, -.35, y, c) for v, y, c in zip(("0.60", "0.30"), (1.24, -.86), colors)]
        other = card("其余", 2.45, .22, MUTED)
        rest = VGroup(arrow(origin.get_center(), other.get_left(), MUTED), other,
                      number("0.10", 1.12, .46, MUTED))
        begin(3)
        play(3, .88, FadeIn(sample), FadeIn(rest), *(FadeIn(p) for p in first))
        second = [number(v, 3.10, y+.30, c) for v, y, c in zip(("0.80", "0.90"), ys, colors)]
        ends = [arrow(t.get_right(), e.get_left(), c) for t, e, c in zip(labels, eos, colors)]
        begin(4)
        play(4, .22, FadeOut(rest))
        play(4, .90, *(ReplacementTransform(s, e) for s, e in zip(slots, eos)),
             *(Create(edge) for edge in ends), *(FadeIn(p) for p in second))

        bars = VGroup()
        for i, (y, c, p, equation) in enumerate(zip(ys, colors, (.48, .27),
                (r"0.60\times0.80=0.48", r"0.30\times0.90=0.27"))):
            left, level = -.42, y-.50
            rail = Rectangle(width=4, height=.16, stroke_width=1, color=RULE_LINE,
                             fill_color=CARD_BG, fill_opacity=1).move_to((left+2, level, 0))
            fill = Rectangle(width=4*p, height=.16, stroke_width=0, fill_color=c,
                             fill_opacity=1).align_to(rail, LEFT).set_y(level)
            scale = VGroup(rail, *(number(str(k), left+4*k, level-.24, MUTED).scale(.67)
                                   for k in (0, 1)))
            product = number(equation, 5.02, level, c)
            bars.add(VGroup(scale, fill, product))
            begin(5+i)
            play(5+i, .70, FadeIn(scale), ReplacementTransform(
                VGroup(branches[i], ends[i]), fill),
                ReplacementTransform(VGroup(first[i], second[i]), product))
        tick = VMobject(color=VALUE_GREEN, stroke_width=3).set_points_as_corners(
            [(2.11, 1.29, 0), (2.20, 1.20, 0), (2.42, 1.45, 0)])
        play(6, .95, Create(tick), Indicate(labels[0], color=VALUE_GREEN))

        german = VGroup(*(card(w, 0, 0, VALUE_GREEN) for w in ("Das", "ist", "gut.")))
        german.arrange(RIGHT, buff=.10).move_to((1.28, 2.05, 0), aligned_edge=LEFT)
        summary = card("six people hospitalized ...", 3.65, .45, VALUE_GREEN)
        t5 = VGroup(RoundedRectangle(width=1.05, height=4.30, corner_radius=.1,
                    color=MUTED, fill_color=CARD_BG, fill_opacity=1).move_to((0, .45, 0)),
                    Text("T5", font="Georgia", font_size=32, color=INK).move_to((0, .45, 0)))
        tasks = VGroup()
        for s, y in zip(("translate English to German:", "summarize:", "sst2 sentence:"), (2.05, .45, -1.15)):
            tag = card(s, -3.63, y, QUERY_BLUE)
            tasks.add(tag, segment((tag.get_right()[0], y), (-.54, y)), arrow((.54,y,0), (1.23,y,0), MUTED))
        collapsed = labels[0].copy()
        begin(7)
        play(7, .16, FadeOut(VGroup(review, encoder, feed, connector, origin, pad, sample,
             labels[1], *eos, tick)), ReplacementTransform(bars, collapsed))
        self.remove(collapsed)
        play(7, .40, labels[0].animate.move_to((1.28,-1.15,0), aligned_edge=LEFT),
             FadeIn(t5), FadeIn(tasks), FadeIn(summary), FadeIn(german))
        play(7, .63, FadeOut(VGroup(t5, tasks, summary, labels[0], german[1], german[2], badge)),
             german[0].animate.move_to((-2.10, .15, 0)))
        experts = VGroup(card("专家 A", 2.25, 1.15, QUERY_BLUE), card("专家 B", 2.25, -.85, KEY_AMBER))
        teaser = card("下集 · GShard", 0, 2.40)
        play(7, 1, FadeIn(teaser), FadeIn(experts), *(Create(arrow(
            german[0].get_right(), e.get_left(), c)) for e, c in zip(experts, (QUERY_BLUE, KEY_AMBER))))
        self.wait_until(scene_duration)

