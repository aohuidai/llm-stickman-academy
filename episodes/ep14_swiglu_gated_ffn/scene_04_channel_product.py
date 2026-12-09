"""同一采样位置的双路乘积与行向量输出投影。"""
import json
from pathlib import Path

import numpy as np
from manim import (
    Circle, Create, Dot, DOWN, FadeIn, FadeOut, LEFT, Line, ManimColor,
    MathTex, Matrix, Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle,
    Transform, TransformFromCopy, UP, VGroup, VMobject, interpolate_color, there_and_back,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, VALUE_GREEN,
)


CENTERS = (-4.3, 0, 4.3)
COLORS = (QUERY_BLUE, KEY_AMBER, VALUE_GREEN)
SAMPLES = np.linspace(-2.5, 2.5, 21)


def point(panel, x, y):
    return np.array([CENTERS[panel] + .66*x, .60 + .66*y, 0])


def label(tex, x, y, color=INK, size=32):
    return MathTex(tex, font_size=size, color=color).move_to((x, y, 0))


def heatmap(panel, values):
    lo, hi = values.min(), values.max()
    # Batch disjoint cells sharing a shade into a single native vector path.
    patches = {}
    hatches = VMobject().set_stroke(ACCENT_RED, .85, .65)
    for (i, j), value in np.ndenumerate(values):
        x, y = SAMPLES[j], SAMPLES[i]
        a = point(panel, max(-2.5, x-.125), max(-2.5, y-.125))
        b = point(panel, min(2.5, x+.125), min(2.5, y+.125))
        color = ACCENT_RED if value < 0 else COLORS[panel]
        strength = abs(value / (lo if value < 0 else hi))
        fill = interpolate_color(ManimColor(PAPER_BG), ManimColor(color), .78*strength)
        key = fill.to_hex()
        if key not in patches:
            patches[key] = VMobject().set_fill(fill, 1).set_stroke(fill, .30)
        path = patches[key]
        path.start_new_path(a)
        path.add_points_as_corners([[b[0], a[1], 0], b, [a[0], b[1], 0], a])
        if value < 0:
            inset = .12*(b-a)
            hatches.start_new_path(a+inset)
            hatches.add_line_to(b-inset)
    return VGroup(*patches.values(), hatches)


