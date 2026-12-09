"""Shared paper stage and numeric geometry for the five query-projection shots."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Circle, DashedLine, Dot, FadeIn, Line, MathTex, Polygon, Rectangle,
    Square, Text, Transform, VGroup,
)
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, HEAD_PLUM, INK, KEY_AMBER, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)

ROOT = Path(__file__).parent
EXAMPLE = json.loads((ROOT / "paper_brief.json").read_text("utf8"))["example"]
SAMPLES = EXAMPLE["samples"]
BASE, TARGET, SHIFT = [
    np.array([s[key] for s in SAMPLES]) for key in ("base", "target", "rank_two_shift")
]
B1, B2 = np.array(EXAMPLE["B"]).T
ZERO = np.zeros(3)


def math(tex, x, y, color=INK, width=4.6, size=33):
    obj = MathTex(tex, font_size=size, color=color)
    if obj.width > width:
        obj.scale_to_fit_width(width)
    return obj.move_to((x, y, 0))


def project(v):
    x, y, z = v
    return np.array([3.12 + .84*(x-.55*y), -.55 + .84*(.35*y+z), 0])


def segment(a, b, color=RULE_LINE, dashed=False):
    cls = DashedLine if dashed else Line
    return cls(project(a), project(b), color=color, stroke_width=1.4)


def arrow(a, b, color):
    if np.allclose(a, b):
        return Dot(project(a), radius=.04, color=color)
    return Arrow(project(a), project(b), buff=0, color=color, stroke_width=3,
                 max_tip_length_to_length_ratio=.22)


def marker(i, pos, color, hollow=False):
    obj = Circle(radius=.083) if i == 0 else Square(side_length=.145)
    if i == 2:
        obj.rotate(np.pi/4)
    return obj.set_stroke(color, width=2).set_fill(color, opacity=0 if hollow else 1).move_to(pos)


def grid(mapping):
    group = VGroup()
    for t in np.arange(-1, 1.6, .5):
        for u, v in [((t,-1), (t,1.5)), ((-1,t),(1.5,t))]:
            group.add(Line(mapping(*u), mapping(*v), color=RULE_LINE, stroke_width=1))
    return group


def inputs(selected=None):
    def point(x, y):
        return (-4.6+.84*x, .12+.84*y, 0)
    obj = grid(point)
    for i, s in enumerate(SAMPLES):
        obj.add(marker(i, point(*s["x"]), QUERY_BLUE, selected is not None and i != selected))
    return obj


def output_grid():
    w = np.array(EXAMPLE["W_0"])
    g = grid(lambda x,y: project(w @ [x,y]))
    g.add(segment(ZERO, [0,0,2.4], INK))
    return g


def marks(values, color, hollow=False):
    return VGroup(*(marker(i, project(v), color, hollow) for i,v in enumerate(values)))


def plane(origin=ZERO):
    u, v = .82*B1, .82*B2
    g = VGroup(Polygon(*(project(origin+k) for k in (-u-v,u-v,u+v,-u+v)),
                       color=VALUE_GREEN, fill_opacity=.10, stroke_width=1))
    for t in [-.5,0,.5]:
        g.add(segment(origin+t*u-v, origin+t*u+v), segment(origin+t*v-u, origin+t*v+u))
    return g


def formula(tex):
    return math(tex, 0, -2.21, width=12.5, size=36)


def matrix(symbol, entries, x, y, color=INK):
    tex = r"\\".join("&".join(str(v) for v in row) for row in entries)
    return math(symbol+r"=\begin{bmatrix}"+tex+r"\end{bmatrix}", x, y, color, width=2.8)


class PaperShot(AcademicScene):
    def construct(self):
        sid = self.scene_id
        timings = ROOT / "output/audio/narration_timings.json"
        if timings.exists():
            scenes = json.loads(timings.read_text("utf-8-sig"))["scenes"]
            record = next(s for s in scenes if s["scene_id"] == sid)
            starts = [b["start"] for b in record["beats"]]
            duration = record["scene_duration"]
        else:
            starts = list(range(0, 40, 5))
            duration = 40
        self.add_section_header("EP 12", self.heading)
        previous = None
        for i,start in enumerate(starts):
            end = starts[i+1] if i+1<len(starts) else duration
            obj = self.frame_at(i)
            if self.heading != "训练面积" or i < 4:
                obj.add(Text("示例", font=SANS_FONT, font_size=19, color=INK).move_to((-6,2.72,0)))
            anim = FadeIn(obj) if previous is None else Transform(previous,obj)
            self.play(anim, run_time=min(1.35, (end-start)*.55))
            if previous is None:
                previous = obj
            if end > self.time:
                self.wait(end-self.time)
