"""Track one history row through the four attention layouts of Figure 3."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DOWN, FadeIn, FadeOut, ImageMobject, LaggedStart, LEFT,
    Line, MathTex, Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle,
    Text, Transform, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, SERIF_FONT, VALUE_GREEN,
)


def label(s, color=INK):
    return Text(s, font=SERIF_FONT, font_size=25, color=color)


def math(s, color=INK):
    return MathTex(s, font_size=32, color=color)


def cell(s, color, width=.66, height=.48):
    border = Rectangle(width=width, height=height, stroke_color=color, stroke_width=1.7,
                       fill_color=color, fill_opacity=.12)
    return VGroup(border, math(s, color).move_to(border))


def pair():
    return VGroup(cell("k", KEY_AMBER), cell("v", VALUE_GREEN)).arrange(RIGHT, buff=.05)


class Scene01MemoryWall(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_memory_wall")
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

        self.add_section_header("EP 04", "历史缓存")
        badge = make_paper_badge("DeepSeek-AI, 2024 · Fig. 3").shift(.22 * LEFT + .09 * UP)
        self.add(badge)
        ys = (1.38, .48, -.42, -1.32)
        rows = VGroup(*(VGroup(pair(), pair(), math(r"\cdots", MUTED)).arrange(RIGHT, buff=.18)
                        .move_to((-3.95, y, 0)) for y in ys))
        history = label("历史缓存").next_to(rows[0], UP, buff=.36).align_to(rows[0], LEFT)
        axis = Arrow((-6.16, 1.69, 0), (-6.16, -1.70, 0), buff=0, color=MUTED,
                     stroke_width=1.6, tip_length=.13)
        query = cell("q_m", QUERY_BLUE, 1.2, .74).move_to((4.35, .48, 0))
        current = label("当前查询").next_to(query, UP, buff=.28)
        lines = VGroup(*(Arrow(query.get_left(), r.get_right(), buff=.12, color=QUERY_BLUE,
                               stroke_width=2, tip_length=.14) for r in rows[:3]))
        blank = Rectangle(width=rows[3].width, height=.48, color=RULE_LINE,
                          stroke_width=1.6).move_to(rows[3])
        begin(0)
        play(0, .24, FadeIn(history), Create(axis), FadeIn(rows[:3]), FadeIn(query), FadeIn(current))
        play(0, .69, LaggedStart(*(Create(line) for line in lines), lag_ratio=.55))
        play(0, .80, Create(blank))
        play(0, 1, ReplacementTransform(blank, rows[3]))

        begin(1)
        marked = SurroundingRectangle(rows[1], buff=.11, color=ACCENT_RED, stroke_width=2)
        others = VGroup(rows[0], rows[2], rows[3])
        zoom = VGroup(rows[1], marked)
        play(1, .16, Create(marked), FadeOut(lines), FadeOut(VGroup(query, current)),
             others.animate.set_color(MUTED).set_opacity(.24))
        play(1, .33, zoom.animate.scale(1.32).move_to((0, .65, 0)))
        tick = VGroup(math("n"), Line((0, -.32, 0), (0, .32, 0), color=ACCENT_RED,
                                      stroke_width=3)).arrange(RIGHT, buff=.17).move_to((-5.84, -.57, 0))
        play(1, .44, FadeOut(zoom), FadeOut(others), FadeOut(history), FadeOut(axis), FadeIn(tick))

        source = Path(__file__).resolve().parent / "assets" / "dsattn_warm.png"
        figure = ImageMobject(str(source)).scale_to_fit_height(2.4).set_y(1.6)
        # The dashed separators in the published image divide unequal columns.
        def column(lo, hi):
            return Rectangle(width=figure.width * (hi-lo), height=figure.height+.06,
                             color=ACCENT_RED, stroke_width=2.4).move_to(
                                 figure.get_left() + RIGHT * figure.width * (hi+lo)/2)

        box = column(0, .244)
        xs = (-3.7, -1.65, 1.65, 3.7)
        heads = VGroup(*(cell(fr"q_{{m,{i}}}", QUERY_BLUE, 1.16).move_to((x, -1.88, 0))
                         for x, i in zip(xs, ("1", "2", "h-1", "h"))))
        dots = math(r"\cdots", MUTED).move_to((0, -1.88, 0))
        pairs = VGroup(*(pair().move_to((x, -.52, 0)) for x in xs))

        def connections(destinations):
            return VGroup(*(Line(q.get_top(), p.get_bottom(), color=QUERY_BLUE,
                                 stroke_width=1.8) for q, p in zip(heads, destinations)))

        wires = connections(pairs)
        def count(symbol):
            return VGroup(label("键值对"), math(symbol)).arrange(RIGHT, buff=.17).move_to((5.22, -.52, 0))

        number = count("h")
        play(1, .72, FadeIn(figure), Create(box), FadeIn(heads), FadeIn(dots))
        play(1, 1, FadeIn(pairs), Create(wires), FadeIn(number))

        begin(2)
        groups = VGroup(*(pair().move_to((x, -.52, 0)) for x in (-2.68, 2.68)))
        shared = pair().move_to((0, -.52, 0))
        for end, lo, hi, targets, mapping, symbol in (
            (.5, .244, .477, groups, (0, 0, 1, 1), "g"),
            (1, .477, .691, VGroup(shared), (0, 0, 0, 0), "1"),
        ):
            # Move every old KV pair to its new cluster, then keep one copy per cluster.
            play(2, end, Transform(box, column(lo, hi)), Transform(number, count(symbol)),
                 Transform(wires, connections([targets[j] for j in mapping])),
                 *(Transform(p, targets[i*len(targets)//len(pairs)].copy())
                   for i, p in enumerate(pairs)))
            self.remove(pairs, *pairs)
            pairs = targets
            self.add(pairs)

        begin(3)
        play(3, .27, Transform(box, column(.691, 1)), FadeOut(wires), FadeOut(number),
             FadeOut(heads), FadeOut(dots))
        latent = cell(r"c_n^{KV}", HEAD_PLUM, .98, 1.32).move_to((-2.65, -1.16, 0))
        play(3, .56, ReplacementTransform(pairs, latent))
        outlets = VGroup()
        branches = VGroup()
        for y, symbol, color in ((-.56, "k", KEY_AMBER), (-1.78, "v", VALUE_GREEN)):
            outputs = VGroup(cell(fr"{symbol}^C_{{n,1}}", color, 1.12),
                             math(r"\cdots", MUTED), cell(fr"{symbol}^C_{{n,h}}", color, 1.12))
            outputs.arrange(RIGHT, buff=.25).move_to((2.34, y, 0))
            outlets.add(outputs)
            branches.add(Arrow(latent.get_right(), outputs.get_left(), buff=.10,
                               color=color, stroke_width=2.3, tip_length=.17))
        play(3, 1, LaggedStart(*(Create(b) for b in branches), lag_ratio=.22), FadeIn(outlets))
        self.wait_until(scene_duration)
