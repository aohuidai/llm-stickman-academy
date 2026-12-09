"""Forward query-block scheduling, Figure 2 (left)."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, Dot, DOWN, FadeIn, FadeOut, LEFT, Line, MathTex,
    Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle, Text,
    Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene03QueryBlocks(AcademicScene):
    def construct(self):
        episode = Path(__file__).parent
        audio_dir = episode / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_query_blocks")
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
        self.add_section_header("EP 20 / FIG. 2", "按查询分派线程块")
        badge = make_paper_badge("Dao, 2023 · Fig. 2").shift(LEFT*.2 + UP*.24)
        example = json.loads((episode / "paper_brief.json").read_text("utf-8-sig"))["example"]
        ys = (.90, -.95)

        def math(value, size=30, color=INK):
            return MathTex(str(value), font_size=size, color=color)

        def label(value, x):
            return Text(value, font=SANS_FONT, font_size=23, color=MUTED).move_to((x, 2.45, 0))

        def rect(w, h, color, opacity=0):
            return Rectangle(width=w, height=h, color=color, stroke_width=1.6,
                             fill_color=color, fill_opacity=opacity)

        def matrix(values, color, w=.45, h=.36):
            rows = VGroup()
            for values_row in values:
                row = VGroup()
                for value in values_row:
                    cell = rect(w, h, color, .10)
                    row.add(VGroup(cell, math(value, 23).move_to(cell)))
                rows.add(row.arrange(RIGHT, buff=0))
            return rows.arrange(DOWN, buff=0)

        def arrow(x1, y1, x2, y2, color):
            return Arrow((x1, y1, 0), (x2, y2, 0), buff=0, color=color,
                         stroke_width=2.4, max_tip_length_to_length_ratio=.18)

        query = []
        for i, y in enumerate(ys):
            q = matrix(example["Q"][2*i:2*i+2], QUERY_BLUE, .62, .44)
            name = math(f"Q_{i+1}", 34, QUERY_BLUE)
            query.append(VGroup(name, q).arrange(RIGHT, buff=.25).move_to((-4.65, y, 0)))
        headings = VGroup(label("示例", -4.65), label("线程块", -.1), label("可调度块", 4.45))
        initial = VGroup(math(r"(m,\ell,A)", 32), math(r"(-\infty,0,\mathbf{0})", 32, MUTED))
        for item, y in zip(initial, ys):
            item.move_to((-.1, y, 0))
        connector = arrow(-3.4, ys[0], -1.25, ys[0], QUERY_BLUE)
        begin(0)
        play(0, .34, FadeIn(headings), FadeIn(query[0]), FadeIn(badge), Create(connector),
             FadeIn(initial[0]))
        play(0, .89, TransformFromCopy(query[0], query[1]), FadeIn(initial[1]))

        whole = rect(4.5, 3.35, MUTED).move_to((-.09, -.025, 0))
        condition = math("B=H=1", 28).move_to((-.1, 1.98, 0))
        tiles = []
        for j in range(2):
            for i, y in enumerate(ys):
                values = [r[2*j:2*j+2] for r in example["S"][2*i:2*i+2]]
                tiles.append(matrix(values, KEY_AMBER).move_to((-.95+1.72*j, y, 0)))
        def outline(obj):
            return SurroundingRectangle(obj, buff=.055, color=KEY_AMBER, stroke_width=3)
        window = outline(tiles[0])
        old_track = arrow(3.05, 0, 5.85, 0, MUTED)
        begin(1)
        play(1, .30, FadeOut(initial), FadeOut(connector), Create(whole), FadeIn(condition),
             FadeIn(VGroup(*tiles)), Create(old_track), Create(window))
        for n in (1, 2, 3):
            play(1, .30+.21*n, Transform(window, outline(tiles[n])))

        frames = [rect(4.5, 1.53, QUERY_BLUE, .025).move_to((-.09, y, 0)) for y in ys]
        rows = [math(s, 24, QUERY_BLUE).move_to((-1.73, y+.48, 0))
                for s, y in zip(("(1,2)", "(3,4)"), ys)]
        tracks = [arrow(-2.02, y-.54, 1.80, y-.54, QUERY_BLUE) for y in ys]
        begin(2)
        play(2, .72, ReplacementTransform(whole, frames[0]), TransformFromCopy(whole, frames[1]),
             FadeOut(window), FadeOut(VGroup(*tiles)), *(Create(t) for t in tracks),
             *(TransformFromCopy(q[0], r) for q, r in zip(query, rows)))

        def kv(j):
            return VGroup(math(f"K_{j}", 29, KEY_AMBER), math(f"V_{j}", 29, VALUE_GREEN)
                          ).arrange(RIGHT, buff=.18).move_to((-4.05, -.025, 0))
        band = kv(1)
        branches = VGroup(Line(band.get_right()+RIGHT*.09, (-2.58, -.025, 0), color=KEY_AMBER),
                          Dot((-2.58, -.025, 0), radius=.045, color=KEY_AMBER))
        branches.add(*(arrow(-2.58, -.025, frame.get_left()[0], y, KEY_AMBER)
                       for frame, y in zip(frames, ys)))
        def scores(i, j):
            tile = tiles[2*j+i].copy().scale(.84).move_to((-1.77+.80*j, ys[i]-.01, 0))
            return VGroup(tile, outline(tile))
        scores_now = [scores(i, 0) for i in range(2)]
        cursors = [Dot((-1.77, y-.54, 0), radius=.067, color=KEY_AMBER) for y in ys]
        begin(3)
        play(3, .38, FadeIn(band), Create(branches))
        play(3, .85, *(TransformFromCopy(band, s) for s in scores_now), *(FadeIn(c) for c in cursors))

        def state(i, j):
            step = example["block_steps_fp32"][j]
            columns = VGroup()
            for key, symbol, width, color in (("m", "m", .39, ACCENT_RED),
                                              ("ell", r"\ell", .66, VALUE_GREEN),
                                              ("A", "A", 1.36, HEAD_PLUM)):
                cells = VGroup(math(symbol, 22, color))
                for r in range(2*i, 2*i+2):
                    v = step[key][r]
                    if key == "A":
                        entry = f"({v[0]:.2f},{v[1]:.2f})"
                    else:
                        entry = f"{v:.0f}" if key == "m" else f"{v:.2f}"
                    box = rect(width, .30, RULE_LINE, .12)
                    digit = math(entry, 20, color if key == "m" and r == 2*i else INK)
                    cells.add(VGroup(box, digit.move_to(box)))
                columns.add(cells.arrange(DOWN, buff=.035))
            return columns.arrange(RIGHT, buff=.045).move_to((.77, ys[i]+.05, 0))
        states = [state(i, 0) for i in range(2)]
        begin(4)
        play(4, .78, *(TransformFromCopy(s, a) for s, a in zip(scores_now, states)))
        begin(5)
        play(5, .22, Transform(band, kv(2)))
        for i in range(2):
            play(5, .55+.35*i, Transform(scores_now[i], scores(i, 1)),
                 Transform(states[i], state(i, 1)), cursors[i].animate.shift(RIGHT*.80))

        def task_track(x, y, color):
            return VGroup(rect(1.48, .53, color, .07).move_to((x, y, 0)),
                          arrow(x-.50, y, x+.50, y, color))
        old = task_track(3.44, 0, MUTED)
        new = VGroup(*(task_track(5.42, y, QUERY_BLUE) for y in (.35, -.35)))
        counts = VGroup(math(1, 38, MUTED).move_to((3.44, 1.15, 0)),
                        math(2, 38, QUERY_BLUE).move_to((5.42, 1.15, 0)))
        begin(6)
        play(6, .72, ReplacementTransform(old_track, old), FadeIn(counts),
             *(TransformFromCopy(track, mini) for track, mini in zip(tracks, new)))
        formula = math(r"BH\;\longrightarrow\; BH\left\lceil N/B_r\right\rceil", 31)
        formula.scale_to_fit_width(3.50).move_to((4.45, .45, 0))
        numbers = math(r"1\times1\times\lceil4/2\rceil=2", 29, QUERY_BLUE).next_to(formula, DOWN, buff=.32)
        begin(7)
        play(7, .28, FadeOut(old), FadeOut(new), FadeOut(counts))
        play(7, .72, FadeIn(formula), TransformFromCopy(condition, numbers))
        self.wait_until(scene_duration)
