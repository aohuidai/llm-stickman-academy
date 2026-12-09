"""ALBERT sentence order examples and controlled base-model ablations."""
import json
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Axes, Create, CurvedArrow, Dot, FadeIn,
    FadeOut, Line, MathTex, Rectangle, ReplacementTransform, SurroundingRectangle,
    Text, Transform, TransformFromCopy, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def label(value, size=24, color=INK):
    return Text(value, font=SANS_FONT, font_size=size, color=color)


def fragment(letter, words, width, color):
    paper = Rectangle(width=width, height=1.14, stroke_color=color,
                      stroke_width=1.7, fill_color=CARD_BG, fill_opacity=1)
    tab = label(letter, 19, color).move_to(paper.get_corner(UP + LEFT) + .22*RIGHT + .21*DOWN)
    tokens = VGroup(*(Text(word, font="Georgia", font_size=30, color=tint)
                      for word, tint in words)).arrange(RIGHT, buff=.14)
    tokens.move_to(paper.get_center() + DOWN*.14)
    return VGroup(paper, tab, tokens)


def metric(title, x, width, limits, values, fmt):
    """Both rows map to the same horizontal interval in score units."""
    lo, hi = limits
    chart = VGroup(label(title, 23).move_to((x, 1.15, 0)))
    for y, value, color in zip((.36, -.68), values, (QUERY_BLUE, KEY_AMBER)):
        start = x - width/2
        axis = Line((start, y, 0), (start + width, y, 0), color=MUTED, stroke_width=1.7)
        for end in (axis.get_start(), axis.get_end()):
            chart.add(Line(end + DOWN*.055, end + UP*.055, color=MUTED, stroke_width=1.4))
        point = Dot((start + width*(value-lo)/(hi-lo), y, 0), radius=.075, color=color)
        chart.add(axis, point, label(fmt.format(value), 23, color).next_to(point, UP, buff=.065))
    for side, bound in ((-1, lo), (1, hi)):
        chart.add(label(str(bound), 16, MUTED).move_to((x + side*width/2, -1.01, 0)))
    return chart


