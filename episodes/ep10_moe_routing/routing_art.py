"""Vector primitives and beat timing shared by the five Mixtral scenes."""
import json
from pathlib import Path

from manim import (
    Arrow, DashedLine, FadeIn, FadeOut, LEFT, Line, MathTex, Rectangle, RIGHT,
    SurroundingRectangle, Text, Transform, UP, VGroup,
)
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def point(x, y):
    return RIGHT * x + UP * y


def math(tex, color=INK, size=34):
    return MathTex(tex, color=color, font_size=size)


def label(s, color=INK, size=24):
    return Text(s, font=SANS_FONT, color=color, font_size=size)


def rect(w, h, color, opacity=.16):
    return Rectangle(width=w, height=h, color=color, stroke_width=1.4,
                     fill_color=color, fill_opacity=opacity)


def tile(tex, color=HEAD_PLUM, w=1.15, h=.65):
    return VGroup(rect(w, h, color), math(tex, color, 28))


def row(*items, gap=.22):
    return VGroup(*items).arrange(RIGHT, buff=gap)


def link(a, b, color=INK):
    return Arrow(a, b, buff=.05, color=color, stroke_width=2.3,
                 max_tip_length_to_length_ratio=.14)


def code_lines(color=QUERY_BLUE, all_rows=False):
    lines = VGroup()
    for i, s in enumerate(("self.experts = nn.ModuleList(experts)",
                           "self.gate = gate", "self.args = moe_args")):
        tone = color if all_rows or i == 1 else RULE_LINE
        mark = rect(.65, .36, tone, .35)
        line = Text(s, font="Consolas", color=INK, font_size=24)
        lines.add(row(mark, line, gap=.04))
    return lines.arrange(-UP, buff=.15, aligned_edge=LEFT)


def bank(active=(1, 2)):
    g = VGroup(tile("x", QUERY_BLUE).move_to(point(-4.4, 0)),
               tile("W_g", KEY_AMBER).move_to(point(-2.3, 0)),
               tile("y", VALUE_GREEN).move_to(point(4.4, 0)))
    g.add(link(g[0].get_right(), g[1].get_left()))
    for i in range(8):
        color = HEAD_PLUM if i in active else RULE_LINE
        box = tile("E_"+str(i), color, 1, .43).move_to(point(.9, (3.5-i)*.50))
        g.add(link(g[1].get_right(), box.get_left(), color), box)
        if i in active:
            g.add(link(box.get_right(), g[2].get_left(), VALUE_GREEN))
    return g


class RoutingScene(AcademicScene):
    def construct(self):
        directory = Path(__file__).parent
        path = directory / "output/audio/narration_timings.json"
        if path.exists():
            data = json.loads(path.read_text("utf-8-sig"))
            timing = next(s for s in data["scenes"] if s["scene_id"] == self.sid)
            starts = [b["start"] for b in timing["beats"]]
            duration = timing["scene_duration"]
        else:
            starts, duration = list(range(0, 40, 5)), 40
        self.add_section_header("EP 10 / MIXTRAL", self.title)
        previous = None
        for i, start in enumerate(starts):
            if start > self.time:
                self.wait(start - self.time)
            source, drawing, formula = self.frame(i)
            drawing.scale(min(1.35, 12.3/max(.01, drawing.width), 3.5/max(.01, drawing.height)))
            drawing.move_to(point(0, .25))
            foot = math(formula, size=34)
            foot.scale(min(1, 12/foot.width)).move_to(point(0, -2.18))
            group = VGroup(label(source, MUTED, 20).move_to(point(-4.45, 2.55)),
                           drawing, foot)
            end = starts[i+1] if i+1 < len(starts) else duration
            dt = min(.85, (end-start)*.55)
            if previous is None:
                self.play(FadeIn(group), run_time=dt)
            elif len(previous[1]) == len(group[1]):
                self.play(Transform(previous, group), run_time=dt)
                self.remove(previous)
                self.add(group)
            else:
                self.play(FadeOut(previous), FadeIn(group), run_time=dt)
            previous = group
        self.wait_until(duration)
