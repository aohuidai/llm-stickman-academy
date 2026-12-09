"""Build the T5 span-corruption target from the two missing spans."""
import json
from pathlib import Path

from manim import (
    Create, DashedLine, DOWN, FadeIn, FadeOut, Indicate, LaggedStart, LEFT,
    Line, ReplacementTransform, RIGHT, RoundedRectangle, Text, Transform,
    TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT,
)


def card(word, color, width, height, size):
    accent = color != RULE_LINE
    label = Text(word, font="Georgia", font_size=size, color=color if accent else INK)
    label.scale(min(1, (width - .08) / label.width, height * .60 / label.height))
    box = RoundedRectangle(width=width, height=height, corner_radius=.055,
                           stroke_color=color, stroke_width=2 if accent else 1,
                           fill_color=CARD_BG if accent else PAPER_BG, fill_opacity=1)
    return VGroup(box, label).set_z_index(2)


def strip(words, colors, y):
    # Allocate space in proportion to the printed word lengths, with a minimum
    # width for punctuation and the single-letter article.
    weights = [max(2.1, len(w) + 1.3) for w in words]
    unit = (12.62 - .035 * (len(words) - 1)) / sum(weights)
    return VGroup(*(card(w, colors.get(w, RULE_LINE), unit * weight, .46, 18)
                    for w, weight in zip(words, weights))).arrange(RIGHT, buff=.035).set_y(y)


def caption(title, y):
    return Text(title, font=SANS_FONT, color=MUTED, font_size=19).move_to(
        (-6.31, y, 0), aligned_edge=LEFT)


class Scene03SentinelTarget(AcademicScene):
    def construct(self):
        episode = Path(__file__).parent
        audio_dir = episode / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_sentinel_target")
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
        self.add_section_header("EP 22 / FIG. 2", "按顺序写出缺失片段")
        badge = make_paper_badge("Raffel et al., 2020 · Fig. 2").shift(LEFT*.25 + UP*.10)
        example = json.loads((episode / "paper_brief.json").read_text("utf-8-sig"))["running_example"]
        colors = dict(zip(example["target"], [QUERY_BLUE]*3 + [KEY_AMBER]*3 + [HEAD_PLUM, MUTED]))
        top = strip(example["encoder"], colors, 1.90)
        # Proportional target card widths so long words ("psychological") stay large and crisp.
        widths = [1.14, 1.54, 1.36, 1.14, 2.24, 1.46, 1.14, 1.14]
        gap = 0.18
        total_w = sum(widths) + gap * (len(widths) - 1)
        cursor_x = -total_w / 2
        target = []
        for w, width in zip(example["target"], widths):
            target.append(card(w, colors[w], width, .66, 29).move_to((cursor_x + width / 2, .15, 0)))
            cursor_x += width + gap
        chunks = [1, 2, 4, 5]
        for j in chunks:
            target[j].shift(DOWN*1.70 + (RIGHT*.38 if j >= 4 else RIGHT*0))
        self.add_to_stage(badge, top, caption("输入", 2.45), caption("目标", -.47),
                          *(target[j] for j in chunks))
        begin(0)
        play(0, .86, LaggedStart(*(target[j].animate.set_y(.15) for j in chunks), lag_ratio=.13))

        def pair(i, j, lane):
            dest = target[j]
            source = top[example["encoder"].index(example["target"][j])]
            start, end = source.get_bottom(), dest.get_top()
            elbows = [(start[0], lane, 0), (end[0], lane, 0)]
            points = [start, *elbows, end]
            route = VGroup(*(DashedLine(a, b, dash_length=.08, color=colors[example["target"][j]],
                                        stroke_width=1.8) for a, b in zip(points, points[1:])))
            moving = source.copy().move_to(elbows[0])
            play(i, .20, Create(route[0]), TransformFromCopy(source, moving))
            play(i, .45, Create(route[1]), moving.animate.move_to(elbows[1]))
            play(i, .60, Create(route[2]), ReplacementTransform(moving, dest))
            return route

        begin(1)
        blue = pair(1, 0, 1.34)
        begin(2)
        underline = Line(target[0].get_corner(DOWN+LEFT), target[2].get_corner(DOWN+RIGHT),
                         color=QUERY_BLUE, stroke_width=4).shift(DOWN*.055)
        play(2, .86, Create(underline), blue.animate.set_stroke(opacity=.50))

        begin(3)
        amber = pair(3, 3, .95)
        play(3, .76, *(target[j].animate.shift(LEFT*.38) for j in (4, 5)))
        play(3, .96, Indicate(VGroup(target[3], target[4], target[5]),
                              color=KEY_AMBER, scale_factor=1.04))

        begin(4)
        play(4, .78, FadeIn(target[6]), amber.animate.set_stroke(opacity=.50))
        begin(5)
        retained = [k for k, w in enumerate(example["encoder"]) if w not in colors]
        guides = VGroup(*(Line(top[k].get_bottom(), top[k].get_bottom()+DOWN*.20,
                               color=RULE_LINE, stroke_width=1) for k in retained))
        play(5, .28, FadeIn(guides))
        play(5, .87, FadeOut(guides, shift=UP*.18), FadeOut(underline),
             *(top[k].animate.set_opacity(.52) for k in retained))

        begin(6)
        draft = top[:-1].copy().set_opacity(1).set_y(-1.55)
        restored = strip(example["source_cells"], colors, -1.55)
        title = caption("复原", -1.04)
        play(6, .29, TransformFromCopy(top[:-1], draft), FadeIn(title))
        moves = []
        cursor = 0
        for cell, word in zip(draft, example["encoder"]):
            if word in ("<X>", "<Y>"):
                moves.append(ReplacementTransform(cell, restored[cursor:cursor+2]))
                cursor += 2
            else:
                moves.append(ReplacementTransform(cell, restored[cursor]))
                cursor += 1
        play(6, .90, *moves)
        begin(7)
        play(7, .35, FadeOut(restored), FadeOut(title))
        play(7, .76, FadeIn(target[7]))
        self.wait_until(scene_duration)
