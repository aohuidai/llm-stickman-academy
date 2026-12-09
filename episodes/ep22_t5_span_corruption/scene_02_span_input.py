"""From a 21-word review to a 20-token encoder input."""
import json
from pathlib import Path

from manim import (
    Create, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, Line, MathTex,
    Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle, Text,
    Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED, PAPER_BG, QUERY_BLUE, SANS_FONT,
)


def cell(word, color=INK):
    label = Text(word, font="Georgia", font_size=32, color=color)
    box = Rectangle(width=label.width + .34, height=.70, stroke_color=color,
                    stroke_width=1.6, fill_color=CARD_BG, fill_opacity=1)
    return VGroup(box, label)


def caption(value, size=19):
    return Text(value, font=SANS_FONT, font_size=size, color=MUTED)


class Scene02SpanInput(AcademicScene):
    def construct(self):
        root = Path(__file__).parent
        audio_dir = root / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_span_input")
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
        self.add_section_header("EP 22 / FIG. 2", "两个缺口进入编码器")
        badge = make_paper_badge("Raffel et al., 2020 · Fig. 2").shift(LEFT*.25 + UP*.11)
        example = json.loads((root / "paper_brief.json").read_text("utf-8-sig"))["running_example"]
        words = example["source_cells"]
        cells = VGroup(*(cell(w) for w in words)).arrange(RIGHT, buff=.04)
        factor = 12.60 / cells.width
        cells.scale(factor).set_y(1.45)
        for box, label in cells:
            box.stretch_to_fit_height(.42)
            label.set_z_index(1)
        tag = caption("空格分词示例").move_to((-6.30, 1.96, 0), aligned_edge=LEFT)

        def window(start, stop, colors=None):
            colors = colors or {}
            return VGroup(*(cell(words[j], colors.get(j, INK)) for j in range(start, stop))
                          ).arrange(RIGHT, buff=.07).set_y(-.10)

        zoom = window(0, 5)
        begin(0)
        self.add(badge, tag, *(c[1] for c in cells))
        play(0, .65, LaggedStart(*(Create(c[0]) for c in cells), lag_ratio=.14),
             TransformFromCopy(cells[:5], zoom))
        # Put the text above the newly drawn opaque boxes.
        self.add(*(c[1] for c in cells))

        begin(1)
        def bar(width, height, color):
            return Rectangle(width=width, height=height, stroke_width=1,
                             stroke_color=color, fill_color=color, fill_opacity=1)
        rail = bar(10, .17, "#D4CEC0").move_to((-6.30, 2.55, 0), aligned_edge=LEFT)
        marked = bar(1.5, .17, QUERY_BLUE).align_to(rail, LEFT).set_y(2.55)
        ticks = VGroup(*(Line(rail.get_left()+RIGHT*j, rail.get_left()+RIGHT*j+DOWN*.16,
                              color=MUTED, stroke_width=1) for j in range(11)))
        percent = MathTex(r"15\%", color=QUERY_BLUE, font_size=34).next_to(rail, RIGHT, buff=.32)
        play(1, .68, Create(rail), Create(ticks), Create(marked), FadeIn(percent))
        begin(2)
        total = MathTex("500", font_size=34, color=INK).move_to(percent)
        count = MathTex("75", font_size=23, color=QUERY_BLUE).next_to(marked, UP, buff=.05)
        lengths = [1, 4, 2, 5, 3] * 5
        pieces = VGroup(*(bar(n*.113, .28, QUERY_BLUE) for n in lengths)).arrange(RIGHT, buff=.055)
        pieces.move_to((-6.30, -.1, 0), aligned_edge=LEFT)
        mean = MathTex(r"\frac{75}{25}=3", font_size=37, color=INK).next_to(pieces, RIGHT, buff=.40)
        play(2, .28, Transform(percent, total), FadeIn(count), FadeOut(zoom))
        enlarged = bar(sum(p.width for p in pieces), .28, QUERY_BLUE).align_to(pieces, LEFT).set_y(-.1)
        play(2, .49, TransformFromCopy(marked, enlarged))
        play(2, .76, ReplacementTransform(enlarged, pieces), FadeIn(mean))
        play(2, 1, FadeOut(VGroup(pieces, mean, percent, count, rail, marked, ticks)))

        pairs = []
        for i, (first, color, left, right) in enumerate(
                [(10, QUERY_BLUE, 9, 13), (18, KEY_AMBER, 17, 21)], start=3):
            begin(i)
            focus = window(left, right, {first: color, first+1: color})
            bracket = SurroundingRectangle(cells[first:first+2], color=color, buff=.045)
            pair = VGroup(*(cell(words[j], color) for j in (first, first+1))).arrange(RIGHT, buff=.07)
            pair.set_y(-1.65).align_to(cells, LEFT if i == 3 else RIGHT)
            play(i, .45, Create(bracket), TransformFromCopy(cells[left:right], focus))
            play(i, .84, TransformFromCopy(focus[first-left:first-left+2], pair),
                 *(FadeOut(cells[j][1]) for j in (first, first+1)),
                 *(cells[j][0].animate.set_stroke(color).set_fill(PAPER_BG) for j in (first, first+1)))
            play(i, 1, FadeOut(focus), FadeOut(bracket))
            for j in (first, first+1):
                cells[j].remove(cells[j][1])
            pairs.append(pair)

        sentinels = []
        for i, (first, symbol, color) in enumerate([(10, "<X>", QUERY_BLUE), (18, "<Y>", KEY_AMBER)], start=5):
            begin(i)
            holes = VGroup(cells[first][0], cells[first+1][0])
            token = cell(symbol, color)
            token.set_height(.42).align_to(holes, LEFT).set_y(1.45)
            delta = token.get_right()[0] - holes.get_right()[0]
            note = cell(symbol, color).set_x(pairs[i-5].get_x()).set_y(-.10)
            stem = Line(note.get_bottom()+DOWN*.07, pairs[i-5].get_top()+UP*.07,
                        color=color, stroke_width=2)
            play(i, .64, ReplacementTransform(holes, token),
                 *(c.animate.shift(RIGHT*delta) for c in cells[first+2:]))
            play(i, .90, TransformFromCopy(token, note), Create(stem))
            sentinels.append((token, note, stem))

        begin(7)
        row = VGroup(*cells[:10], sentinels[0][0], *cells[12:18], sentinels[1][0], cells[20])
        eos = cell("</s>", MUTED).set_height(.42).next_to(row, RIGHT, buff=.045)
        row.add(eos)
        frame = SurroundingRectangle(row, buff=.08, color=MUTED, stroke_width=1.5)
        title = caption("encoder").next_to(frame, UP, buff=.13).align_to(frame, LEFT)
        play(7, .46, ReplacementTransform(tag, title), FadeIn(eos), Create(frame),
             *(FadeOut(item) for _, note, stem in sentinels for item in (note, stem)))
        outlines = VGroup(*(c[0].copy().stretch_to_fit_height(.23).set_fill(PAPER_BG) for c in row))
        play(7, .90, ReplacementTransform(row, outlines),
             Transform(frame, SurroundingRectangle(outlines, buff=.08, color=MUTED, stroke_width=1.5)))
        self.wait_until(scene_duration)
