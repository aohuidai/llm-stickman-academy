"""Decoupled rotary position encoding in multi-head latent attention."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Brace, Circle, Create, DOWN, FadeIn, FadeOut, LEFT, Line,
    MathTex, Rectangle, ReplacementTransform, RIGHT, Rotate, RoundedRectangle,
    SurroundingRectangle, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE, RULE_LINE,
)


class Scene04DecoupledRope(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_decoupled_rope")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            b = beats[i]
            self.play_timed(b["start"] + fraction * (b["end"] - b["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 04 / MLA", "位置解耦")
        badge = make_paper_badge("DeepSeek-V2 · §2.1.2 · App. C").shift(LEFT*.22 + UP*.10)
        self.add(badge)

        def math(tex, color=INK, size=48):
            return MathTex(tex, color=color, font_size=size)

        def tile(tex, color, x, y, width=2.35):
            label = math(tex, color)
            box = RoundedRectangle(width=width, height=.83, corner_radius=.09,
                                   color=color, stroke_width=1.6, fill_color=color, fill_opacity=.11)
            return VGroup(box, label).move_to((x, y, 0))

        def dial(x, color, angle):
            ring = Circle(radius=.89, color=color, stroke_width=2,
                          fill_color=CARD_BG, fill_opacity=.85)
            ticks = VGroup(*(Line(RIGHT*.78, RIGHT*.88, stroke_width=1.5, color=MUTED)
                             .rotate(j*np.pi/6, about_point=np.zeros(3)) for j in range(12)))
            needle = Arrow(np.zeros(3), RIGHT*.72, buff=0, color=color, stroke_width=4,
                           tip_length=.13).rotate(angle, about_point=np.zeros(3))
            return VGroup(ring, ticks, needle).move_to((x, -.85, 0))

        begin(0)
        left = tile(r"(W_i^{UQ})^T", QUERY_BLUE, -2.68, 1.41)
        right = tile(r"W_i^{UK}", KEY_AMBER, 2.68, 1.41)
        span = Brace(VGroup(left, right), DOWN, buff=.09, color=MUTED)
        blue = dial(-2.68, QUERY_BLUE, 2.5)
        gold = dial(2.68, KEY_AMBER, .5)
        labs = VGroup(*(math(t, c, 37).next_to(d, DOWN, buff=.12)
                        for t, c, d in [("m", QUERY_BLUE, blue), ("n", KEY_AMBER, gold)]))
        self.add(left, right, span)
        play(0, .30, FadeIn(blue), FadeIn(gold), FadeIn(labs))
        ident = math(r"R_m^T R_n=R_{n-m}").move_to((0, 2.56, 0))
        middle = tile(r"R_{n-m}", HEAD_PLUM, 0, 1.41)
        plane = blue.copy().set_x(-2.68)
        pivot = plane.get_center()
        gold_hand = gold[2].copy().shift(plane.get_center()-gold.get_center())
        play(0, .77, TransformFromCopy(VGroup(blue, gold), middle), FadeIn(ident),
             Transform(gold[2], gold_hand), FadeOut(VGroup(gold[0], gold[1], labs)))
        positions = VGroup(*(math(t, MUTED, 42) for t in ("n", "n+1", "m")))
        positions.arrange(RIGHT, buff=.72).move_to((2.05, -.85, 0))
        frame = SurroundingRectangle(positions[0], buff=.17, color=KEY_AMBER)
        play(0, .99, FadeIn(positions), Create(frame))

        begin(1)
        split = VGroup(*(Brace(obj, DOWN, buff=.09, color=MUTED) for obj in (left, right)))
        mark = gold[2].copy().set_stroke(opacity=.3)
        self.add(mark)
        neighbor = tile(r"R_{n+1-m}", HEAD_PLUM, 0, 1.41)
        play(1, .42, Rotate(gold[2], 1., about_point=pivot),
             Transform(frame, SurroundingRectangle(positions[1], buff=.17, color=KEY_AMBER)),
             Transform(middle, neighbor),
             Transform(ident, math(r"R_m^T R_{n+1}=R_{n+1-m}").move_to(ident)))
        play(1, .71, ReplacementTransform(span, split))
        play(1, .99, Rotate(gold[2], -1., about_point=pivot),
             Transform(frame, SurroundingRectangle(positions[0], buff=.17, color=KEY_AMBER)),
             Transform(middle, tile(r"R_{n-m}", HEAD_PLUM, 0, 1.41)),
             Transform(ident, math(r"R_m^T R_n=R_{n-m}").move_to(ident)))

        begin(2)
        pair = VGroup(left.copy(), right.copy()).arrange(RIGHT, buff=.15).move_to((0, 2.12, 0))
        restored = Brace(pair, DOWN, buff=.1, color=MUTED)
        play(2, .16, FadeOut(VGroup(blue, gold[2], mark, positions, frame, middle, ident)),
             Transform(left, pair[0]), Transform(right, pair[1]), ReplacementTransform(split, restored))
        absorbed = tile("A_i", HEAD_PLUM, 0, 2.12)
        q = tile("c_m^Q", QUERY_BLUE, -5.45, -.55, 1.55)
        h = tile("h_n", KEY_AMBER, 5.48, -.55, 1.55)
        key = tile("k_n^R", KEY_AMBER, 2.24, -.55, 1.58)
        heads = VGroup(*(tile(rf"q_{{m,{i}}}^R", QUERY_BLUE, -.30, y, 1.76)
                         for i, y in [(1, .32), (2, -1.42)]))

        def link(start, end, color):
            return Arrow(start, end, buff=.09, stroke_width=2.5, color=color, tip_length=.15)

        qpaths = VGroup(*(link(q.get_right(), node.get_left(), QUERY_BLUE) for node in heads))
        qlabels = VGroup(*(math(rf"R_m W_{{{i}}}^{{QR}}", QUERY_BLUE, 32)
                           .next_to(path, direction, buff=.04)
                           for i, path, direction in zip((1, 2), qpaths, (UP, DOWN))))
        kpath = link(h.get_left(), key.get_right(), KEY_AMBER)
        klabel = math(r"R_n W^{KR}", KEY_AMBER, 30).next_to(kpath, UP, buff=.14)
        fans = VGroup(*(link(key.get_left(), node.get_right(), KEY_AMBER) for node in heads))
        play(2, .54, ReplacementTransform(VGroup(left, right, restored), absorbed),
             FadeIn(q), Create(qpaths), FadeIn(qlabels), FadeIn(heads))
        play(2, .79, FadeIn(h), Create(kpath), FadeIn(klabel), FadeIn(key))
        play(2, .99, Create(fans))

        begin(3)
        ctex = r"(A_i^T c_m^Q)^T c_n^{KV}"
        rtex = r"(q_{m,i}^R)^T k_n^R"
        content = math(ctex, HEAD_PLUM).set_y(1.36)
        position = math(rtex, KEY_AMBER).set_y(-.30)
        play(3, .16, ReplacementTransform(absorbed, content),
             ReplacementTransform(VGroup(heads, key), position),
             FadeOut(VGroup(q, qpaths, qlabels, h, kpath, klabel, fans)))
        plus = math("+").set_y(.50)
        play(3, .24, FadeIn(plus))
        score = math(r"s_{min}=\frac{" + ctex + "+" + rtex + r"}{\sqrt{128+64}}", size=50).set_y(.60)
        play(3, .44, ReplacementTransform(VGroup(content, plus, position), score))
        scores = math(r"(s_{mi1},\,\ldots,\,s_{mim})").set_y(1.70)
        norm = math(r"\alpha_{min}=\left[\operatorname{softmax}_{j=1,\ldots,m}"
                    r"(s_{mij})\right]_n", HEAD_PLUM).set_y(.32)
        play(3, .56, ReplacementTransform(score, scores))
        play(3, .69, TransformFromCopy(scores, norm))
        bars = VGroup(*(Rectangle(width=w, height=.86, color=c, stroke_width=2,
                                  fill_color=c, fill_opacity=.24)
                        for w, c in ((7.2, HEAD_PLUM), (.9, KEY_AMBER))))
        bars.arrange(RIGHT, buff=0).set_y(.25)
        labels = VGroup(*(math(t, c, 42).next_to(bar, UP, buff=.19)
                          for t, c, bar in zip((r"c_n^{KV}", r"k_n^R"), (HEAD_PLUM, KEY_AMBER), bars)))
        dims = VGroup(*(math(t, c, 42).next_to(bar, DOWN, buff=.19)
                        for t, c, bar in zip(("512", "64"), (HEAD_PLUM, KEY_AMBER), bars)))
        row = math("n", MUTED, 40).next_to(bars, LEFT, buff=.28)
        play(3, .82, FadeOut(VGroup(scores, norm)), FadeIn(VGroup(bars[0], labels[0], dims[0], row)))
        play(3, .96, FadeIn(VGroup(bars[1], labels[1], dims[1]), shift=LEFT*.34))
        self.wait_until(scene_duration)