class Scene04ChannelProduct(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_channel_product")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            b = beats[i]
            self.play_timed(b["start"] + fraction*(b["end"]-b["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 14 / 04", "从一格乘积到输出向量")
        badge = make_paper_badge("示例 · Shazeer, 2020").shift(LEFT*.22 + UP*.10)
        coord = label("x=(2,1)", -5.43, 2.80, size=29)
        self.add(badge, coord)

        x, y = np.meshgrid(SAMPLES, SAMPLES)
        fields = []
        for gate_input, value in ((x, y), (-y, x)):
            gate = gate_input / (1 + np.exp(-gate_input))
            fields.append((gate, value, gate*value))
        marked = (14, 18)  # row for x_2=1 and column for x_1=2
        h = np.array([channel[2][marked] for channel in fields])
        output = h @ np.array([[1, 1], [1, -1]])
        titles = [(r"s(x_1)", "x_2", r"s(x_1)\,x_2"),
                  (r"s(-x_2)", "x_1", r"s(-x_2)\,x_1")]

        maps, names, frames, legends, rings = [], [], [], [], []
        for k, cx in enumerate(CENTERS):
            values = fields[0][k]
            maps.append(heatmap(k, values))
            names.append(label(titles[0][k], cx, 2.52, COLORS[k]))
            frames.append(Rectangle(width=3.30, height=3.30, color=MUTED,
                                    stroke_width=1.2).move_to(point(k, 0, 0)).set_z_index(2))
            ring = VGroup(*(Circle(radius=r, color=c, stroke_width=w)
                            for r, c, w in ((.126, INK, 2.8), (.088, PAPER_BG, 2.8))))
            rings.append(ring.move_to(point(k, 2, 1)).set_z_index(5))
            swatches = VGroup()
            for v in np.linspace(-1, 1, 17):
                tint = ACCENT_RED if v < 0 else COLORS[k]
                fill = interpolate_color(ManimColor(PAPER_BG), ManimColor(tint), .78*abs(v))
                swatches.add(Rectangle(width=.074, height=.09, stroke_width=0,
                                       fill_color=fill, fill_opacity=1))
            swatches.arrange(RIGHT, buff=0).move_to((cx, -1.31, 0))
            legends.append(VGroup(label(f"{values.min():.2f}", cx-1.13, -1.31, MUTED, 24),
                                  swatches, label(f"{values.max():.2f}", cx+1.13, -1.31, MUTED, 24)))

        begin(0)
        field = maps[0].copy().scale(.81/.66).move_to((-3.35, .03, 0))
        self.add(field)
        play(0, .80, ReplacementTransform(field, maps[0]), FadeIn(frames[0]),
             FadeIn(names[0]), FadeIn(rings[0]), FadeIn(legends[0]))
        begin(1)
        play(1, .54, TransformFromCopy(frames[0], frames[1]), TransformFromCopy(rings[0], rings[1]),
             FadeIn(maps[1]), FadeIn(names[1]), FadeIn(legends[1]))
        v = label("v_1=1.00", .72, .90, size=26)
        v.add_background_rectangle(color=PAPER_BG, opacity=.95, buff=.04)
        play(1, .84, FadeIn(v))

        def tile(k):
            return Rectangle(width=.165, height=.165, color=INK, stroke_width=1.4,
                             fill_color=COLORS[k], fill_opacity=.9).move_to(point(k, 2, 1))

        begin(2)
        play(2, .28, FadeOut(v), Create(frames[2]), FadeIn(names[2]))
        copies = [tile(0), tile(1)]
        play(2, .64, *(block.animate.move_to(point(2, 2, 1)) for block in copies))
        play(2, .95, FadeOut(VGroup(*copies)), FadeIn(maps[2]), FadeIn(legends[2]), FadeIn(rings[2]))

        begin(3)
        axes = VGroup(Line(point(2,-2.5,0), point(2,2.5,0)),
                      Line(point(2,0,-2.5), point(2,0,2.5))).set_stroke(INK, 1.8)
        play(3, .23, Create(axes))
        signs = VGroup()
        for sx, sy, sign in ((-1.5,1,"-"), (1.4,1.65,"+"), (1.5,-1.3,"-"), (-1.5,-1.3,"+")):
            pos = point(2, sx, sy)
            signs.add(label(sign, *pos[:2], size=32).add_background_rectangle(
                color=PAPER_BG, opacity=.92, buff=.035))
        tracer = Dot(point(2, 2, 1), radius=.052, color=INK).set_z_index(6)
        self.add(tracer)
        play(3, .60, tracer.animate.move_to(point(2,-1,1)), FadeIn(signs[:2]))
        tracer.move_to(point(2,2,1))
        play(3, .94, tracer.animate.move_to(point(2,2,-1)), FadeIn(signs[2:]))
        begin(4)
        play(4, .36, FadeOut(signs), FadeOut(axes), FadeOut(tracer),
             *(r.animate(rate_func=there_and_back).scale(1.55) for r in rings))
        first = label(rf"h_1\approx {h[0]:.2f}", -2.15, -1.88, VALUE_GREEN)
        play(4, .80, TransformFromCopy(tile(2), first))

        begin(5)
        readings = []
        for k, values in enumerate(fields[1]):
            new_map = heatmap(k, values)
            symbol = [r"g_2\approx", "v_2=", r"h_2\approx"][k]
            reading = label(symbol+f"{values[marked]:.2f}", CENTERS[k], -1.87,
                            ACCENT_RED if values[marked]<0 else KEY_AMBER, 30)
            if k == 0:
                reading.set_x(-4.65)
            readings.append(reading)
            play(5, (k+1)*.31, FadeOut(maps[k]), FadeIn(new_map),
                 Transform(names[k], label(titles[1][k], CENTERS[k], 2.52, COLORS[k])),
                 FadeIn(reading))
            maps[k] = new_map

        begin(6)
        plots = VGroup(*maps, *names, *frames, *legends, *rings, *readings[:2])
        row = label(rf"h\approx\left[{h[0]:.2f}\quad {h[1]:.2f}\right]", -3.25, .65, VALUE_GREEN, 40)
        play(6, .33, FadeOut(plots, scale=.90), ReplacementTransform(VGroup(first, readings[2]), row))
        matrix = Matrix([[1,1],[1,-1]], element_to_mobject=MathTex,
                        h_buff=.90, v_buff=.65).scale(.77).set_color(INK).move_to((.9,.65,0))
        w = label("W_2=", -.67,.65, HEAD_PLUM, 38)
        cols = matrix.get_columns()
        box = SurroundingRectangle(cols[0], buff=.09, color=HEAD_PLUM, stroke_width=2)
        # Route the first column's connectors outside the matrix body.
        def connectors(column):
            paths = VGroup()
            for j, entry in enumerate(column):
                direction = UP if j == 0 else DOWN
                start = entry.get_center()+direction*.27
                elbow = start+direction*.40
                paths.add(VMobject().set_points_as_corners(
                    [start, elbow, [2.20, elbow[1], 0], [3.43,.65,0]]
                ).set_stroke(HEAD_PLUM, 1.4))
            return paths
        links = connectors(cols[0])
        result = label(rf"y_1\approx {output[0]:.2f}", 4.55,.65,HEAD_PLUM,38)
        equation = label(rf"y_1=h_1+h_2\approx {output[0]:.2f}", 0,-1.85,HEAD_PLUM,39)
        play(6, .60, FadeIn(matrix), FadeIn(w), Create(box))
        play(6, .96, Create(links), FadeIn(result), FadeIn(equation))

        begin(7)
        play(7, .43, Transform(box, SurroundingRectangle(cols[1], buff=.09, color=HEAD_PLUM, stroke_width=2)),
             Transform(links, connectors(cols[1])),
             Transform(result, label(rf"y_2\approx {output[1]:.2f}", 4.55,.65,HEAD_PLUM,38)),
             Transform(equation, label(rf"y_2=h_1-h_2\approx {output[1]:.2f}", 0,-1.85,HEAD_PLUM,39)))
        weights = VGroup()
        for symbol, color in zip(("W","V","W_2"), (*COLORS[:2], HEAD_PLUM)):
            outline = Rectangle(width=.82,height=.63,color=color,stroke_width=1.8)
            weights.add(VGroup(outline, label(symbol,0,0,color,28)))
        weights.arrange(RIGHT,buff=.22).set_y(.65)
        input_row = label(r"x=\left[2\quad 1\right]", -4.35,.65, INK,39)
        out_row = label(rf"y\approx\left[{output[0]:.2f}\quad {output[1]:.2f}\right]",4.20,.65,HEAD_PLUM,39)
        sizes = VGroup(*(label(r"1\times 2", item.get_x(), -.12, MUTED, 26)
                         for item in (input_row,out_row)))
        play(7, .93, FadeOut(links), FadeOut(row), ReplacementTransform(coord,input_row),
             ReplacementTransform(VGroup(matrix,w,box),weights), ReplacementTransform(result,out_row),
             FadeIn(sizes))
        self.wait_until(scene_duration)
