"""A horizontal scan of the beta-one Swish gate in equation (6)."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Circle, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, LaggedStart,
    LEFT, Line, MathTex, Rectangle, RIGHT, Text, Transform, TransformFromCopy,
    UP, ValueTracker, VGroup, VMobject,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, INK, KEY_AMBER, MUTED, PAPER_BG, QUERY_BLUE,
    RULE_LINE, SERIF_FONT, VALUE_GREEN,
)


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def swish(z):
    return z * sigmoid(z)


class Scene03SwishScan(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_swish_scan")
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
        self.add_section_header("EP 14 / EQ. 6", "门值穿过零与一")
        badge = make_paper_badge("Shazeer, 2020").shift(LEFT * .2 + UP * .08)

        def math(tex, pos, color=INK, size=29):
            return MathTex(tex, color=color, font_size=size).move_to(pos)

        def p(x, y):
            return np.array([-3.35 + .81*x, .03 + .81*y, 0])

        def q(z, g):
            return np.array([3.31 + 1.06*z, -.66 + 1.13*g, 0])

        def segment(a, b, color=RULE_LINE, width=1.5):
            return Line(a, b, color=color, stroke_width=width)

        def frame(a, b):
            return Rectangle(width=b[0]-a[0], height=b[1]-a[1],
                             color=RULE_LINE, stroke_width=1.4).move_to((a+b)/2)

        def curve(fn, color, width, low=-2.5, high=2.5):
            points = [q(z, fn(z)) for z in np.linspace(low, high, 151)]
            return VMobject().set_points_as_corners(points).set_stroke(color, width)

        example = Text("示例", font=SERIF_FONT, font_size=23, color=MUTED).move_to((-5.85, 2.72, 0))
        scan_eq = math(r"z=x_1,\quad v=x_2", (-3.34, 2.72, 0))
        mode = math(r"\mathrm{GLU}", (1.28, 2.72, 0))
        formula = math(r"g=\sigma(z)", (4.07, 2.72, 0), QUERY_BLUE)
        left = VGroup(frame(p(-2.5,-2.5), p(2.5,2.5)),
                      segment(p(-2.5,0), p(2.5,0), MUTED),
                      segment(p(0,-2.5), p(0,2.5), MUTED),
                      math("x_1", p(2.82,0)), math("x_2", p(0,2.76)))
        for k in (-2,-1,1,2):
            left.add(segment(p(k,-2.5), p(k,2.5)), segment(p(-2.5,k), p(2.5,k)))
        route = DashedLine(p(-2.5,1), p(2.5,1), color=KEY_AMBER, dash_length=.09)
        arrows = VGroup(*(Arrow(p(0,0), dest, buff=0, color=color, stroke_width=4,
                                max_tip_length_to_length_ratio=.22)
                          for dest,color in [(p(1,0),QUERY_BLUE), (p(0,1),KEY_AMBER)]))
        right = VGroup(frame(q(-2.5,-.55), q(2.5,2.55)),
                       segment(q(-2.5,0),q(2.5,0),MUTED),
                       segment(q(0,-.55),q(0,2.55),MUTED),
                       DashedLine(q(-2.5,1),q(2.5,1),color=MUTED,stroke_width=1.5),
                       math("1",q(0,1)+LEFT*.15+UP*.16,size=22),
                       math("z",q(2.5,0)+RIGHT*.23))
        for k in (-2,2):
            right.add(math(str(k),q(k,0)+DOWN*.19,size=22))
        old = curve(sigmoid,MUTED,2.4)
        gate = old.copy().set_color(QUERY_BLUE)
        tracker = ValueTracker(2)
        point = Dot(p(2,1),radius=.085,color=INK).set_z_index(5)
        point.add_updater(lambda m: m.move_to(p(tracker.get_value(),1)))
        cursor = Dot(q(2,swish(2)),radius=.07,color=QUERY_BLUE).set_z_index(6)
        cursor.add_updater(lambda m: m.move_to(q(tracker.get_value(),swish(tracker.get_value()))))
        guide = DashedLine(q(2,-.55),q(2,2.55),color=QUERY_BLUE,
                           stroke_width=1.3,stroke_opacity=.5)
        guide.add_updater(lambda m: m.set_x(q(tracker.get_value(),0)[0]))
        ring = Circle(radius=.085, color=MUTED, stroke_width=2, fill_color=PAPER_BG,
                      fill_opacity=1).set_z_index(5)
        ring.add_updater(lambda m: m.move_to(q(tracker.get_value(),sigmoid(tracker.get_value()))))
        # Both measures start at the same zero and use the same units.
        def bar(y, value, color, label):
            origin = np.array([2.95,y,0])
            return VGroup(math(label,(1.69,y,0),color,26),
                          segment(origin,origin+RIGHT*2.75,RULE_LINE,2),
                          segment(origin+DOWN*.11,origin+UP*.11,MUTED),
                          segment(origin,origin+RIGHT*1.45*value,color,7))
        value_bar = bar(-1.66,1,KEY_AMBER,"v=1.00")
        begin(0)
        self.add(left,route,arrows,point,right,example,badge,mode,scan_eq,formula,value_bar)
        play(0,.56,Create(old))
        self.add(gate)
        play(0,.87,old.animate.set_stroke(opacity=.60),FadeIn(ring))

        begin(1)
        samples = VGroup(*(segment(q(k,0),q(k,sigmoid(k)),QUERY_BLUE,4) for k in (-2,0,2)))
        play(1,.20,FadeIn(samples))
        play(1,.84,Transform(gate,curve(swish,QUERY_BLUE,4)),
             Transform(formula,math(r"s(z)=\mathrm{Swish}_1(z)=z\sigma(z)",formula.get_center(),QUERY_BLUE)),
             Transform(mode,math(r"\mathrm{SwiGLU}",mode.get_center())),
             LaggedStart(*(Transform(obj,segment(q(k,0),q(k,swish(k)),QUERY_BLUE,4))
                           for obj,k in zip(samples,(-2,0,2))),lag_ratio=.38))
        play(1,1,FadeOut(samples),FadeIn(cursor),FadeIn(guide))
        begin(2)
        play(2,.84,tracker.animate.set_value(-2))

        begin(3)
        neg = segment(q(-2,0),q(-2,swish(-2)),ACCENT_RED,6)
        neg_label = math(r"s(-2)\approx-0.24",q(-1.12,-.37),ACCENT_RED,24)
        hatch = VGroup(*(segment(p(-2.23,y),p(-1.77,y+.46),ACCENT_RED,1.5)
                         for y in np.linspace(-2.5,2.04,18))).set_opacity(.55)
        play(3,.56,Create(neg),FadeIn(neg_label),Create(hatch))

        begin(4)
        play(4,.48,FadeOut(neg),FadeOut(neg_label),tracker.animate.set_value(0))
        labels = VGroup(math(r"\sigma(0)=0.50",q(-1,.72),MUTED,25),
                        math("s(0)=0",q(.72,-.28),QUERY_BLUE,25))
        play(4,.85,FadeIn(labels))
        begin(5)
        crossing = 1.278464542761
        tick = VGroup(segment(q(crossing,-.07),q(crossing,.07),INK),
                      math(r"\approx1.28",q(crossing,-.31),INK,21))
        play(5,.43,FadeOut(labels),tracker.animate.set_value(crossing))
        play(5,.64,FadeIn(tick))
        thick = curve(swish,QUERY_BLUE,6,crossing)
        play(5,.96,tracker.animate.set_value(1.5),Create(thick))
        begin(6)
        product = bar(-2.18,swish(2),VALUE_GREEN,r"h\approx1.76")
        memory = Circle(radius=.073,color=MUTED,stroke_width=2,fill_color=PAPER_BG,
                        fill_opacity=1).move_to((2.95+1.45*sigmoid(2),-2.18,0))
        old_label = math(r"\approx0.88",q(1.38,.65),MUTED,22)
        play(6,.42,tracker.animate.set_value(2),FadeOut(tick))
        play(6,.88,TransformFromCopy(value_bar,product),FadeIn(memory),FadeIn(old_label))

        begin(7)
        field = VGroup()
        for k in range(-10,11):
            z = k/4
            a,b = max(-2.5,z-.125), min(2.5,z+.125)
            val = swish(z)
            band = frame(p(a,-2.5),p(b,2.5)).set_stroke(width=0)
            band.set_fill(QUERY_BLUE if val>=0 else ACCENT_RED,
                          opacity=.55*abs(val)/(swish(2.5) if val>=0 else 1))
            field.add(band)
        field.set_z_index(-2)
        markers = VGroup()
        transfers = []
        for k,color in [(-2,ACCENT_RED),(0,MUTED),(2,QUERY_BLUE)]:
            marker = segment(p(k,-2.5),p(k,2.5),color,2)
            markers.add(marker)
            transfers.append(TransformFromCopy(segment(q(k,-.55),q(k,swish(k)),color,2),marker))
        play(7,.54,LaggedStart(*transfers,lag_ratio=.28),FadeIn(field))
        for obj in (point,cursor,ring,guide):
            obj.clear_updaters()
        play(7,.94,FadeOut(VGroup(right,gate,old,thick,mode,formula,value_bar,product,
                                  memory,old_label,cursor,guide,ring,arrows,route,markers)),
             Transform(scan_eq,math("s(x_1)=x_1\\sigma(x_1)",scan_eq.get_center(),QUERY_BLUE)))
        self.wait_until(scene_duration)
