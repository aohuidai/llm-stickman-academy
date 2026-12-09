"""Coordinate-wise checkpoint pooling and continued pre-training (GQA, §2)."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, CurvedArrow, DOWN, Dot, FadeIn, FadeOut, LaggedStart,
    LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT,
    SurroundingRectangle, Text, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    QUERY_BLUE, SANS_FONT, VALUE_GREEN,
)


class Scene04PoolCheckpoint(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_pool_checkpoint")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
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
        self.add_section_header("EP 19 / 04", "转换权重")
        badge = make_paper_badge("Ainslie et al., 2023 · §2").shift(.17*LEFT + .08*UP)

        def label(s, size=22, color=INK):
            return Text(s, font=SANS_FONT, font_size=size, color=color)

        def math(s, color=INK, size=27):
            return MathTex(s, color=color, font_size=size)

        def column(values, color):
            cells = VGroup()
            for value in values:
                box = Rectangle(width=.67, height=.34, stroke_color=color, stroke_width=1.2,
                                fill_color=color, fill_opacity=.10)
                cells.add(VGroup(box, math(str(value), color).move_to(box)))
            return cells.arrange(DOWN, buff=.02)

        bases = (((1, 0, -1), (2, 4, 6)), ((0, 1, 0), (1, 3, 5)))
        colors = (KEY_AMBER, VALUE_GREEN)

        def sources(g, kind):
            cols = VGroup(*(column([v+d for v in bases[g][kind]], colors[kind])
                            for d in (-3, -1, 1, 3))).arrange(RIGHT, buff=.22)
            return cols.move_to((-4, 1.55-2*kind, 0))

        def group_tag(g):
            return math(rf"g={g}", HEAD_PLUM, 25)

        keys, values = sources(0, 0), sources(0, 1)
        mini = sources(1, 0).scale(.42).move_to((4.98, 1.55, 0))
        mini_tag = group_tag(1).next_to(mini, UP)
        left_tag = group_tag(0).move_to((-4, 2.76, 0))
        titles = VGroup(*(math(rf"W_{{{name},h}}", col, 28).next_to(src, UP, buff=.09)
                          for name, col, src in zip("KV", colors, (keys, values))))
        means = VGroup(*(column(base, col).move_to((2.25, 1.55-2*k, 0))
                         for k, (base, col) in enumerate(zip(bases[0], colors))))
        mean_titles = VGroup(*(math(rf"W'_{{{name},0}}", col).next_to(m, UP, buff=.11)
                               for name, col, m in zip("KV", colors, means)))
        begin(0)
        self.add(badge, left_tag)
        play(0, .85, FadeIn(titles[0]), LaggedStart(*(FadeIn(c) for c in keys), lag_ratio=.22),
             FadeIn(mini), FadeIn(mini_tag))

        begin(1)
        equation = None
        for r in range(3):
            row = VGroup(*(c[r] for c in keys))
            focus = SurroundingRectangle(row, buff=.035, color=KEY_AMBER, stroke_width=2.5)
            y = means[0][r].get_y()
            wires = VGroup(*(Line((-1.9, y+.13*(j-1.5), 0), (1.7, y, 0),
                                  color=KEY_AMBER, stroke_width=1.5) for j in range(4)))
            entries = [bases[0][0][r]+d for d in (-3, -1, 1, 3)]
            expr = "".join(f"{v:+d}" if j else str(v) for j, v in enumerate(entries))
            eq = math(rf"\frac{{{expr}}}{{4}}={bases[0][0][r]}", KEY_AMBER, 27).move_to((-.1, 2.55, 0))
            play(1, (r+.40)/3, Create(focus), Create(wires),
                 FadeIn(eq) if equation is None else ReplacementTransform(equation, eq))
            play(1, (r+.95)/3, TransformFromCopy(row, means[0][r]), FadeOut(wires), FadeOut(focus))
            equation = eq
        self.add(mean_titles[0])
        begin(2)
        play(2, .40, FadeIn(titles[1]), FadeIn(values), FadeOut(equation))
        pool = math(r"W'_{V,0}=\frac{1}{4}\sum_{h=0}^{3} W_{V,h}", VALUE_GREEN, 30).move_to((-.18, .15, 0))
        play(2, .94, FadeIn(pool), TransformFromCopy(values, means[1]), FadeIn(mean_titles[1]))

        begin(3)
        words = VGroup(*(label(w) for w in ("The", "cat", "sat"))).arrange(RIGHT, buff=.91)
        words.move_to((-4.05, 1.45, 0))
        rows = VGroup(*(math(s, MUTED, 25).next_to(w, DOWN, buff=.18)
                        for w, s in zip(words, ("(1,0,0)", "(0,1,0)", "(0,0,1)"))))
        identity = math("X=I_3", size=30).move_to((-4, 2.28, 0))
        play(3, .20, FadeOut(VGroup(keys, values, titles, mini, mini_tag, left_tag, pool)),
             FadeIn(words), FadeIn(rows), FadeIn(identity))
        cache = VGroup()
        for r, word in enumerate(words):
            pair = VGroup(*(means[k][r].copy() for k in range(2))).arrange(RIGHT, buff=.12)
            pair.move_to((5.25, 1.35-.55*r, 0))
            tag = word.copy().scale(.8).next_to(pair, LEFT, buff=.15)
            cache.add(VGroup(tag, pair))
            links = VGroup(*(Line((-.95, .82, 0), m[r].get_left(), color=c, stroke_width=1.5)
                             for m, c in zip(means, colors)))
            play(3, .28+.25*r, rows[r].animate.set_color(HEAD_PLUM), Create(links))
            play(3, .46+.25*r, FadeIn(tag), *(TransformFromCopy(m[r], p) for m, p in zip(means, pair)),
                 FadeOut(links))
        cache_title = label("缓存", 22).next_to(cache, UP, buff=.13)
        self.add(cache_title)

        def pooled_group(g, x):
            pair = VGroup(*(column(b, c) for b, c in zip(bases[g], colors))).arrange(RIGHT, buff=.32)
            pair.move_to((x, .98, 0))
            names = VGroup(*(math(rf"W'_{{{s},{g}}}", c, 24).next_to(p, UP, buff=.12)
                             for p, c, s in zip(pair, colors, "KV")))
            frame = SurroundingRectangle(VGroup(pair, names), color=HEAD_PLUM, buff=.17, stroke_width=1.4)
            return VGroup(pair, names, frame, group_tag(g).next_to(frame, UP, buff=.10))

        begin(4)
        first, second = pooled_group(0, 2.86), pooled_group(1, 5.13)
        other = VGroup(sources(1, 0), sources(1, 1))
        second_tag = group_tag(1).move_to(left_tag)
        play(4, .34, FadeOut(VGroup(words, rows, identity, cache, cache_title)),
             ReplacementTransform(means, first[0]), ReplacementTransform(mean_titles, first[1]),
             FadeIn(first[2:]), FadeIn(other), FadeIn(titles), FadeIn(second_tag))
        avg = math(r"\frac{1}{4}\sum_{h=4}^{7}", HEAD_PLUM, 34).move_to((-.3, .68, 0))
        play(4, .93, FadeIn(avg), *(TransformFromCopy(src, dst) for src, dst in zip(other, second[0])),
             FadeIn(second[1:]))

        begin(5)
        q = VGroup(*(column((0, 0, n), QUERY_BLUE).scale(.73)
                     for n in ("+1", "-1", "2", "-2")*2)).arrange(RIGHT, buff=.12)
        q.move_to((-2.65, -1.95, 0))
        qcopy = q.copy().shift(1.65*UP)
        tracks = VGroup(*(Line(a.get_top(), b.get_bottom(), color=QUERY_BLUE, stroke_width=1.25)
                          for a, b in zip(q, qcopy)))
        qtitle = math("W_{Q,h}", QUERY_BLUE).next_to(q, LEFT, buff=.19)
        sat = label("sat", 20, QUERY_BLUE).next_to(qcopy, LEFT, buff=.18).set_y(qcopy[0][-1].get_y())
        play(5, .32, FadeOut(VGroup(other, avg, titles, second_tag)), FadeIn(q), FadeIn(qtitle))
        play(5, .76, Create(tracks), LaggedStart(*(TransformFromCopy(a,b) for a,b in zip(q,qcopy)),
                                                lag_ratio=.05))
        marks = VGroup(*(SurroundingRectangle(c[-1], color=QUERY_BLUE, buff=.015, stroke_width=2.7)
                         for c in qcopy[:2]))
        play(5, .98, FadeIn(sat), Create(marks))

        begin(6)
        params = VGroup(first, second, qcopy)
        target = VGroup(first.copy(), second.copy()).arrange(RIGHT, buff=.38).scale(.76)
        target.move_to((1.7, 1.28, 0))
        new_q = qcopy.copy().scale(.76).next_to(target, DOWN, buff=.24)
        region = SurroundingRectangle(VGroup(target, new_q), color=INK, buff=.22, stroke_width=1.6)
        caption = label("可训练", 23).next_to(region, UP, buff=.12)
        play(6, .46, FadeOut(VGroup(q, qtitle, tracks, marks, sat)),
             ReplacementTransform(first, target[0]), ReplacementTransform(second, target[1]),
             ReplacementTransform(qcopy, new_q), Create(region), FadeIn(caption))
        data = label("原数据", 26).move_to((-4.8, 1.25, 0))
        arrow = Arrow(data.get_right(), (region.get_left()[0], 1.25, 0), color=MUTED, buff=.15)
        recipe = label("原配方", 22).next_to(arrow, DOWN)
        loop = CurvedArrow((region.get_right()[0]+.06, .4, 0),
                           (region.get_right()[0]+.06, 1.65, 0), angle=2.9, color=HEAD_PLUM,
                           stroke_width=2, tip_length=.14)
        opt = label("优化器", 20, HEAD_PLUM).next_to(loop, RIGHT, buff=.10)
        play(6, .95, FadeIn(data), Create(arrow), FadeIn(recipe), Create(loop), FadeIn(opt))

        begin(7)
        def bar(x, width, color):
            return Rectangle(width=width, height=.19, stroke_width=0, fill_color=color,
                             fill_opacity=.88).move_to((x+width/2, -1.95, 0))
        original, extra = bar(-5.7, 8, MUTED), bar(2.3, .4, ACCENT_RED)
        ticks = VGroup(*(Line((x,-2.08,0), (x,-1.83,0), color=INK, stroke_width=1)
                         for x in (-5.7+i*.8 for i in range(11))))
        base_text = label("原步数", 21).next_to(original, UP, buff=.13)
        alpha = math(r"\alpha=0.05", ACCENT_RED, 32).next_to(extra, RIGHT, buff=.30)
        play(7, .45, Create(original), FadeIn(ticks), FadeIn(base_text))
        play(7, .86, Create(extra), Create(SurroundingRectangle(extra, buff=.065, color=ACCENT_RED,
                                                               stroke_width=1.5)), FadeIn(alpha))
        self.wait_until(scene_duration)
