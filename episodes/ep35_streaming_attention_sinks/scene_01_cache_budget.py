"""Sequential PG19 decoding up to the first KV eviction."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, LEFT, Line,
    MathTex, Rectangle, RIGHT, SurroundingRectangle, Text, Transform,
    TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def math(tex, x, y, size=31, color=INK):
    return MathTex(tex, font_size=size, color=color).move_to((x, y, 0))


def label(value, x, y):
    return Text(value, font=SANS_FONT, font_size=21, color=MUTED).move_to((x, y, 0))


def box(x, y, w, h, color, fill, opacity=1):
    return Rectangle(width=w, height=h, stroke_color=color, stroke_width=1.6,
                     fill_color=fill, fill_opacity=opacity).move_to((x, y, 0))


def arrow(a, b, color):
    return Arrow((*a, 0), (*b, 0), buff=0, color=color, stroke_width=2.4,
                 max_tip_length_to_length_ratio=.24, tip_length=.13)


def pair(index, x):
    cells = VGroup()
    for symbol, y, color in (("k", .86, KEY_AMBER), ("v", .24, VALUE_GREEN)):
        tile = box(x, y, .96, .53, color, PAPER_BG)
        tint = tile.copy().set_fill(color, .14)
        cells.add(VGroup(tile, tint, math(rf"{symbol}_{{{index}}}", x, y, 26, color)))
    return cells


class Scene01CacheBudget(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_cache_budget")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if beats[i]["start"] > self.time:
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

        self.add_section_header("EP 35 / 01", "缓存预算")
        badge = make_paper_badge("StreamingLLM · Xiao et al., 2023").shift(LEFT*.24 + DOWN*.12)
        self.add(badge, label("PG19", -5.75, 2.15))
        head_x, pitch = -2.05, 1.05
        head = box(head_x, 2.15, 1.04, .71, QUERY_BLUE, PAPER_BG, 0).set_z_index(2)
        stream = VGroup()
        for i in range(8):
            x = head_x + i*pitch
            tile = box(x, 2.15, .93, .57, RULE_LINE, CARD_BG if i == 0 else PAPER_BG)
            stream.add(VGroup(tile))
        stream[0].add(math("x_0", head_x, 2.15))
        begin(0)
        play(0, .22, FadeIn(stream), Create(head))
        for i in (1, 2):
            word = math(f"x_{i}", stream[i].get_x(), 2.15)
            stream[i].add(word)
            play(0, .22+.35*i, stream.animate.shift(LEFT*pitch),
                 stream[i][0].animate.set_fill(CARD_BG).shift(LEFT*pitch))

        begin(1)
        current = stream[2][1]
        predict = arrow((head_x+.42, 2.66), (head_x+pitch, 2.66), QUERY_BLUE)
        play(1, .3, Transform(current, math("x_t", head_x, 2.15)), Create(predict))
        # Segment widths are illustrative categorical probabilities summing to one.
        bars = VGroup()
        left = 1.0
        for j, mass in enumerate((.13, .25, .36, .16, .10)):
            width = 4.8*mass
            bars.add(box(left+width/2, -1.40, width-.025, .35, QUERY_BLUE,
                         QUERY_BLUE, .45 if j == 2 else .12))
            left += width
        truth = Dot(bars[2].get_center(), radius=.075, color=INK)
        prob = math(r"p(\cdot\mid x_{0:t})", 2, -.88)
        successor = math("x_{t+1}", truth.get_x(), -1.88, 26)
        play(1, .61, FadeIn(bars), FadeIn(prob))
        play(1, .93, TransformFromCopy(current, truth), FadeIn(successor))

        begin(2)
        positions = [-4.4, -3.3, -2.2]
        cols = VGroup(*(pair(j, x) for j, x in zip(("t-2", "t-1", "t"), positions)))
        pages = VGroup(*(box(-3.30+d, .55+d, 3.32, 1.28, RULE_LINE, CARD_BG)
                         for d in (.18, .09, 0)))
        play(2, .42, FadeIn(pages), FadeIn(cols[:2]))
        play(2, .92, TransformFromCopy(VGroup(head, current), cols[2]))

        begin(3)
        query = math("q_t", .12, 1.66, 31, QUERY_BLUE)
        output = Dot((1.47, -.44, 0), radius=.085, color=VALUE_GREEN)
        result = math(r"o_t=\sum_j a_{tj}v_j", 3.22, -.44, 31, VALUE_GREEN)
        fan = VGroup(*(arrow((-.2, 1.66), (x, 1.15), QUERY_BLUE) for x in positions))
        links = VGroup(*(Line(c[0].get_bottom(), c[1].get_top(), color=KEY_AMBER) for c in cols))
        merge = VGroup(*(Line(c[1].get_bottom(), output.get_center(), color=VALUE_GREEN,
                              stroke_width=w) for c, w in zip(cols, (1.5, 3.5, 2))))
        play(3, .43, FadeIn(query), Create(fan))
        play(3, .63, Create(links))
        play(3, .96, Create(merge), FadeIn(output), FadeIn(result))

        begin(4)
        origin, crossing = (-5.4, -1.98, 0), (head_x, -.91, 0)
        axes = VGroup(arrow(origin[:2], (-.95, -1.98), MUTED),
                      arrow(origin[:2], (-5.4, -.56), MUTED),
                      label("占用", -5.75, -.82), math("t", -.85, -2.18, 25))
        play(4, .23, FadeOut(VGroup(query, output, result, fan, links, merge, pages, predict)),
             FadeIn(axes))
        growth = Line(origin, crossing, color=KEY_AMBER, stroke_width=3)
        for i in range(1, 4):
            added = pair(f"t+{i}", -2.2+i*1.1)
            # Recycle the leftmost token slot on the unread side of the reader.
            old = stream[0]
            stream.remove(old)
            old.move_to(stream[-1].get_center()+RIGHT*pitch)
            old.submobjects = [old[0]]
            old[0].set_fill(PAPER_BG)
            stream.add(old)
            arriving = stream[2]
            arriving.add(math(f"x_{{t+{i}}}", arriving.get_x(), 2.15, 28))
            self.add(stream)
            play(4, .23+i*.25, stream.animate.shift(LEFT*pitch), FadeIn(added),
                 Create(Line(growth.point_from_proportion((i-1)/3),
                             growth.point_from_proportion(i/3), color=KEY_AMBER, stroke_width=3)))
            cols.add(added)

        begin(5)
        xs = (-4.42, -3.32, -2.22, -1.12, 1.12, 2.22, 3.32, 4.42)
        packed = VGroup(*(pair(s, x) for s, x in zip(
            ("0", "1", "2", "3", "C-4", "C-3", "C-2", "C-1"), xs)))
        dots = VGroup(*(math(r"\cdots", 0, y) for y in (.86, .24)))
        cap = DashedLine((-5.4, -.91, 0), (-1.03, -.91, 0), color=KEY_AMBER)
        capacity = math("C=4096", -3.92, -.62, 28, KEY_AMBER)
        play(5, .57, Transform(cols, packed), FadeIn(dots), Create(cap), FadeIn(capacity))
        # At the boundary the fixed reader faces the first pending token.
        boundary = VGroup()
        for i in range(8):
            x = head_x+(i-2)*pitch
            tile = box(x, 2.15, .93, .57, RULE_LINE, CARD_BG if i<2 else PAPER_BG)
            item = VGroup(tile)
            if i<=2:
                item.add(math(("x_{C-2}", "x_{C-1}", "x_C")[i], x, 2.15, 27))
            boundary.add(item)
        play(5, .93, Transform(stream, boundary))

        begin(6)
        frame = SurroundingRectangle(VGroup(cols, dots), color=MUTED, buff=.12, stroke_width=1.7)
        leave = arrow((-5.06,.55), (-6.02,.55), ACCENT_RED)
        enter = arrow((6.02,.55), (5.06,.55), QUERY_BLUE)
        play(6, .36, Create(frame))
        play(6, .9, Create(leave), Create(enter),
             FadeIn(math("x_0", -5.58, .92, 29, ACCENT_RED)),
             FadeIn(math("x_C", 5.58, .92, 29, QUERY_BLUE)))

        begin(7)
        first = SurroundingRectangle(packed[0], buff=.06, color=ACCENT_RED, stroke_width=3)
        # The time guide is occluded behind the cache, whose slots are not time ticks.
        guide = VGroup(*(DashedLine((head_x, a, 0), (head_x, b, 0), color=ACCENT_RED,
                                    stroke_width=2) for a, b in ((1.78, 1.26), (-.17, -1.98))))
        play(7, .48, Create(first), Create(guide))
        play(7, .76, FadeIn(math("C", head_x, -2.20, 26, ACCENT_RED)),
             FadeIn(Dot(crossing, radius=.064, color=ACCENT_RED)))
        self.wait_until(scene_duration)
