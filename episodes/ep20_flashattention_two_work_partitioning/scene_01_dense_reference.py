"""Four-row dense attention reference, followed by a partition of its scores."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Create, Dot, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, Line, MathTex,
    Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle, Transform,
    TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, VALUE_GREEN,
)


def tex(value, color=INK, size=32):
    return MathTex(str(value), color=color, font_size=size)


def table(values, x, y, color, width=.88, height=.72, blank=False):
    rows, cols = values.shape
    result = VGroup()
    for i in range(rows):
        row = VGroup()
        for j in range(cols):
            tile = Rectangle(width=width, height=height, stroke_width=1.2,
                             stroke_color=color, fill_color=color,
                             fill_opacity=.045 if blank else .12)
            cell = VGroup(tile)
            if not blank:
                cell.add(tex(int(values[i, j]), color))
            row.add(cell.move_to((x + (j-(cols-1)/2)*width,
                                  y + ((rows-1)/2-i)*height, 0)))
        result.add(row)
    return result


def outline(obj, color):
    return SurroundingRectangle(obj, buff=.025, color=color, stroke_width=3)


class Scene01DenseReference(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_dense_reference")
        beats = scene["beats"]
        scene_duration = scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction*(beat["end"]-beat["start"]), *animations)

        example = json.loads((Path(__file__).with_name("paper_brief.json")).read_text("utf-8-sig"))["example"]
        q, k, v = (np.array(example[key], dtype=float) for key in ("Q", "K", "V"))
        s = q @ k.T
        shifted = s - s.max(axis=1, keepdims=True)
        u = np.exp(shifted)
        p = u / u.sum(axis=1, keepdims=True)
        o = p @ v

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 20 / 01", "注意力矩阵")
        badge = make_paper_badge("Dao, 2023 · §2.2").shift(LEFT*.25 + UP*.24)
        tag = make_token_pill("示例", accent=MUTED, font_size=20).move_to((5.9, 2.49, 0))
        self.add(tag, badge)

        x_left, x_right = -4.48, 4.48
        query = table(q, x_left, -.47, QUERY_BLUE)
        keys_t = table(k.T, 0, 1.72, KEY_AMBER, height=.44)
        empty = table(s, 0, -.47, MUTED, blank=True)
        qname = tex("Q", QUERY_BLUE).next_to(query, UP)
        ktname = tex(r"K^\top", KEY_AMBER).next_to(keys_t, LEFT)
        title = tex(r"S=QK^\top").move_to((0, 2.53, 0))
        begin(0)
        play(0, .40, LaggedStart(*map(FadeIn, query), lag_ratio=.16), FadeIn(qname),
             FadeIn(keys_t), FadeIn(ktname))
        play(0, .85, LaggedStart(*map(FadeIn, empty), lag_ratio=.13), FadeIn(title))

        keys = table(k, 0, -.47, KEY_AMBER)
        values = table(v, x_right, -.47, VALUE_GREEN)
        names = [tex(rf"{name}\in\mathbb{{R}}^{{4\times2}}", col).move_to((x, 1.72, 0))
                 for name, col, x in (("Q", QUERY_BLUE, x_left), ("K", KEY_AMBER, 0),
                                      ("V", VALUE_GREEN, x_right))]
        indices = VGroup(*(tex(i+1, MUTED, 23).next_to(row, LEFT) for i, row in enumerate(query)))
        begin(1)
        play(1, .25, FadeOut(empty), FadeOut(title), FadeOut(ktname))
        play(1, .78, Transform(qname, names[0]), FadeIn(indices), FadeIn(names[1]),
             LaggedStart(*(ReplacementTransform(keys_t[j][i], keys[i][j])
                           for i in range(4) for j in range(2)), lag_ratio=.04),
             FadeIn(values), FadeIn(names[2]))

        score = table(s, 0, -.47, QUERY_BLUE)
        for (i, j), value in np.ndenumerate(s):
            score[i][j][0].set_fill(QUERY_BLUE, .06+.36*(value-s.min())/np.ptp(s))
            score[i][j][1].set_color(INK)
        active = tex(r"q_1=(1,0)", QUERY_BLUE).move_to((x_left, 2.52, 0))
        key_title = tex("K", KEY_AMBER).move_to((x_left, 1.56, 0))
        title = tex(r"S_{ij}=q_i k_j^\top").move_to((0, 1.68, 0))
        begin(2)
        play(2, .17, TransformFromCopy(query[0], active), FadeOut(query), FadeOut(qname),
             FadeOut(indices), FadeOut(values), FadeOut(names[2]))
        play(2, .37, keys.animate.set_x(x_left), ReplacementTransform(names[1], key_title),
             FadeIn(title))
        cursor = outline(keys[0], QUERY_BLUE)
        for j in range(4):
            play(2, .50+.16*j, Transform(cursor, outline(keys[j], QUERY_BLUE)) if j else Create(cursor),
                 TransformFromCopy(keys[j], score[0][j]))

        begin(3)
        play(3, .17, Transform(cursor, outline(score[0], QUERY_BLUE)))
        for i in range(1, 4):
            pair = ",".join(str(int(n)) for n in q[i])
            play(3, .18+.26*i, Transform(cursor, outline(score[i], QUERY_BLUE)),
                 Transform(active, tex(rf"q_{i+1}=({pair})", QUERY_BLUE).move_to(active)),
                 LaggedStart(*map(FadeIn, score[i]), lag_ratio=.14))

        def bars(data):
            chart = VGroup()
            for i, row in enumerate(data):
                band = VGroup()
                for j, value in enumerate(row):
                    base = score[i][j].get_bottom() + UP*.04
                    bar = Rectangle(width=.62, height=.64*value, stroke_width=0,
                                    fill_color=VALUE_GREEN, fill_opacity=.85)
                    band.add(VGroup(Line(base+LEFT*.39, base+RIGHT*.39, color=RULE_LINE,
                                         stroke_width=2), bar.move_to(base, aligned_edge=DOWN)))
                chart.add(band)
            return chart

        original_scores = score.copy()
        begin(4)
        centered = table(shifted, 0, -.47, MUTED)
        for i, j in zip(*np.where(shifted == 0)):
            centered[i][j][1].set_color(ACCENT_RED)
        play(4, .30, FadeOut(cursor), FadeOut(active), ReplacementTransform(score, centered),
             Transform(title, tex(r"z_{ij}=S_{ij}-\max_j S_{ij}").move_to(title)))
        exp_chart, prob_chart = bars(u), bars(p)
        play(4, .58, ReplacementTransform(centered, exp_chart),
             Transform(title, tex(r"u_{ij}=e^{z_{ij}}").move_to(title)))
        play(4, .96, ReplacementTransform(exp_chart, prob_chart),
             Transform(title, tex(r"P_{ij}=u_{ij}/\sum_k u_{ik}").move_to(title)))

        outputs = VGroup(*(tex(rf"({a:.2f},\,{b:.2f})", HEAD_PLUM).move_to((x_right, row.get_y(), 0))
                           for (a, b), row in zip(o, keys)))
        out_title = tex("O=PV", HEAD_PLUM).move_to((x_right, 1.63, 0))
        values.set_x(x_left)
        path = VGroup()
        point = np.array([3.38, -.85, 0])
        begin(5)
        play(5, .18, ReplacementTransform(keys, values),
             Transform(key_title, tex("V", VALUE_GREEN).move_to(key_title)), FadeIn(out_title))
        for j in range(4):
            end = point + 1.47*np.append(p[0,j]*v[j], 0)
            segment = Line(point, end, color=HEAD_PLUM, stroke_width=4)
            node = Dot(end, radius=.035, color=HEAD_PLUM)
            path.add(segment, node)
            focus = outline(values[j], VALUE_GREEN)
            mark = outline(prob_chart[0][j], VALUE_GREEN)
            if j == 0:
                vbox, pbox = focus, mark
                highlights = (Create(vbox), Create(pbox))
            else:
                highlights = (Transform(vbox, focus), Transform(pbox, mark))
            play(5, .33+.15*j, *highlights, Create(segment), FadeIn(node))
            point = end
        endpoint = outputs[0].copy().move_to((x_right, -.85-0.45, 0))
        play(5, .98, TransformFromCopy(node, endpoint))

        begin(6)
        play(6, .20, FadeOut(path), ReplacementTransform(endpoint, outputs[0]),
             FadeOut(vbox), Transform(pbox, outline(prob_chart[0], VALUE_GREEN)))
        for i in range(1, 4):
            play(6, .20+i*.20, Transform(pbox, outline(prob_chart[i], VALUE_GREEN)),
                 TransformFromCopy(prob_chart[i], outputs[i]))
        frame = SurroundingRectangle(outputs, color=HEAD_PLUM, buff=.25, stroke_width=1.6)
        play(6, .99, Create(frame), FadeOut(pbox))
        reference = VGroup(out_title, frame, outputs)

        begin(7)
        play(7, .47, ReplacementTransform(prob_chart, original_scores), FadeOut(key_title), FadeOut(values),
             Transform(title, tex(r"S=QK^\top").move_to(title)),
             reference.animate.scale(.76).move_to((x_right, .70, 0)))

        dividers = VGroup(Line(original_scores.get_left(), original_scores.get_right()),
                          Line(original_scores.get_top(), original_scores.get_bottom())).set_stroke(INK, 4)
        play(7, .90, Create(dividers[0]), Create(dividers[1]))
        self.wait_until(scene_duration)