class Scene05SentenceOrder(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_sentence_order")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction*(beat["end"] - beat["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 15 / ALBERT", "句序预测")
        badge = make_paper_badge("Lan et al. · ICLR 2020").shift(LEFT*.22 + UP*.12)

        plane = Axes(x_range=[-2, 2, 1], y_range=[-2, 2, 1], x_length=3.32,
                     y_length=3.32, axis_config={"color": MUTED, "stroke_width": 1.6})
        plane.move_to((3.05, .05, 0))
        a = fragment("A", [("model", QUERY_BLUE), ("size", KEY_AMBER)], 3.9, QUERY_BLUE)
        b = fragment("B", [("However", INK)], 3.9, KEY_AMBER)
        a.move_to((-2.55, .55, 0))
        b.move_to((2.55, .55, 0))
        focus = SurroundingRectangle(a[2], buff=.08, color=QUERY_BLUE, stroke_width=1.4)
        self.add(plane)
        begin(0)
        play(0, .25, FadeOut(plane), FadeIn(badge))
        play(0, .66, FadeIn(a), FadeIn(b))
        play(0, .88, Create(focus))

        begin(1)
        expanded = fragment("B", [("However", INK), ("…", MUTED), ("memory", KEY_AMBER)],
                            4.9, KEY_AMBER).move_to(b)
        play(1, .4, Transform(b, expanded))
        link = CurvedArrow(b[2][0].get_bottom()+DOWN*.12, a.get_bottom()+DOWN*.10,
                           angle=-1.0, color=MUTED, stroke_width=2, tip_length=.14)
        play(1, .82, Create(link))

        begin(2)
        # Keep the prose fragments on the cards when the example becomes a pair.
        left, right = -4.99, -2.28
        play(2, .50, FadeOut(link), FadeOut(focus),
             a.animate.scale(.49).move_to((left, 1.1, 0)),
             b.animate.scale(.49).move_to((right, 1.1, 0)))
        arrow = Arrow(a.get_right(), b.get_left(), buff=.07, stroke_width=2.5)
        arrow.set_color(MUTED)
        plus = MathTex("+", color=VALUE_GREEN, font_size=37).move_to((-.70, 1.1, 0))
        frame = Rectangle(width=6.04, height=3.55, stroke_color=RULE_LINE,
                          stroke_width=1.6).move_to((-3.36, .48, 0))
        origin = label("同文片段", 22, MUTED).move_to((-5.52, 1.94, 0))
        play(2, .86, Create(frame), FadeIn(origin), Create(arrow), FadeIn(plus))

        begin(3)
        a2, b2 = (card.copy().shift(DOWN*1.8) for card in (a, b))
        play(3, .28, TransformFromCopy(a, a2), TransformFromCopy(b, b2))
        play(3, .78, Transform(a2, a2.copy().set_x(right), path_arc=.95),
             Transform(b2, b2.copy().set_x(left), path_arc=.95))
        arrow2 = Arrow(b2.get_right(), a2.get_left(), buff=.07, color=MUTED, stroke_width=2.5)
        minus = MathTex("-", color=ACCENT_RED, font_size=37).move_to((-.70, -.7, 0))
        play(3, 1, Create(arrow2), FadeIn(minus))
        document = VGroup(frame, origin, a, b, arrow, plus, a2, b2, arrow2, minus)

        begin(4)
        def heading(table, condition):
            return VGroup(label(table, 30), condition).arrange(RIGHT, buff=.32).move_to(
                (.42, 2.19, 0), aligned_edge=LEFT)

        def row_names(names):
            return VGroup(*(label(name, 22, tint).move_to((.43, y, 0), aligned_edge=LEFT)
                            for name, y, tint in zip(names, (.36, -.68), (QUERY_BLUE, KEY_AMBER))))

        h4 = heading("Table 4", MathTex(r"E=128", color=MUTED, font_size=30))
        names4 = row_names(("not-shared", "all-shared"))
        avg = metric("Avg", 4.35, 3.15, (79, 83), (81.6, 80.1), "{:.1f}")
        play(4, .36, document.animate.scale(.91).shift(UP*.27), FadeIn(h4))
        play(4, .82, FadeIn(names4), Create(avg))

        begin(5)
        h5 = heading("Table 5", label("ALBERT-base  ·  MLM", 22, MUTED))
        names5 = row_names(("NSP", "SOP"))
        play(5, .31, FadeOut(avg), FadeOut(names4))
        play(5, .73, ReplacementTransform(h4, h5), FadeIn(names5))

        begin(6)
        accuracy = metric("SOP 准确率", 2.65, 1.77, (0, 100), (52, 86.5), "{:.1f}%")
        race = metric("RACE", 5.17, 1.77, (60, 66), (62.3, 64), "{:.1f}")
        play(6, .45, FadeIn(accuracy))
        play(6, .86, FadeIn(race))

        begin(7)
        play(7, .22, FadeOut(VGroup(h5, names5, accuracy, race)))
        cells = VGroup(*(Rectangle(width=.42, height=.25, stroke_color=QUERY_BLUE,
                                  fill_color=QUERY_BLUE, fill_opacity=.15, stroke_width=1.5)
                         for _ in range(4))).arrange(DOWN, buff=0)
        projection = MathTex("P", color=KEY_AMBER, font_size=46).shift(RIGHT*1.6)
        projection.add_background_rectangle(color=CARD_BG, opacity=1, buff=.16)
        embedding = VGroup(cells, Arrow(cells, projection, buff=.10, color=MUTED), projection)
        embedding.move_to((-4.36, .55, 0))
        block = MathTex(r"F_\theta", font_size=41, color=QUERY_BLUE).move_to((0, .55, 0))
        outline = SurroundingRectangle(block, buff=.18, color=QUERY_BLUE, stroke_width=1.8)
        loop = CurvedArrow(outline.get_right()+UP*.05, outline.get_left()+UP*.05,
                           angle=3.55, color=QUERY_BLUE, stroke_width=2, tip_length=.12)
        repeats = MathTex(r"\times 12", color=INK, font_size=28).next_to(loop, UP, buff=.10)
        shared = VGroup(block, outline, loop, repeats)
        play(7, .48, document.animate.scale(.66).move_to((4.21, .55, 0)), FadeIn(embedding))
        play(7, .68, FadeIn(shared))
        question = label("计算量？", 25, KEY_AMBER).next_to(repeats, RIGHT, buff=.18)
        captions = VGroup(*(label(title, 24).move_to((x, -1.06, 0)) for x, title in
                            ((-4.36, "嵌入分解"), (0, "跨层共享"), (4.21, "同文换序"))))
        play(7, .90, FadeIn(captions), FadeIn(question))
        self.wait_until(scene_duration)
