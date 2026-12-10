"""A ring buffer's physical writes, chronological reads and RoPE positions."""
import json
from pathlib import Path

from manim import (
    Arc, ArcBetweenPoints, Arrow, Circle, Create, DOWN, FadeIn, FadeOut,
    Indicate, LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform,
    RIGHT, SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, INK, KEY_AMBER, MUTED, PAPER_BG, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def formula(value, x, y, size=30, color=INK):
    return MathTex(value, font_size=size, color=color).move_to((x, y, 0))


def label(value, x, y):
    return Text(value, font=SANS_FONT, font_size=19, color=MUTED).move_to((x, y, 0))


def box(x, y, width, height, color, opacity=.08):
    return Rectangle(width=width, height=height, stroke_color=color, stroke_width=1.7,
                     fill_color=color, fill_opacity=opacity).move_to((x, y, 0))


def span(left, right, y, color=MUTED):
    return VGroup(Line((left, y, 0), (right, y, 0)),
                  *(Line((x, y, 0), (x, y-.09, 0)) for x in (left, right))).set_stroke(color, 1.6)


def turn(x, y, color):
    return Arc(radius=.18, start_angle=-.5, angle=4.9, arc_center=(x, y, 0),
               color=color, stroke_width=2.5).add_tip(tip_length=.11, tip_width=.10)


class Scene04RollingCache(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_rolling_cache")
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
        self.add_section_header("EP 35 / FIG. 4", "固定首部，轮换尾部")
        badge = make_paper_badge("StreamingLLM · Xiao et al., 2023").shift(LEFT*.32 + UP*.18)
        self.add(badge)

        xs = [-4.9 + i*1.4 for i in range(8)]
        frames = VGroup(*(VGroup(box(x, 1.58, .95, .42, KEY_AMBER),
                                 box(x, 1.12, .95, .42, VALUE_GREEN)) for x in xs))

        def content(slot, token):
            x = xs[slot]
            return VGroup(formula(f"x_{token}", x, 2.02),
                          formula(f"k_{token}", x, 1.58, 26, KEY_AMBER),
                          formula(f"v_{token}", x, 1.12, 26, VALUE_GREEN))

        data = VGroup(*(content(i, i) for i in range(8)))
        physical = label("物理槽", -5.94, 1.35)
        ruler = span(-5.46, 5.46, 2.43)
        capacity = formula("C=8", 0, 2.76)
        origin = (1.46, -1.54, 0)
        plane = VGroup(*(Line((1.46+t, -1.54, 0), (1.46+t, 1.30, 0), color=RULE_LINE)
                         for t in (0, .71, 1.42, 2.13, 2.84)),
                       *(Line((1.46, -1.54+t, 0), (4.30, -1.54+t, 0), color=RULE_LINE)
                         for t in (0, .71, 1.42, 2.13, 2.84)),
                       Arrow(origin, (2.88, -.12, 0), buff=0, color=QUERY_BLUE))
        clock = formula("t=8", -4.9, 2.77, 26, MUTED)
        self.add(plane, clock)
        begin(0)
        play(0, .86, ReplacementTransform(plane, frames), FadeIn(data), FadeIn(physical),
             Transform(clock, formula("t=7", -5.04, 2.77, 26, MUTED)), Create(ruler), FadeIn(capacity))

        locks = VGroup(*(box(x, 1.35, 1.14, 1.02, KEY_AMBER, 0) for x in xs[:4]))
        pointer = turn(xs[4], .55, QUERY_BLUE)
        begin(1)
        play(1, .88, LaggedStart(*(Create(lock) for lock in locks), lag_ratio=.15), Create(pointer))

        history = VGroup(Circle(radius=.20, color=MUTED, stroke_width=1.5),
                         formula("5", 0, 0, 23, MUTED)).move_to((xs[5], 2.77, 0))
        for beat, slot, token in ((2, 4, 8), (3, 5, 9)):
            begin(beat)
            play(beat, .57, Transform(data[slot], content(slot, token)),
                 Transform(clock, formula(f"t={token}", -5.04, 2.77, 26, MUTED)),
                 *(tile.animate(rate_func=pulse).set_fill(opacity=.50) for tile in frames[slot]))
            extras = [FadeIn(history)] if token == 9 else []
            play(beat, .89, pointer.animate.set_x(xs[slot+1]), *extras)

        brackets = VGroup(span(-5.46, -.15, .58, KEY_AMBER), span(.15, 5.46, .58, VALUE_GREEN))
        query = formula("q_9", 0, -1.02, 38, QUERY_BLUE)
        arcs = VGroup(*(ArcBetweenPoints(query.get_top()+side*.12, b.get_bottom(), angle=angle,
                                         color=color, stroke_width=2)
                        for side, b, angle, color in zip((LEFT, RIGHT), brackets, (-.45, .45),
                                                         (KEY_AMBER, VALUE_GREEN))))
        begin(4)
        play(4, .20, FadeOut(pointer), FadeIn(query))
        play(4, .49, Create(brackets[0]), Create(arcs[0]), Indicate(locks, color=KEY_AMBER, scale_factor=1.02))
        play(4, .97, Create(brackets[1]), Create(arcs[1]),
             LaggedStart(*(Indicate(data[i], color=VALUE_GREEN, scale_factor=1.09)
                           for i in (6, 7, 4, 5)), lag_ratio=.5))

        order = (0, 1, 2, 3, 6, 7, 4, 5)
        reads, indices = VGroup(), VGroup()
        for j, slot in enumerate(order):
            color = KEY_AMBER if j < 4 else VALUE_GREEN
            reads.add(VGroup(box(xs[j], -.8, 1.04, .57, color),
                             data[slot][0].copy().move_to((xs[j], -.8, 0))))
            indices.add(formula(str(j), xs[j], -1.43, 25, MUTED))
        captions = VGroup(label("读取序", -5.95, -.8), label("位置", -5.95, -1.43))
        begin(5)
        play(5, .19, FadeOut(VGroup(query, arcs, brackets)))
        play(5, .92, FadeIn(captions), LaggedStart(*(TransformFromCopy(
            VGroup(frames[slot], data[slot]), reads[j]) for j, slot in enumerate(order)),
            lag_ratio=.10), FadeIn(indices))

        focus = SurroundingRectangle(VGroup(reads[4], indices[4]), buff=.05,
                                     color=QUERY_BLUE, stroke_width=2)
        rotations = VGroup()
        for j, expr, color in ((4, "R_4 k_6", KEY_AMBER), (7, "R_7 q_9", QUERY_BLUE)):
            rotations.add(VGroup(turn(0, 0, color), formula(expr, 0, 0, 33, color))
                          .arrange(RIGHT, buff=.17).move_to((xs[j], -2.00, 0)))
        begin(6)
        play(6, .43, Create(focus))
        play(6, .94, LaggedStart(*(FadeIn(r) for r in rotations), lag_ratio=.40))

        begin(7)
        play(7, .27, FadeOut(VGroup(data, frames, physical, locks, history, clock,
                                    reads, indices, captions, rotations, focus)))
        bar_y = .90
        split = -5.46 + 10.92*4/4096
        budget = VGroup(box((split+5.46)/2, bar_y, 5.46-split, .56, VALUE_GREEN, .17),
                        Line((-5.46, bar_y-.30, 0), (-5.46, bar_y+.30, 0),
                             color=KEY_AMBER, stroke_width=4))
        lens = Circle(radius=.91, color=KEY_AMBER, stroke_width=2.1,
                      fill_color=PAPER_BG, fill_opacity=1).move_to((-4.62, -.97, 0))
        detail = VGroup(*(box(0, 0, .23, .49, KEY_AMBER, .16) for _ in range(4)))
        detail.arrange(RIGHT, buff=.06).move_to(lens)
        leader = Line(budget[1].get_bottom(), lens.get_top(), color=KEY_AMBER, stroke_width=1.7)
        names = VGroup(formula("4", -4.62, -2.15, 34, KEY_AMBER),
                       formula("4092", .65, .23, 36, VALUE_GREEN))
        play(7, .68, Transform(ruler, span(-5.46, 5.46, 1.53)),
             Transform(capacity, formula("C=4096", 0, 1.94, 38)), FadeIn(budget))
        play(7, .95, Create(leader), Create(lens), FadeIn(detail), FadeIn(names))
        self.wait_until(scene_duration)


def pulse(t):
    return 1 - abs(2*t - 1)
