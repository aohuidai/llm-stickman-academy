"""Native vector diagrams for the shared SmoothQuant example."""
import json
from pathlib import Path

import numpy as np
from manim import *
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, HEAD_PLUM, INK, KEY_AMBER, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)

ROOT = Path(__file__).resolve().parent
EX = json.loads((ROOT / "paper_brief.json").read_text("utf8"))["running_example"]
X, W, Y = (np.array(EX[key]) for key in ("X", "W", "Y"))
RAW, SM = (EX["variants"][key] for key in ("0", "0.5"))


def math_at(tex, x, y, size=32, color=INK):
    return MathTex(tex, font_size=size, color=color).move_to([x, y, 0])


def label(value, x, y):
    return Text(value, font=SANS_FONT, font_size=23, color=INK).move_to([x, y, 0])


def grid(values, x, y, color=QUERY_BLUE, limit=None, decimals=None, pitch=1.02):
    a = np.atleast_2d(values)
    limit = limit or max(abs(a).max(), 1)
    cells = VGroup()
    for (i, j), value in np.ndenumerate(a):
        pos = [x + (j-(a.shape[1]-1)/2)*pitch, y+((a.shape[0]-1)/2-i)*.66, 0]
        box = Rectangle(width=pitch-.025, height=.63, color=RULE_LINE, stroke_width=1)
        box.set_fill(color, opacity=.035+.43*min(1, abs(value)/limit)).move_to(pos)
        number = f"{value:g}" if decimals is None else f"{value:.{decimals}f}"
        cells.add(VGroup(box, math_at(number, *pos[:2], size=24)))
    return cells


def frame(items, color=ACCENT_RED):
    return SurroundingRectangle(items, buff=.035, color=color, stroke_width=2.2)


def bars(values, x, color):
    result = VGroup()
    for i, v in enumerate(values):
        cx = x+(i-1)*1.05
        h = 1.85*v/81
        result.add(Rectangle(width=.53, height=h, stroke_width=0, fill_color=color,
                             fill_opacity=.8).move_to([cx, -.82+h/2, 0]))
    return result


class BeatScene(AcademicScene):
    def transition(self, i, old, diagram):
        return FadeIn(diagram) if old is None else FadeTransform(old, diagram)

    def construct(self):
        timings = json.loads((ROOT/"output/audio/narration_timings.json").read_text("utf-8-sig"))
        part = next(s for s in timings["scenes"] if s["scene_id"] == self.sid)
        paper = self.add_paper_backdrop(show_grid=True)
        for seg in paper:
            if seg.get_top()[1] < -2.90:
                seg.set_stroke(opacity=0)
            elif seg.get_bottom()[1] < -2.90:
                start = seg.get_start()
                start[1] = -2.90
                seg.put_start_and_end_on(start, seg.get_end())
        self.add_section_header("EP 34", self.heading)
        self.add(make_paper_badge("Xiao et al., 2022 · SmoothQuant").shift(LEFT*.22 + UP*.12))
        old = None
        for i, beat in enumerate(part["beats"]):
            if self.time < beat["start"]:
                self.wait_until(beat["start"])
            self.add_sound(str(ROOT/"output/audio"/beat["audio_path"]))
            diagram = self.diagram(i)
            if diagram.width > 13.1 or diagram.get_top()[1] > 3.05 or diagram.get_bottom()[1] < -2.65:
                raise ValueError(f"Diagram exceeds stage: {self.sid} beat {i+1}")
            anim = self.transition(i, old, diagram)
            span = beat["end"] - beat["start"]
            duration = min(.65, .42*span) if isinstance(anim, FadeTransform) else min(1.15, .65*span)
            self.play(anim, run_time=duration)
            old = diagram
        self.wait_until(part["scene_duration"])


def example(*objects):
    return VGroup(label("示例", -6.04, 2.58), *objects)
