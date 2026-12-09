"""Figure 3. Follow two query rows through column and row ownership."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DOWN, FadeIn, FadeOut, LEFT, Line, MathTex,
    RIGHT, RoundedRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene04WarpPartition(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_warp_partition")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        def box(x, y, w, h, color=RULE_LINE, fill=CARD_BG):
            return RoundedRectangle(width=w, height=h, corner_radius=.08, color=color,
                                    stroke_width=1.7, fill_color=fill, fill_opacity=1).move_to((x, y, 0))

        def math(tex, x, y, color=INK, size=30):
            return MathTex(tex, color=color, font_size=size).move_to((x, y, 0))

        def label(name, x, y, color=MUTED, size=23):
            return Text(name, font=SANS_FONT, font_size=size, color=color).move_to((x, y, 0))

        def arrow(a, b, color):
            return Arrow((*a, 0), (*b, 0), buff=.04, color=color, stroke_width=2,
                         max_tip_length_to_length_ratio=.16)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 20 / FIG. 3", "线程束持有哪些行")
        badge = make_paper_badge("Dao, 2023 · Fig. 3").shift(LEFT*.20 + UP*.21)
        self.add(badge, label("示例", -5.86, 2.45))
        colors = (QUERY_BLUE, HEAD_PLUM)
        xs, ys = (-1.25, .75), (.65, -.30)
        outer = box(-5.25, .70, 1.85, .75)
        lower = VGroup(box(-5.25, -.38, 1.85, .75), math(r"Q_{3:4}", -5.25, -.38))
        q = math(r"Q_{1:2}", -5.25, .70, QUERY_BLUE)
        self.add(outer, lower, q)
        body = box(-.25, .19, 4.12, 2.16, RULE_LINE, PAPER_BG)
        title = label("split-K", -.25, 2.45, INK, 31)
        window = VGroup(*(math(t, 0, 0, KEY_AMBER) for t in (r"K_{1:2},V_{1:2}", r"K_{3:4},V_{3:4}")))
        window.arrange(RIGHT, buff=.35).move_to((-4.47, 1.85, 0))
        frame = box(window[0].get_x(), 1.85, window[0].width+.22, .59, KEY_AMBER)
        self.add(frame, window)
        tags = VGroup(*(label(f"Warp {i+1}", x, 1.65, colors[i]) for i, x in enumerate(xs)))
        begin(0)
        play(0, .84, Transform(outer, body), lower.animate.scale(.70).shift(DOWN*.54),
             FadeIn(tags), FadeIn(title))

        owners = VGroup(*(box(x, .18, 1.89, 1.98, c) for x, c in zip(xs, colors)))
        scores = VGroup(*(math(str(int(i != j)), x, y) for i, y in enumerate(ys)
                          for j, x in enumerate(xs)))
        kv = VGroup(*(math(fr"k_{i},v_{i}", x, 1.05, KEY_AMBER, 23)
                      for i, x in enumerate(xs, 1)))
        shared = VGroup(*(math(r"q_1,q_2", x, -.63, QUERY_BLUE, 22) for x in xs))
        begin(1)
        play(1, .48, FadeIn(owners), FadeIn(scores), TransformFromCopy(window[0], kv))
        play(1, .90, TransformFromCopy(q, shared))
        maximum = math(r"m_1=\max(0,1)=1", -.25, 1.68, ACCENT_RED)
        # The maximum is broadcast back to both lanes before forming partial numerators.
        parts = VGroup(*(math(tex, x, -1.98, c, 27) for tex, x, c in zip(
            (r"e^{-1}v_1\approx(0.37,0.00)", r"e^0v_2=(0.00,1.00)"),
            (-2.35, 1.72), colors)))
        begin(2)
        links = VGroup(*(arrow((x, .86), (end, 1.43), ACCENT_RED)
                         for x, end in zip(xs, (-.75, .25))))
        play(2, .24, FadeOut(kv), tags.animate.shift(DOWN*2.85))
        play(2, .53, Create(links), TransformFromCopy(VGroup(scores[0], scores[1]), maximum))
        play(2, .92, *(Transform(a, arrow(a.get_end()[:2], a.get_start()[:2], ACCENT_RED)) for a in links),
             *(TransformFromCopy(maximum, p) for p in parts))

        slot_x = (3.22, 5.26)
        slots = VGroup(*(VGroup(box(x, -.23, 1.88, .69, c),
                                math(t, x, -.23, c, 25)) for x, c, t in zip(
                                    slot_x, colors, (r"(0.37,0.00)", r"(0.00,1.00)"))))
        mem = label("共享内存", 4.24, 1.65, INK)
        writes = VGroup(*(arrow((x-.40, -1.17), (x, -.61), c) for x, c in zip(slot_x, colors)))
        sync = Line((2.36, .37, 0), (6.13, .37, 0), color=ACCENT_RED, stroke_width=3)
        total = math(r"A_1\approx(0.37,1.00)", 4.24, .92, VALUE_GREEN)
        begin(3)
        play(3, .49, FadeIn(mem), Create(writes), *(TransformFromCopy(p, s) for p, s in zip(parts, slots)))
        play(3, .67, Create(sync))
        play(3, .93, TransformFromCopy(slots, total))

        rows = VGroup(*(box(-.25, y, 3.96, .83, c) for y, c in zip(ys, colors)))
        row_tags = VGroup(*(label(f"Warp {i+1}", -3.02, y, c) for i, (y, c) in enumerate(zip(ys, colors))))
        begin(4)
        play(4, .26, FadeOut(VGroup(shared, mem, sync, slots, total, writes, maximum, links, parts)))
        play(4, .86, Transform(owners, rows), Transform(tags, row_tags),
             Transform(title, label("split-Q", -.25, 2.45, INK, 31)),

             lower.animate.set_opacity(.36))
        weights = VGroup(*(math(tex, x, y, c) for y, c, pair in zip(ys, colors,
                                ((r"e^{-1}", "1"), ("1", r"e^{-1}")))
                           for x, tex in zip(xs, pair)))
        reads = VGroup(*(math(r"K_{1:2},V_{1:2}", -5.25, y, VALUE_GREEN, 26) for y in ys))
        leads = VGroup(*(arrow((-4.27, y), (-3.66, y), VALUE_GREEN) for y in ys))
        values = VGroup(*(math(fr"v_{i}", x+.51, y, VALUE_GREEN, 27)
                          for y in ys for i, x in enumerate(xs, 1)))
        begin(5)
        play(5, .40, FadeOut(q), FadeOut(lower), *(TransformFromCopy(window[0], r) for r in reads),
             Create(leads))
        play(5, .90, Transform(scores, weights), FadeIn(values))

        initial = VGroup(*(math(tex, -.25, y, c, 28) for y, c, tex in zip(ys, colors,
                          (r"A_1=(e^{-1},1)", r"A_2=(1,e^{-1})"))))
        merged = VGroup(*(math(tex, -.25, y, c, 25) for y, c, tex in zip(ys, colors, (
            r"e^{-1}A_1+v_3+e^{-2}v_4", r"e^{-1}A_2+e^{-1}v_3+v_4"))))
        converge = VGroup(*(arrow((x, y), (end, y), c) for y, c in zip(ys, colors)
                            for x, end in ((-1.96, -1.46), (1.47, .97))))
        norm = VGroup(*(math(tex, x, -1.52, c, 30) for tex, x, c in zip(
            (r"\ell_1\approx1.64", r"\ell_2\approx1.87"), xs, colors)))
        begin(6)
        play(6, .30, FadeOut(values), Transform(scores, initial), Create(converge))
        play(6, .68, FadeOut(converge), frame.animate.set_x(window[1].get_x()),
             *(Transform(r, math(r"K_{3:4},V_{3:4}", -5.25, y, VALUE_GREEN, 26))
               for r, y in zip(reads, ys)), Transform(scores, merged))
        ratios = VGroup(*(math(fr"A_{i}/\ell_{i}", -.25, y, c) for i, (y, c) in enumerate(zip(ys, colors), 1)))
        play(6, .98, Transform(scores, ratios), FadeIn(norm))
        out = VGroup(*(math(tex, 4.54, y, c, 33) for y, c, tex in zip(ys, colors, (
            r"O_1\approx(1.39,1.00)", r"O_2\approx(1.12,1.34)"))))
        routes = VGroup(*(arrow((1.85, y), (2.92, y), c) for y, c in zip(ys, colors)))
        ghost = VGroup(arrow((3.03, -1.42), (4.23, -1.78), MUTED),
                       arrow((5.45, -1.42), (4.25, -1.78), MUTED),
                       label("split-K", 4.24, -2.07)).set_opacity(.45)
        begin(7)
        play(7, .54, Create(routes), *(TransformFromCopy(s, o) for s, o in zip(scores, out)))
        play(7, .86, FadeIn(ghost))
        self.wait_until(scene_duration)

