"""From binary visibility to one head's weighted read at the masked position."""
import json
from pathlib import Path

from manim import (
    Arrow, Circle, Create, CubicBezier, Dot, DOWN, FadeIn, FadeOut, LaggedStart,
    LEFT, Line, MathTex, Rectangle, RIGHT, Square, SurroundingRectangle, Text,
    Transform, TransformFromCopy, UP, VGroup, VMobject,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene02VisibilityMatrix(AcademicScene):
    def construct(self):
        episode = Path(__file__).parent
        audio_dir = episode / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_visibility_matrix")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        def label(word, color=INK, size=23):
            return Text(word, font=SANS_FONT, font_size=size, color=color)

        def box(w, h, color, fill=PAPER_BG, opacity=1):
            return Rectangle(width=w, height=h, color=color, stroke_width=2,
                             fill_color=fill, fill_opacity=opacity)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 16 / BERT", "现金怎样抵达空格")
        badge = make_paper_badge("Devlin et al., 2018").shift(LEFT * .24 + UP * .16)
        example = label("示例", MUTED, 19).move_to((5.86, 2.68, 0))

        sample = json.loads((episode / "paper_brief.json").read_text("utf-8"))["running_example"]
        weights = sample["attention_row"]
        slots = range(5)
        step = .72

        def cell(r, c):
            return RIGHT * (-4.65 + c * step) + UP * (1.54 - r * step)

        def chart_x(c):
            return .86 + 1.14 * c

        cards, indices, columns, rows = VGroup(), VGroup(), VGroup(), VGroup()
        cells, dots = VGroup(), VGroup()
        for c, word in enumerate(sample["tokens"]):
            color = QUERY_BLUE if c == 2 else KEY_AMBER if c == 4 else MUTED
            card = box(.98, .55, color, CARD_BG).move_to((chart_x(c), 1.70, 0))
            cards.add(VGroup(card, label("空格" if c == 2 else word, color).move_to(card)))
            index = MathTex(str(c+1), color=color, font_size=25).next_to(card, UP, buff=.08)
            indices.add(index)
            columns.add(index.copy().move_to(cell(0, c) + UP * .66))
            rows.add(index.copy().move_to(cell(c, 0) + LEFT * .67))
            cells.add(VGroup(*(Square(step, color=RULE_LINE, stroke_width=1.8,
                                      fill_color=CARD_BG, fill_opacity=1).move_to(cell(c, j))
                               for j in slots)))
            dots.add(VGroup(*(Circle(.078, color=MUTED, stroke_width=2).move_to(cell(c, j))
                              for j in slots)))

        begin(0)
        play(0, .35, FadeIn(cards), FadeIn(indices), FadeIn(example), FadeIn(badge))
        frames = VGroup(*(SurroundingRectangle(obj, color=QUERY_BLUE, buff=.075)
                          for obj in (rows[2], columns[2])))
        play(0, 1, TransformFromCopy(indices, columns), TransformFromCopy(indices, rows),
             Create(cells), FadeIn(dots), FadeIn(frames))

        row = box(3.60, step, QUERY_BLUE, QUERY_BLUE, .08).move_to(cell(2, 2))
        col = box(step, 3.60, KEY_AMBER, KEY_AMBER, .08).move_to(cell(2, 4))
        focus = VGroup(box(.68, .68, QUERY_BLUE, opacity=0),
                       box(.56, .56, KEY_AMBER, opacity=0)).move_to(cell(2, 4)).set_z_index(3)
        reader = label("读取", QUERY_BLUE, 18).next_to(frames[0], LEFT, buff=.14)
        source = label("来源", KEY_AMBER, 18).next_to(columns[4], UP, buff=.09)
        begin(1)
        play(1, .50, Create(row), FadeIn(reader))
        play(1, 1, Create(col), Create(focus), FadeIn(source))

        # Clip each diagonal hatch analytically to the interior of its cell.
        masks = VGroup()
        for r in slots:
            for c in range(r+1, 5):
                mask = VGroup(box(.69, .69, RULE_LINE, "#DEDAD1"))
                half = .335
                for offset in (-.50, -.25, 0, .25, .50):
                    lo, hi = max(-half, -half-offset), min(half, half-offset)
                    mask.add(Line((lo, lo+offset, 0), (hi, hi+offset, 0),
                                  color="#A39F96", stroke_width=1.5))
                masks.add(mask.move_to(cell(r, c)))
        mode = label("从左到右", MUTED).move_to((-3.21, -2.10, 0))
        begin(2)
        play(2, .88, LaggedStart(*(FadeIn(m, shift=RIGHT*.12) for m in masks),
                                 lag_ratio=.11), FadeIn(mode))

        trace = VMobject(color=QUERY_BLUE, stroke_width=3).set_points_as_corners([
            cell(2, 2), cell(2, 2)+DOWN*.18, cell(2, 4)+LEFT*.32+DOWN*.18])
        cursor = Dot(cell(2, 2), radius=.07, color=QUERY_BLUE).set_z_index(4)
        cross = VGroup(*(Line(-v, v, color=ACCENT_RED, stroke_width=4)
                         for v in ((UP+RIGHT)*.13, (UP+LEFT)*.13))).move_to(focus).set_z_index(4)
        begin(3)
        play(3, .70, Create(trace), cursor.animate.move_to(cell(2, 4)+LEFT*.32+DOWN*.18))
        play(3, 1, FadeOut(cursor), Create(cross))
        begin(4)
        play(4, .65, FadeOut(masks), FadeOut(cross), FadeOut(trace),
             Transform(mode, label("双向可见", QUERY_BLUE).move_to(mode)),
             Transform(dots[2], dots[2].copy().set_stroke(QUERY_BLUE, width=3.4)))

        bars, numbers = VGroup(), VGroup()
        for c, weight in enumerate(weights):
            h = weight * 3.05
            bar = box(.48, h, KEY_AMBER, "#CC914F").move_to((chart_x(c), -.75+h/2, 0))
            bars.add(bar)
            numbers.add(MathTex(f"{weight:.2f}"[1:], font_size=27, color=INK).next_to(bar, UP, buff=.10))
        feet = indices.copy().set_y(-.98)
        baseline = Line((.34, -.75, 0), (5.96, -.75, 0), color=MUTED, stroke_width=1.5)
        begin(5)
        play(5, .85, LaggedStart(*(TransformFromCopy(dots[2][c], bars[c]) for c in slots),
                                 lag_ratio=.13), FadeIn(numbers), Create(baseline),
             TransformFromCopy(indices, feet))

        values, flows = VGroup(), VGroup()
        output = box(.85, .48, HEAD_PLUM).move_to((3.14, -1.98, 0))
        output.add(MathTex("o_3", color=HEAD_PLUM, font_size=27).move_to(output))
        for c, w in enumerate(weights):
            value = box(.58, .36, VALUE_GREEN).move_to((chart_x(c), -1.37, 0))
            value.add(MathTex(f"v_{c+1}", color=VALUE_GREEN, font_size=22).move_to(value))
            values.add(value)
            a, b = value.get_bottom(), output.get_top() + (c-2)*.13*RIGHT
            flows.add(CubicBezier(a, a+.17*DOWN, b+.16*UP, b,
                                  color=VALUE_GREEN, stroke_width=1+8*w))
        equation = MathTex(r"o_3=\sum_j a_{3j}v_j", font_size=31, color=INK).move_to((-3.21,-2.16,0))
        begin(6)
        play(6, .4, FadeIn(values), FadeOut(mode))
        play(6, 1, Create(flows), FadeIn(output), FadeIn(equation))

        begin(7)
        play(7, .22, FadeOut(flows), FadeOut(VGroup(values, output, equation, bars, numbers,
                                                    feet, baseline, cards, indices)))
        matrix = VGroup(cells, dots, row, col, focus, rows, columns, frames, reader, source)
        layers, arrows = VGroup(), VGroup()
        for level in range(3):
            y = -.97 + level*1.28
            layer = box(2.8, 1.08, RULE_LINE, CARD_BG).move_to((-3.35,y,0))
            layers.add(layer)
            for side in (LEFT, RIGHT):
                anchor = layer.get_center() + side*1.40
                arrows.add(Arrow(anchor+side*.88, anchor, buff=.02, color=QUERY_BLUE,
                                 stroke_width=2, tip_length=.15))
        layers.set_z_index(-2)
        play(7, .60, matrix.animate.scale(.215).move_to(layers[-1]), FadeIn(layers), Create(arrows))
        strip = VGroup(*(box(.55,.55,QUERY_BLUE).add(Circle(.075,color=QUERY_BLUE))
                         for _ in slots)).arrange(RIGHT,buff=0).move_to((1.22,.26,0))
        target = box(1.14,.76,KEY_AMBER).move_to((4.96,.26,0))
        link = Arrow(strip.get_right(), target.get_left(), buff=.10, color=MUTED)
        play(7, 1, TransformFromCopy(VGroup(cells[2], dots[2]), strip), Create(link), Create(target))
        self.wait_until(scene_duration)
