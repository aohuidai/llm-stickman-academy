"""Two independent attention heads read the same three prefix positions."""
import json
from pathlib import Path

from manim import (
    Arrow, Brace, Create, DashedVMobject, Dot, DOWN, FadeIn, FadeOut,
    GrowArrow, LaggedStart, LEFT, Line, MathTex, PI, Rectangle, RIGHT,
    Rotate, Text, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene02MultiHead(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_multi_head")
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

        def math(tex, x, y, color=INK, size=32):
            return MathTex(tex, color=color, font_size=size).move_to((x, y, 0))

        def arrow(x, y, end_x, end_y, color):
            return Arrow((x, y, 0), (end_x, end_y, 0), buff=0, color=color,
                         stroke_width=3, max_tip_length_to_length_ratio=.25, tip_length=.15)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 31 / MHA", "展开头轴")
        badge = make_paper_badge("Shazeer, 2019  ·  §2.4").shift(LEFT*.22 + UP*.12)
        example = Text("示例", font=SANS_FONT, font_size=21, color=MUTED)
        tokens = VGroup(example, *(make_token_pill(w) for w in ("Fast", "Transformer", "Decoding")),
                        DashedVMobject(Rectangle(width=.86, height=.49, color=MUTED,
                                                 stroke_width=1.4), num_dashes=18))
        tokens.arrange(RIGHT, buff=.23).move_to((-6.22, 2.58, 0), aligned_edge=LEFT)
        self.add(tokens, badge)

        ys = (1.10, -.82)
        frames, branches, queries, coordinates = [], [], [], []
        tables, marks, dots, reads, outputs = [], [], [], [], []
        for i, y in enumerate(ys, 1):
            frame = Rectangle(width=11.30, height=1.44, stroke_width=1.6,
                              color=HEAD_PLUM).move_to((.52, y, 0))
            frames.append(frame if i == 1 else DashedVMobject(frame, num_dashes=75))
            branches.append(arrow(-5.82, .14, -5.19, y, QUERY_BLUE))
            queries.append(arrow(-4.87, y-.19, -4.39, y-.19, QUERY_BLUE))
            coordinates.append(math(rf"q_{i}=" + ("(1,0)" if i == 1 else "(0,1)"),
                                    -3.95, y+.40, QUERY_BLUE, 28))
            pair, ticks = VGroup(), VGroup()
            for letter, col, color in (("K", -1.60, KEY_AMBER), ("V", 1.05, VALUE_GREEN)):
                title = math(rf"P_{{{letter.lower()},{i}}}\to {letter}_{i}", col, y+.43, color, 26)
                rows = VGroup()
                for j in range(3):
                    cy = y+.14-.29*j
                    row = VGroup(*(Rectangle(width=.59, height=.25, stroke_color=color,
                                      stroke_width=1.3, fill_color=color, fill_opacity=.13)
                                   for _ in range(2))).arrange(RIGHT, buff=.035).move_to((col, cy, 0))
                    rows.add(row)
                    ticks.add(Line((col+.69, cy, 0), (col+.87, cy, 0), color=color, stroke_width=4))
                pair.add(VGroup(title, rows))
            tables.append(pair)
            marks.append(ticks)
            nodes = VGroup(*(Dot((2.62, y+.14-.29*j, 0), radius=.066, color=QUERY_BLUE)
                             for j in range(3)))
            dots.append(nodes)
            reads.append(VGroup(*(Line(row.get_right(), node.get_left(), color=VALUE_GREEN,
                                       stroke_width=2) for row, node in zip(pair[1][1], nodes)),
                                *(Line(node.get_right(), (4.31, y-.15, 0), color=VALUE_GREEN,
                                       stroke_width=2) for node in nodes)))
            outputs.append(math(rf"o_{i}", 4.68, y-.15, VALUE_GREEN, 39))

        x = math("x", -6.04, .14, INK, 44)
        begin(0)
        # Carry the single read path into the first track, then fork at x.
        origin = VGroup(queries[0], tables[0], reads[0], dots[0], outputs[0])
        origin.save_state()
        origin.scale(1.09).shift(DOWN*.85)
        self.add(origin, x)
        play(0, .48, origin.animate.restore(), Create(frames[0]), GrowArrow(branches[0]))
        play(0, 1, TransformFromCopy(frames[0], frames[1]), GrowArrow(branches[1]),
             TransformFromCopy(queries[0], queries[1]), FadeOut(tables[0]), FadeOut(reads[0]),
             FadeOut(dots[0]), FadeOut(outputs[0]))
        begin(1)
        play(1, .94, Rotate(queries[1], PI/2, about_point=queries[1].get_start()),
             *(FadeIn(c) for c in coordinates))
        begin(2)
        play(2, 1, LaggedStart(*(FadeIn(table, shift=RIGHT*.12) for pair in tables
                                 for table in pair), lag_ratio=.30))

        def pointer(i, j):
            row = tables[i][0][1][j]
            return arrow(-3.05, row.get_y(), row.get_left()[0]-.04, row.get_y(), QUERY_BLUE)

        begin(3)
        scan = pointer(0, 0)
        for j in range(3):
            play(3, (j+1)/3, GrowArrow(scan) if j == 0 else Transform(scan, pointer(0, j)),
                 tables[0][0][1][j].animate.set_stroke(width=2.8), FadeIn(dots[0][j]),
                 Create(marks[0][j]))
        begin(4)
        def weights(i):
            return math(rf"a_{i}=\operatorname{{softmax}}(q_{i}K_{i}^T)", 4.13, ys[i]+.43, INK, 26)

        labels = [weights(i) for i in range(2)]
        play(4, .48, FadeOut(scan), FadeIn(labels[0]), dots[0].animate.set_color(VALUE_GREEN),
             *(Create(edge) for edge in reads[0][:3]), *(Create(tick) for tick in marks[0][3:]))
        play(4, 1, *(Create(edge) for edge in reads[0][3:]), FadeIn(outputs[0]))
        begin(5)
        top_read = VGroup(reads[0], dots[0], outputs[0], labels[0])
        lower_scan = pointer(1, 0)
        for j in range(3):
            extra = [top_read.animate.set_opacity(.40)] if j == 0 else []
            play(5, .18*(j+1), GrowArrow(lower_scan) if j == 0 else Transform(lower_scan, pointer(1, j)),
                 Create(marks[1][j]), FadeIn(dots[1][j]), *extra)
        play(5, 1, FadeOut(lower_scan), FadeIn(labels[1]), FadeIn(outputs[1]),
             dots[1].animate.set_color(VALUE_GREEN), Create(reads[1]),
             LaggedStart(*(Create(t) for t in marks[1][3:]), lag_ratio=.5))
        begin(6)
        cells = VGroup()
        for i, ticks in enumerate(marks):
            lane = VGroup()
            for j, tick in enumerate(ticks):
                tick.save_state()
                color = KEY_AMBER if j < 3 else VALUE_GREEN
                cell = Rectangle(width=1.05, height=.52, color=color, stroke_width=2,
                                 fill_color=color, fill_opacity=.24)
                lane.add(cell.move_to((-2.03+1.29*j, ys[i], 0)))
            cells.add(lane)
        lower_read = VGroup(reads[1], dots[1], outputs[1], labels[1])
        play(6, .62, FadeOut(top_read), FadeOut(lower_read), *(FadeOut(pair) for pair in tables),
             *(Transform(tick, cell) for ticks, lane in zip(marks, cells) for tick, cell in zip(ticks, lane)))
        brace = Brace(cells[1], DOWN, color=MUTED, buff=.50)
        count = MathTex(r"2\times 2\times 3=12", font_size=38, color=INK).next_to(brace, DOWN, buff=.12)
        play(6, 1, Create(brace), FadeIn(count))
        begin(7)
        indices = VGroup(*(math(str(j+1), -2.53, y+.14-.29*j, MUTED, 22)
                           for y in ys for j in range(3)))
        separator = Line((-5.10, .14, 0), (6.17, .14, 0), color=HEAD_PLUM, stroke_width=1)
        play(7, .67, *(tick.animate.restore() for ticks in marks for tick in ticks),
             *(FadeIn(pair) for pair in tables), FadeOut(brace), FadeOut(count))
        play(7, 1, FadeIn(indices), Create(separator))
        self.wait_until(scene_duration)
