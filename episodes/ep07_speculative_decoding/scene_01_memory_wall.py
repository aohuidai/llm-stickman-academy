"""Figure 1's serial prefix and the weight reads behind one more token."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, Line, MathTex,
    Rectangle, ReplacementTransform, RIGHT, RoundedRectangle, Text, Transform,
    TransformFromCopy, UP, ValueTracker, VGroup, linear,
)

from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED, PAPER_BG, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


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

        def label(word, color=INK):
            return Text(word, font=SANS_FONT, font_size=24, color=color)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())

        self.add_section_header("EP 07", "串行访存")
        badge = make_paper_badge("Leviathan et al., 2023 / Fig. 1").shift(LEFT*.28 + UP*.09)
        prefix = VGroup(*(make_token_pill(w, accent=VALUE_GREEN, font_size=32)
                          for w in ("japan", "'", "s", "benchmark")))
        slot = RoundedRectangle(width=.92, height=.58, corner_radius=.09,
                                stroke_width=2, color=QUERY_BLUE)
        VGroup(*prefix, slot).arrange(RIGHT, buff=.16).set_y(2.40)
        ticks = VGroup(*(Line(DOWN*.12, UP*.12, color=MUTED, stroke_width=2)
                         for _ in range(38))).arrange(RIGHT, buff=.245)
        ticks.move_to((-1.27, -2.08, 0))
        count = MathTex("38", color=INK, font_size=32).next_to(ticks, RIGHT, buff=.30)
        cursor = Rectangle(width=.205, height=.40, color=QUERY_BLUE, stroke_width=2)
        index = ValueTracker(0)
        cursor.move_to(ticks[0])
        begin(0)
        self.add(badge)
        play(0, .29, LaggedStart(*(FadeIn(p, shift=RIGHT*.10) for p in prefix),
                                 Create(slot), lag_ratio=.22))
        play(0, .48, LaggedStart(*(Create(t) for t in ticks), lag_ratio=.05), FadeIn(count))
        self.add(cursor)
        cursor.add_updater(lambda obj: obj.move_to(ticks[round(index.get_value())]))
        play(0, .96, index.animate(rate_func=linear).set_value(37))
        cursor.clear_updaters()

        panels = VGroup(*(RoundedRectangle(width=5.94, height=2.92, corner_radius=.13,
                            color=RULE_LINE, stroke_width=1.3, fill_color=PAPER_BG,
                            fill_opacity=1).move_to((x, .13, 0)) for x in (-3.25, 3.25)))
        titles = VGroup(*(label(name).move_to(panel.get_corner(UP+LEFT) + RIGHT*.32 + DOWN*.34,
                                             aligned_edge=LEFT)
                          for name, panel in zip(("显存", "计算单元"), panels)))
        weights = VGroup(*(Rectangle(width=1.88, height=.25, color=QUERY_BLUE,
                            stroke_width=1.3, fill_color=QUERY_BLUE, fill_opacity=opacity)
                           for opacity in (.15, .27, .40))).arrange(DOWN, buff=.13)
        weights.move_to((-3.94, -.10, 0))
        weight_label = label("层权重", MUTED).next_to(weights, RIGHT, buff=.30)
        activation = VGroup(*(Rectangle(width=.30, height=.24, color=QUERY_BLUE,
                              fill_color=QUERY_BLUE, fill_opacity=.22, stroke_width=1.4)
                              for _ in weights)).arrange(DOWN, buff=.14).move_to((1.70, -.10, 0))
        cells = VGroup(*(Rectangle(width=.38, height=.29, stroke_width=1.6, color=MUTED)
                         for _ in range(12))).arrange_in_grid(rows=3, cols=4, buff=(.08, .09))
        cells.move_to((slot.get_x()+.50, -.10, 0))
        multiply = label("乘法阵列", MUTED).next_to(cells, DOWN, buff=.18)
        bus = Arrow(weights.get_right()+RIGHT*.15, activation.get_left()-RIGHT*.09,
                    buff=0, color=MUTED, stroke_width=2.3, tip_length=.15)
        begin(1)
        play(1, .23, FadeIn(panels), FadeIn(titles), FadeIn(weights), FadeIn(weight_label),
             TransformFromCopy(slot, activation), FadeIn(cells), FadeIn(multiply))
        play(1, .39, FadeOut(weight_label), Create(bus))
        for row, weight in enumerate(weights):
            packet = weight.copy().set_z_index(2)
            self.add(packet)
            dest = cells[4*row:4*row+4]
            play(1, .53 + .14*row, Transform(packet, dest.copy().set_fill(QUERY_BLUE, .32)))
            self.remove(packet)
            dest.set_fill(QUERY_BLUE, .32)
        output = Arrow((slot.get_x(), cells.get_top()[1]+.08, 0), slot.get_bottom(),
                       buff=.07, color=QUERY_BLUE, stroke_width=2, tip_length=.13)
        play(1, .97, Create(output), slot.animate.set_fill(QUERY_BLUE, .22))

        begin(2)
        axis_y = -2.08
        wait_bar = Rectangle(width=5.35, height=.15, stroke_width=0,
                             fill_color=QUERY_BLUE, fill_opacity=.55).move_to((-2.85, axis_y, 0))
        compute_bar = Rectangle(width=.86, height=.15, stroke_width=0,
                                fill_color=MUTED, fill_opacity=1).next_to(wait_bar, RIGHT, buff=.07)
        waits = label("等权重", QUERY_BLUE).next_to(wait_bar, UP, buff=.12)
        work = label("乘法", MUTED).next_to(compute_bar, UP, buff=.12)
        play(2, .17, FadeOut(output), FadeOut(cursor), FadeOut(count),
             cells.animate.set_fill(opacity=0), FadeOut(ticks), FadeOut(bus))
        play(2, .46, Create(bus), Create(wait_bar), FadeIn(waits))
        play(2, .55, FadeIn(compute_bar), FadeIn(work))

        rails = VGroup(*(Line((-3.68, y, 0), (-.40, y, 0), color=color, stroke_width=2.8)
                         for y, color in ((-1.83, KEY_AMBER), (-2.36, QUERY_BLUE))))
        names = VGroup(*(MathTex(tex, font_size=33, color=color).next_to(rail, RIGHT, buff=.23)
                         for tex, color, rail in zip((r"M_q:6\,\mathrm{M}", r"M_p:97\,\mathrm{M}"),
                                                      (KEY_AMBER, QUERY_BLUE), rails)))
        play(2, .74, FadeOut(waits), FadeOut(work), ReplacementTransform(wait_bar, rails[0]),
             ReplacementTransform(compute_bar, rails[1]))
        play(2, .96, LaggedStart(*(FadeIn(name, shift=DOWN*.13) for name in names), lag_ratio=.38))
        self.wait_until(scene_duration)
