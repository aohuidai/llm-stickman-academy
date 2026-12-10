"""Paper-native diagrams and beat timing shared by the five projections."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Dot, FadeIn, FadeTransform, LEFT, Line, MathTex, Polygon, Rectangle,
    ReplacementTransform, RoundedRectangle, Text, UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, HEAD_PLUM, INK, KEY_AMBER, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)

ROOT = Path(__file__).parent
BRIEF = json.loads((ROOT / "paper_brief.json").read_text("utf8"))
SAMPLE = BRIEF["running_example"]
Q = np.array(BRIEF["nf4_appendix_codebook"])
Z = np.array(SAMPLE["normalized"])
INDEX = np.array(SAMPLE["indices"])


def math(s, x, y, color=INK, size=33, width=6.9):
    m = MathTex(s, color=color, font_size=size)
    if m.width > width:
        m.scale_to_fit_width(width)
    return m.move_to((x, y, 0))


def tag(s, x, y, color=INK):
    return Text(s, font=SANS_FONT, font_size=21, color=color).move_to((x, y, 0))


def rect(x, y, w, h, color, opacity=.25):
    return Rectangle(width=w, height=h, color=color, stroke_width=1.4,
                     fill_opacity=opacity).move_to((x, y, 0))


def line(x, y, u, v, color=INK):
    return Line((x, y, 0), (u, v, 0), color=color, stroke_width=2)


def arrow(x, y, u, v, color=INK):
    return Arrow((x, y, 0), (u, v, 0), buff=.03, color=color, stroke_width=2)


def axis():
    return line(-6, -.95, 1.2, -.95)


def pos(z):
    return -2.4 + 3.55*z


def dots(values):
    heights = {}
    group = VGroup()
    for i, v in enumerate(values):
        h = heights.get(v, 0)
        group.add(Dot((pos(v), -.85+.105*h, 0), radius=.045,
                      color=QUERY_BLUE if i == 0 else INK))
        heights[v] = h+1
    return group


def histogram():
    bars = VGroup()
    for j, count in enumerate(SAMPLE["histogram_counts"]):
        if count:
            h = count*.09
            bars.add(rect(pos(-.875+j*.25), -.95+h/2, .85, h, QUERY_BLUE))
    return bars


def ticks():
    return VGroup(*(line(pos(v), -1.13, pos(v), -.78,
                         VALUE_GREEN if v == 0 else INK) for v in Q))


class BeatScene(AcademicScene):
    def transition_start(self, i):
        return None

    def construct(self):
        timing_path = ROOT / "output/audio/narration_timings.json"
        if timing_path.exists():
            scenes = json.loads(timing_path.read_text("utf-8-sig"))["scenes"]
            timing = next(s for s in scenes if s["scene_id"] == self.scene_id)
            beats, duration = timing["beats"], timing["scene_duration"]
            audio_dir = timing_path.parent
            for beat in beats:
                self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])
        else:
            beats = [dict(start=5*i, end=5*i+5) for i in range(8)]
            duration = 40
        grid = self.add_paper_backdrop(show_grid=True)
        for seg in grid:
            if seg.get_top()[1] < -2.90:
                seg.set_stroke(opacity=0)
            elif seg.get_bottom()[1] < -2.90:
                start = seg.get_start()
                start[1] = -2.90
                seg.put_start_and_end_on(start, seg.get_end())
        self.add_section_header("EP 30 / QLoRA", self.heading)
        self.add(make_paper_badge("Dettmers et al., 2023 · QLoRA").shift(LEFT*.24 + UP*.08))
        self.add(tag("示例", -5.98, 2.65))
        previous = None
        for i, beat in enumerate(beats):
            if self.time < beat["start"]:
                self.wait_until(beat["start"])
            figure = self.diagram(i)
            formula = math(self.formulas[i], 4.13, .2, width=4.2)
            target = VGroup(figure, formula)
            intermediate = self.transition_start(i)
            if intermediate is not None:
                self.play(FadeTransform(previous, intermediate), run_time=.45)
                previous = intermediate
                self.play(ReplacementTransform(previous, target),
                          run_time=min(.85, .52*(beat["end"]-beat["start"])))
            else:
                self.play(FadeIn(target) if previous is None else FadeTransform(previous, target),
                          run_time=min(.65, .42*(beat["end"]-beat["start"])))
            previous = target
        if self.time < duration:
            self.wait_until(duration)
