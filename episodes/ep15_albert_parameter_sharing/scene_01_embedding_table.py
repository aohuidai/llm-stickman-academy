"""From an abstract word to the cost of one more embedding coordinate."""
import json
from pathlib import Path

from manim import (
    DOWN, LEFT, RIGHT, UP, ChangeDecimalToValue, Create, DashedLine, DashedVMobject, Dot, FadeIn,
    FadeOut, Integer, Line, MathTex, Rectangle, SurroundingRectangle, Text,
    Transform, TransformFromCopy, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED,
    QUERY_BLUE, RULE_LINE,
)


def rule(x1, y1, x2, y2, color=MUTED):
    return Line((x1, y1, 0), (x2, y2, 0), color=color, stroke_width=1.6)


def abstract_card(letter, words, y):
    page = Rectangle(width=2.84, height=1.04, stroke_color=RULE_LINE,
                     stroke_width=1.5, fill_color=CARD_BG, fill_opacity=1)
    page.move_to((-4.95, y, 0))
    tab = Text(letter, font="Georgia", font_size=20, color=MUTED)
    tab.move_to((-6.12, y + .29, 0))
    fragments = VGroup(*(Text(word, font="Georgia", font_size=29, color=color)
                         for word, color in words)).arrange(RIGHT, buff=.17)
    fragments.move_to((-4.98, y - .10, 0))
    tail = DashedLine(fragments.get_right()+RIGHT*.12, (-3.69, y-.10, 0),
                      dash_length=.065, color=MUTED, stroke_width=1.4)
    parts = VGroup(page, tab, fragments, tail)
    if letter == "A":
        parts.add(DashedLine((-6.22, y-.10, 0), fragments.get_left()+LEFT*.14,
                             dash_length=.065, color=MUTED, stroke_width=1.4))
    return parts, fragments


class Scene01EmbeddingTable(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_embedding_table")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction*(beat["end"]-beat["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 15", "ALBERT")
        badge = make_paper_badge("Lan et al. · ICLR 2020").shift(LEFT*.22 + UP*.13)

        a, words = abstract_card("A", [("model", QUERY_BLUE), ("size", KEY_AMBER)], 1.12)
        b, _ = abstract_card("B", [("However", INK)], -.18)
        focus = SurroundingRectangle(words[0], color=QUERY_BLUE, buff=.062, stroke_width=2)
        begin(0)
        play(0, .37, FadeIn(a), FadeIn(b), FadeIn(badge))
        play(0, .72, Create(focus))

        begin(1)
        entry = VGroup(focus, words[0]).copy().scale(.87).move_to((-2.71, 2.08, 0))
        leader = rule(entry.get_right()[0], 2.08, -1.62, 2.08, QUERY_BLUE)
        play(1, .49, TransformFromCopy(VGroup(focus, words[0]), entry),
             FadeIn(Dot(words[1].get_bottom()+DOWN*.115, radius=.04, color=KEY_AMBER)))
        play(1, .78, Create(leader))

        # Six representative rows, with an explicit omission before the last.
        left, cell = -1.47, .425
        rows_y = [1.23, .79, .35, -.09, -.53, -1.31]

        def row(y, count, x, color, opacity):
            cells = VGroup(*(Rectangle(width=cell, height=.44, stroke_width=1.25,
                              stroke_color=color, fill_color=color, fill_opacity=opacity)
                              for _ in range(count)))
            return cells.arrange(RIGHT, buff=0).move_to((x, y, 0), aligned_edge=LEFT)

        table = VGroup(*(row(y, 8, left, MUTED, .10) for y in rows_y))
        right = table.get_right()[0]
        marks = VGroup(*(rule(x-.07, -.99, x+.07, -.82) for x in (left, right)))
        def side_measure(x, tick, color):
            return VGroup(rule(x, -1.53, x, 1.45, color),
                          *(rule(x, y, x+tick, y, color) for y in (-1.53, 1.45)))

        height = side_measure(-2.05, .15, MUTED)
        vocab = MathTex("V=30000", color=INK, font_size=31).rotate(1.5707963)
        vocab.next_to(height, LEFT, buff=.15)
        begin(2)
        play(2, .52, FadeIn(table, scale=.91), Create(marks))
        play(2, .85, Create(height), FadeIn(vocab))

        selected = row(.35, 8, left, QUERY_BLUE, .34)
        route = VGroup(rule(-1.62, 2.08, -1.62, .35, QUERY_BLUE),
                       rule(-1.62, .35, left, .35, QUERY_BLUE))
        vector = selected.copy().move_to((4.70, .35, 0))
        begin(3)
        play(3, .37, Create(route), FadeIn(selected))
        play(3, .76, TransformFromCopy(selected, vector))

        def span(x, y, width):
            return VGroup(rule(x, y, x+width, y),
                          *(rule(k, y, k, y-.12) for k in (x, x+width)))
        width = span(left, 1.70, right-left)
        hidden = MathTex("H=768", color=INK, font_size=33).next_to(width, UP, buff=.10)
        vector_width = span(3, .83, 3.4)
        base = Text("BERT-base", font="Georgia", font_size=24, color=MUTED)
        base.next_to(vector_width, UP, buff=.13)
        begin(4)
        play(4, .48, Create(width), FadeIn(hidden))
        play(4, .81, TransformFromCopy(width, vector_width), FadeIn(base))

        extra = VGroup(*(row(y, 1, right, ACCENT_RED, .32) for y in rows_y))
        collapsed = extra.copy().stretch(.012, 0, about_edge=LEFT)
        increment = MathTex(r"\Delta H=1", color=ACCENT_RED, font_size=33).move_to((-1.65,-2.13,0))
        begin(5)
        play(5, .61, Transform(collapsed, extra), FadeIn(increment))

        bracket = side_measure(2.54, -.12, ACCENT_RED)
        link = rule(2.54, -1.53, 2.54, -1.88, ACCENT_RED)
        delta = MathTex(r"\Delta N=", color=ACCENT_RED, font_size=33).move_to((1.95,-2.14,0))
        number = Integer(0, font_size=33, color=ACCENT_RED, group_with_commas=False,
                         edge_to_fix=LEFT).next_to(delta, RIGHT, buff=.06)
        original = MathTex(r"N=23040000", font_size=32, color=MUTED).move_to((-4.94,-2.13,0))
        begin(6)
        play(6, .30, Create(bracket), Create(link), FadeIn(delta), FadeIn(number), FadeIn(original))
        play(6, .86, ChangeDecimalToValue(number, 30000))

        outline = DashedVMobject(Rectangle(width=3.4, height=.44, color=QUERY_BLUE,
                                 stroke_width=1.6).move_to(vector), num_dashes=40)
        begin(7)
        play(7, .33, FadeOut(collapsed), FadeOut(VGroup(bracket, link, delta, number, increment, original)))
        play(7, .83, FadeIn(outline), vector.animate.stretch(1/6, 0, about_edge=LEFT))
        self.wait_until(scene_duration)
