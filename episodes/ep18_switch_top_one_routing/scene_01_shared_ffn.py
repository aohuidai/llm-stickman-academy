"""From a shared encoder FFN to two candidate experts (Figure 2)."""
import json
from pathlib import Path

from manim import (
    Arrow, Circle, Create, DashedLine, DOWN, FadeIn, FadeOut, GrowArrow,
    LaggedStart, LEFT, Line, MathTex, ReplacementTransform, RIGHT,
    RoundedRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def panel(width, height, color, fill=CARD_BG):
    return RoundedRectangle(width=width, height=height, corner_radius=.09,
                            stroke_color=color, stroke_width=2,
                            fill_color=fill, fill_opacity=1)


def label(word, size, color=INK):
    return Text(word, font=SANS_FONT, font_size=size, color=color)


def word_box(word, width):
    name = label(word, 25, QUERY_BLUE)
    name.scale(min(1, (width - .22) / name.width))
    return VGroup(panel(width, .54, QUERY_BLUE, "#E8EEF8"), name)


def expert(index, y):
    plate = panel(2.65, 1.05, HEAD_PLUM)
    tag = MathTex(fr"E_{index}", font_size=41, color=HEAD_PLUM)
    direction = 1 if index == 1 else -1
    hatch = VGroup(*(Line((x, -.18, 0), (x + .18 * direction, .18, 0),
                          color=HEAD_PLUM, stroke_width=2)
                     for x in (0, .13, .26, .39)))
    content = VGroup(tag, hatch).arrange(RIGHT, buff=.46)
    return VGroup(plate, content).move_to((1.05, y, 0))


class Scene01SharedFfn(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_shared_ffn")
        beats = scene["beats"]
        scene_duration = scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]),
                            *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())

        self.add_section_header("EP 18 / FIG. 2", "共享前馈")
        badge = make_paper_badge("Fedus et al., 2021").shift(LEFT * .24 + UP * .12)
        figure = label("Fig. 2", 20, MUTED).move_to((5.92, 2.76, 0))
        example = label("示例", 20, KEY_AMBER).move_to((-5.86, 2.19, 0))
        names = ("More", "Parameters") * 2
        ys = (1.60, .65, -.30, -1.25)
        words = [word_box(name, 2.35).move_to((-5, y, 0))
                 for name, y in zip(names, (.95, -.65))]
        attn = VGroup(panel(3.65, 1.26, INK), label("Self-Attention", 34))
        links = VGroup(*(Line(w.get_right(), attn.get_left(), color=MUTED,
                              stroke_width=2) for w in words))
        begin(0)
        self.add(badge, figure)
        play(0, .40, LaggedStart(*(FadeIn(w) for w in words), lag_ratio=.25))
        play(0, .88, Create(links), FadeIn(attn))

        begin(1)
        cells = [word_box(name, 1.38).move_to(((-5.58, -4.05)[i % 2],
                                               (1.04, -.53)[i // 2], 0))
                 for i, name in enumerate(names)]
        ids = [MathTex(fr"x_{i+1}", color=QUERY_BLUE, font_size=31)
               .next_to(cell, DOWN, buff=.10) for i, cell in enumerate(cells)]
        play(1, .42, FadeOut(links), FadeIn(example),
             *(Transform(w, c) for w, c in zip(words, cells)))
        play(1, .65, *(TransformFromCopy(w, c) for w, c in zip(words, cells[2:])))
        words += cells[2:]
        play(1, .96, LaggedStart(*(FadeIn(tag) for tag in ids), lag_ratio=.35))

        begin(2)
        vectors = []
        for w in words:
            p = w.get_center()
            vectors.append(Arrow(p - RIGHT * .34, p + RIGHT * .34, buff=0,
                                 color=QUERY_BLUE, stroke_width=4))
        play(2, .24, *(FadeOut(w) for w in words), *(GrowArrow(v) for v in vectors))
        packets = [VGroup(v, tag) for v, tag in zip(vectors, ids)]
        # Lift the attention title off the four vector lanes before their transit.
        port = panel(2.75, 3.70, RULE_LINE).move_to((0, .15, 0)).set_z_index(-1)
        play(2, .48, Transform(attn[0], port), attn[1].animate.scale(.70).set_y(2.18),
             *(packet.animate.move_to((-3.83, y, 0)) for packet, y in zip(packets, ys)))
        play(2, .98, LaggedStart(*(packet.animate.set_x(3.55) for packet in packets),
                                 lag_ratio=.16))

        begin(3)
        dense = panel(3.30, 3.70, INK).move_to((0, .15, 0)).set_z_index(-2)
        ffn = label("FFN", 30).move_to((0, 2.18, 0))
        # Reframe the same attention outputs as the next layer's inputs.
        rows = [word_box(n, 1.72).move_to((-5.39, y, 0)) for n, y in zip(names, ys)]
        play(3, .32, FadeOut(attn), *(FadeIn(row) for row in rows),
             *(tag.animate.move_to((-4.15, y, 0)) for tag, y in zip(ids, ys)),
             *(v.animate.move_to((-3.35, y, 0)) for v, y in zip(vectors, ys)))
        self.add(dense, ffn)
        tracks = VGroup(*(Line((-3.70, y, 0), (4.55, y, 0), color=RULE_LINE,
                               stroke_width=1.5).set_z_index(-1) for y in ys))
        rings = VGroup(*(Circle(radius=.10, color=VALUE_GREEN, stroke_width=3,
                                fill_color=PAPER_BG, fill_opacity=1).move_to((4.65, y, 0))
                         for y in ys))
        play(3, .85, Create(tracks), *(v.animate.set_x(4.20) for v in vectors))
        play(3, 1, FadeIn(rings))

        begin(4)
        experts = [expert(1, 1.05), expert(2, -.78)]
        play(4, .30, FadeOut(tracks), FadeOut(rings), FadeOut(ffn),
             *(v.animate.set_x(-3.35) for v in vectors))
        play(4, .65, TransformFromCopy(dense, experts[1][0]),
             ReplacementTransform(dense, experts[0][0]))
        play(4, .90, *(FadeIn(e[1]) for e in experts))

        begin(5)
        for i, v in enumerate(vectors):
            pair = VGroup(*(DashedLine(v.get_end(), e.get_left(), color=HEAD_PLUM,
                                      dash_length=.10, stroke_width=2) for e in experts))
            play(5, (i + .55) / 4, Create(pair), rows[i][0].animate.set_stroke(width=4))
            play(5, (i + 1) / 4, FadeOut(pair), rows[i][0].animate.set_stroke(width=2))

        begin(6)
        router = VGroup(panel(1.64, .84, KEY_AMBER), label("Router", 27))
        router.move_to((-1.90, .17, 0))
        branches = VGroup(*(DashedLine(router.get_right(), e.get_left(), color=HEAD_PLUM,
                                       stroke_opacity=.42, dash_length=.08) for e in experts))
        play(6, .22, FadeIn(router), Create(branches))
        for i, v in enumerate(vectors):
            pulse = v.copy().scale(.68)
            self.add(pulse)
            play(6, .22 + .18 * (i + .5), pulse.animate.move_to(router.get_left() + DOWN * .28))
            # Pass through the lower part of the gate, clear of its title.
            play(6, .22 + .18 * (i + 1),
                 pulse.animate.move_to(router.get_right() + DOWN * .28))
            self.remove(pulse)

        begin(7)
        others = VGroup(*(m for i in range(1, 4) for m in (rows[i], ids[i], vectors[i])))
        focus = VGroup(rows[0], ids[0], vectors[0])
        # Park the context below the axis so the focused row has its own lane.
        play(7, .44, others.animate.scale(.76).move_to((-4.85, -1.41, 0)).set_opacity(.20))
        play(7, .88, focus.animate.set_y(router.get_y()))
        self.wait_until(scene_duration)
