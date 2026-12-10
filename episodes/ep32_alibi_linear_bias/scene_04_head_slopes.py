"""Compare fixed ALiBi slopes with content and distance held constant."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Circle, Create, DashedLine, DOWN, FadeIn, FadeOut, Indicate, LaggedStart,
    LEFT, Line, MathTex, Rectangle, RIGHT, Text, Transform, TransformFromCopy,
    UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, VALUE_GREEN,
)


class Scene04HeadSlopes(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_head_slopes")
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
        self.add_section_header("EP 32 / 04", "八个头的距离尺度")
        self.add(make_paper_badge("Press et al. (2021) · 示例").shift(LEFT*.2 + UP*.07))

        def tex(expr, size=26, color=INK):
            return MathTex(expr, font_size=size, color=color)

        def pin(i, color):
            return Circle(radius=.055, color=color, stroke_width=1.8,
                          fill_color=color if i == 0 else PAPER_BG, fill_opacity=1)

        def token(i):
            word = Text(("The", "big", "gray", "cat")[i], font="Georgia", font_size=23, color=INK)
            if i in (0, 2):
                return VGroup(pin(i, QUERY_BLUE), word).arrange(RIGHT, buff=.065)
            return word

        centers = (-3.2, 3.2)
        offsets = np.array([-1.95, -.65, .65, 1.95])
        content = np.array([2., 1., 2., 0.])
        distances = np.arange(3, -1, -1)
        unit = .58

        def bars(cx, scores, color):
            result = VGroup()
            for x, score in zip(cx + offsets, scores):
                if score == 0:
                    shape = Line((x-.27, 0, 0), (x+.27, 0, 0), color=color, stroke_width=3)
                else:
                    shape = Rectangle(width=.54, height=score*unit, color=color, stroke_width=1.8,
                                      fill_color=color, fill_opacity=.55).move_to((x, score*unit/2, 0))
                result.add(shape)
            return result

        def panel(cx, scores):
            axis = Line((cx-2.65, 0, 0), (cx+2.65, 0, 0), color=MUTED, stroke_width=1.5)
            words = VGroup(*(token(i).move_to((cx+x, -.27, 0)) for i, x in enumerate(offsets)))
            return VGroup(axis, words, bars(cx, scores, KEY_AMBER))

        begin(0)
        left = panel(0, [3.5, 1, 2, 0])
        self.add(left)
        play(0, .35, Transform(left[2][0], bars(0, content, KEY_AMBER)[0]))
        right = panel(centers[1], content)
        play(0, .9, TransformFromCopy(left, right), left.animate.shift(LEFT*3.2))

        begin(1)
        guides = VGroup(*(DashedLine(left[2][i].get_corner(UP+RIGHT),
                                     right[2][i].get_corner(UP+LEFT), dash_length=.09,
                                     color=KEY_AMBER, stroke_width=1.3) for i in (1, 2)))
        slot_width = 3.2
        rows = [-.76, -1.19, -1.62, -2.05]
        slots = VGroup()
        for cx in centers:
            for i, y in enumerate(rows):
                track = Rectangle(width=slot_width, height=.17, color=RULE_LINE, stroke_width=1,
                                  fill_color=CARD_BG, fill_opacity=1).move_to((cx, y, 0))
                slots.add(VGroup(track, token(i).scale(.82).next_to(track, LEFT, buff=.13)))
        play(1, .85, Create(guides), FadeIn(slots))

        begin(2)
        slopes = 2.0 ** -np.arange(1, 9)
        strokes = VGroup()
        for x, m in zip(np.linspace(-3.5, 5.45, 8), slopes):
            strokes.add(Line((x-.44, 2.5+.44*m, 0), (x+.44, 2.5-.44*m, 0),
                             color=HEAD_PLUM, stroke_width=3))
        law = tex(r"m_h=2^{-h}", 32, HEAD_PLUM).move_to((-5.38, 2.5, 0))
        tags = VGroup(*(tex(expr, 23, HEAD_PLUM).next_to(strokes[i], DOWN, buff=.08)
                        for i, expr in ((0, r"1/2"), (7, r"1/256"))))
        play(2, .9, FadeOut(guides), FadeIn(law), LaggedStart(*(Create(s) for s in strokes),
             lag_ratio=.22), FadeIn(tags))

        begin(3)
        play(3, .62, LaggedStart(*(Indicate(s, color=KEY_AMBER) for s in strokes), lag_ratio=.55))
        play(3, .94, FadeOut(strokes[1:-1]), FadeOut(law), tags.animate.scale(1.12, about_point=tags.get_center()))

        fills = VGroup()
        readouts = VGroup()
        outlines = VGroup()
        segments = []
        probabilities = []
        for side, (cx, m, col, idx, beat) in enumerate(zip(
                centers, (slopes[0], slopes[-1]), (left, right), (0, 7), (4, 5))):
            begin(beat)
            scores = content - m*distances
            p = np.exp(scores - scores.max())
            p /= p.sum()
            probabilities.append(p)
            original = col[2].copy().set_fill(opacity=0).set_stroke(KEY_AMBER, 1.7)
            outlines.add(original)
            self.add(original)
            stroke = strokes[idx]
            header = VGroup(stroke.copy(), tags[side].copy()).arrange(RIGHT, buff=.17)
            header.move_to((cx, 1.83, 0))
            cuts = VGroup(*(Line((cx+offsets[i]+.34, unit*content[i], 0),
                                 (cx+offsets[i]+.34, unit*scores[i], 0),
                                 color=HEAD_PLUM, stroke_width=3) for i in range(3)))
            segments.append(cuts)
            play(beat, .47, Transform(stroke, header[0]), Transform(tags[side], header[1]),
                 Transform(col[2], bars(cx, scores, QUERY_BLUE)), Create(cuts))
            panel_fills, numbers = VGroup(), VGroup()
            for i, prob in enumerate(p):
                track = slots[side*4+i][0]
                panel_fills.add(Rectangle(width=slot_width*prob, height=.16, stroke_width=0,
                                    fill_color=VALUE_GREEN, fill_opacity=.86).move_to(
                                    track.get_left(), aligned_edge=LEFT))
                numbers.add(tex(rf"\approx {prob:.2f}", 23, VALUE_GREEN).next_to(track, RIGHT, buff=.10))
            fills.add(panel_fills)
            readouts.add(numbers)
            if side == 0:
                play(beat, .91, FadeIn(panel_fills), FadeIn(numbers))
            else:
                score_tags = VGroup(*(tex(rf"\approx {scores[i]:.2f}", 22, QUERY_BLUE)
                                    .next_to(col[2][i], UP, buff=.06) for i in (0, 2)))
                play(beat, .92, FadeIn(score_tags))

        begin(6)
        play(6, .32, FadeIn(fills[1]), FadeIn(readouts[1]))
        # Expand the same probability interval on both candidate tracks.
        lo, hi = .397, .402
        inset = VGroup()
        marks = []
        for i, y in ((0, 2.79), (2, 2.39)):
            axis = Line((-2.8, y, 0), (1.65, y, 0), color=RULE_LINE, stroke_width=2)
            x = axis.point_from_proportion((probabilities[1][i]-lo)/(hi-lo))
            mark = pin(i, VALUE_GREEN).scale(1.3).move_to(x)
            inset.add(axis, token(i).next_to(axis, LEFT, buff=.18),
                      tex(f"{probabilities[1][i]:.6f}", 23, VALUE_GREEN).next_to(axis, RIGHT, buff=.16))
            marks.append(mark)
        order = tex("a_3>a_1", 32, VALUE_GREEN).move_to((4.45, 2.57, 0))
        play(6, .91, FadeIn(inset), FadeIn(order), *(TransformFromCopy(fills[1][i], mark)
             for i, mark in zip((0, 2), marks)))

        begin(7)
        distance_axis = Line((-3.9, .93, 0), (4.3, .93, 0), color=MUTED, stroke_width=1.6)
        ticks = VGroup()
        for d in range(4):
            x = -3.9 + 2.5*d
            ticks.add(Line((x, .93, 0), (x, 1.04, 0), color=MUTED),
                      tex(str(d), 23).move_to((x, 1.26, 0)))
        ticks.add(tex("i-j").next_to(distance_axis, RIGHT, buff=.18))
        play(7, .45, FadeOut(VGroup(left, right, outlines, slots, fills, readouts, score_tags,
                                    inset, order, *marks)), Create(distance_axis), FadeIn(ticks))
        for side, idx in enumerate((0, 7)):
            m = slopes[idx]
            end = (3.6, .93-1.6*3*m, 0)
            target = Line((-3.9, .93, 0), end, color=HEAD_PLUM, stroke_width=5 if side == 0 else 2)
            play(7, .70+.25*side, Transform(strokes[idx], target),
                 Transform(segments[side], VGroup(*(Line((-3.9+2.5*d, .93, 0),
                         (-3.9+2.5*d, .93-1.6*m*d, 0), color=HEAD_PLUM, stroke_width=1.2)
                         for d in (3, 2, 1)))),
                 tags[side].animate.next_to(target.get_end(), DOWN, buff=.12))
        self.wait_until(scene_duration)
