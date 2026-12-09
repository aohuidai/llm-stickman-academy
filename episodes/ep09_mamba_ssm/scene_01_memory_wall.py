"""Figure 2 selective copying, causal pair counts, and recurrent state."""
import json
from pathlib import Path

from manim import (
    Arrow, Brace, Circle, Create, CubicBezier, DashedLine,
    Dot, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, Line, MathTex, MoveAlongPath,
    PI, Rectangle, ReplacementTransform, RIGHT, Rotate, RoundedRectangle,
    Square, Text, Transform, TransformFromCopy, Triangle, UP, VGroup, always_redraw,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene01MemoryWall(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_memory_wall")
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

        def pt(x, y):
            return x * RIGHT + y * UP

        def label(s):
            return Text(s, font=SANS_FONT, font_size=23, color=MUTED)

        def math(s, color=INK):
            return MathTex(s, font_size=36, color=color)

        def panel(w, h, color=RULE_LINE):
            return RoundedRectangle(width=w, height=h, corner_radius=.09, color=color,
                                    stroke_width=2, fill_color=CARD_BG, fill_opacity=1)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 09 / FIG. 2", "选择性复制")
        badge = make_paper_badge("Gu & Dao, 2023 · Fig. 2").shift(LEFT*.2 + UP*.08)
        example = label("示例").move_to(pt(-5.92, 2.35))
        blank = Square(.46, color=MUTED, fill_color=PAPER_BG, fill_opacity=1)
        shapes = [Square(.48, color=ACCENT_RED, fill_opacity=1), blank, blank.copy(),
                  Triangle(color=QUERY_BLUE, fill_opacity=1).scale_to_fit_height(.52)]
        tokens = VGroup(*(VGroup(panel(1.34, .85), shape).move_to(pt(x, 2.35))
                          for x, shape in zip((-4.8, -1.6, 1.6, 4.8), shapes)))
        rail = Line(pt(-5.47, 2.35), pt(5.48, 2.35), color=RULE_LINE)
        self.add(badge, rail, tokens, example)
        slots = VGroup(panel(.91, .75, HEAD_PLUM), panel(.91, .75, HEAD_PLUM))
        slots.arrange(RIGHT, buff=.25).move_to(pt(3.8, -1.85))
        goal = label("顺序目标").next_to(slots, LEFT, buff=.32)
        sources = [tokens[0][1], tokens[3][1]]
        arcs = VGroup()
        copies = VGroup()
        begin(0)
        play(0, .18, FadeIn(slots), FadeIn(goal))
        for i, (src, slot) in enumerate(zip(sources, slots)):
            a, b = src.get_center(), slot.get_center()
            arc = CubicBezier(a, a+DOWN*2.7, b+UP*1.75, b).set_stroke(HEAD_PLUM, 2, .7)
            arc.set_z_index(-1)
            arcs.add(arc)
            copy = src.copy()
            copies.add(copy)
            play(0, .37+i*.40, Create(arc))
            play(0, .55+i*.40, MoveAlongPath(copy, arc))

        begin(1)
        tether = always_redraw(lambda: DashedLine(tokens[3].get_bottom(), slots[1].get_top(),
                                                  color=HEAD_PLUM, stroke_width=2))
        play(1, .22, FadeOut(arcs))
        self.add(tether)
        play(1, .49, tokens[1].animate.set_x(-1.85), tokens[2].animate.set_x(-1.63),
             tokens[3].animate.set_x(.35))
        play(1, .94, tokens[1].animate.set_x(-1.6), tokens[2].animate.set_x(1.6),
             tokens[3].animate.set_x(4.8))

        begin(2)
        play(2, .12, FadeOut(tether))
        keys = VGroup(*(t.copy().scale(.40).move_to(pt(-4.1+.72*j, 1.32))
                        for j, t in enumerate(tokens)))
        queries = VGroup(*(t.copy().scale(.40).move_to(pt(-4.91, .74-.55*j))
                           for j, t in enumerate(tokens)))
        axis_labels = VGroup(math("K").next_to(keys, RIGHT), math("Q").next_to(queries, LEFT))
        cells = VGroup(*(VGroup(*(panel(.57, .40, QUERY_BLUE).move_to(pt(keys[j].get_x(), q.get_y()))
                                 for j in range(i+1))) for i, q in enumerate(queries)))
        play(2, .32, TransformFromCopy(tokens, keys), FadeIn(axis_labels))
        for i in range(4):
            play(2, .44+.13*i, TransformFromCopy(keys[i], queries[i]),
                 LaggedStart(*(Create(c) for c in cells[i]), lag_ratio=.18))
        recalls = VGroup(*(Arrow(slot.get_top(), tok.get_bottom(), path_arc=.25,
                                 color=HEAD_PLUM, stroke_width=2, buff=.09)
                           for slot, tok in zip(slots, [tokens[0], tokens[3]])))
        # Route the long return path above the matrix.
        a, b = slots[0].get_top(), tokens[0].get_bottom()
        recalls[0] = CubicBezier(a, a+UP*3.9, b+RIGHT*3, b).set_stroke(HEAD_PLUM, 2)
        recalls.add(Triangle(color=HEAD_PLUM, fill_opacity=1).scale_to_fit_height(.16).rotate(PI/2).move_to(b+RIGHT*.08))
        play(2, .99, Create(recalls))

        begin(3)
        brace = Brace(cells, DOWN, buff=.11, color=MUTED)
        size = math("4").next_to(brace, DOWN, buff=.07)
        count = math("1+2+3+4=10").move_to(pt(2.8, -1.86))
        dots = VGroup(*(VGroup(*(Dot(c.get_center(), radius=.075, color=QUERY_BLUE)
                                 for c in row)) for row in cells))
        cache = VGroup(*(VGroup(panel(.66,.40,KEY_AMBER), panel(.66,.40,VALUE_GREEN))
                         .arrange(RIGHT, buff=.05) for _ in keys)).arrange(DOWN, buff=.12)
        cache.move_to(pt(2.42,.02))
        kv = VGroup(math("K", KEY_AMBER), math("V", VALUE_GREEN))
        for symbol, cell in zip(kv,cache[0]):
            symbol.next_to(cell, UP, buff=.15)
        cb = Brace(cache, RIGHT, color=MUTED, buff=.15)
        growth = math(r"O(L)").next_to(cb, RIGHT)
        play(3,.20, FadeOut(recalls), FadeOut(VGroup(goal, slots, copies)), Create(brace), FadeIn(size))
        play(3,.54, LaggedStart(*(FadeIn(row) for row in dots), lag_ratio=.44), FadeIn(count),
             FadeIn(kv), LaggedStart(*(FadeIn(row) for row in cache), lag_ratio=.44))
        play(3,.95, Transform(size,math("L").move_to(size)), Create(cb), FadeIn(growth),
             Transform(count, math(r"\frac{L(L+1)}{2}=O(L^2)").move_to(count)))

        begin(4)
        play(4,.15, FadeOut(VGroup(count, queries, cells, dots, axis_labels, brace, size,
                                   cache, cb, kv, growth)))
        track = Line(pt(-4.9,.68),pt(4.9,.68),color=MUTED)
        frame = panel(4.7,1.28,VALUE_GREEN).move_to(pt(0,-.50))
        state = label("固定状态").move_to(pt(-1.25,-.5))
        pivot = pt(1.32,-.50)
        dial = Circle(.40,color=VALUE_GREEN,stroke_width=2).move_to(pivot)
        hand = Line(pivot,pivot+UP*.32,color=VALUE_GREEN,stroke_width=5)
        play(4,.38, ReplacementTransform(keys,track), Create(frame), FadeIn(state), Create(dial), Create(hand))
        for j, t in enumerate(tokens):
            sample = t.copy().scale(.58).move_to(pt(-1.2,1.02))
            play(4,.46+j*.15,TransformFromCopy(t,sample))
            play(4,.53+j*.15, sample.animate.set_x(1.2))
            self.remove(sample)

        begin(5)
        arrows = VGroup(*(Arrow(pt(-4.8+2.4*i,.68),pt(-2.4+2.4*i,.68),
                                buff=.05,color=VALUE_GREEN,stroke_width=4) for i in range(4)))
        work = VGroup(label("工作量"), math("O(L)",VALUE_GREEN)).arrange(RIGHT,buff=.22)
        work.move_to(pt(3.8,-1.86))
        for i, arrow in enumerate(arrows):
            play(5,.21*(i+1), Create(arrow), Rotate(hand,-PI/2,about_point=pivot))
        play(5,.97,FadeIn(work))

        begin(6)
        bar = Rectangle(width=1.75,height=.23,color=VALUE_GREEN,fill_opacity=1).move_to(pt(.875,-.5))
        play(6,.24, FadeOut(VGroup(arrows,track,work,dial,hand)),
             Transform(state,label("痕迹").move_to(state)))
        play(6,.47, TransformFromCopy(tokens[0][1],bar))
        marks = VGroup()
        for i in range(2):
            x=.58*(i+1)
            tick=Line(pt(x,-.24),pt(x,-.05),color=MUTED)
            marks.add(tick)
            play(6,.65+i*.17, TransformFromCopy(tokens[i+1][1],tick))
        end = Circle(.12,color=VALUE_GREEN,fill_color=PAPER_BG,fill_opacity=1).move_to(bar.get_right())
        play(6,.97,Create(end))

        begin(7)
        axis = Arrow(pt(-4.45,-.50),pt(4.45,-.50),color=INK,buff=0,stroke_width=2)
        ticks = VGroup(*(Line(pt(x,-.62),pt(x,-.38),color=INK) for x in (-3.8,0,3.8)))
        play(7,.34, FadeOut(VGroup(state,bar,end,marks)), ReplacementTransform(frame,axis), Create(ticks))
        values = VGroup(*(math(s).next_to(t,DOWN,buff=.13) for s,t in zip(("+1","0","0","-1"),tokens)))
        play(7,.58, FadeIn(values))

        for j, (idx, x) in enumerate(((3,-3.8),(1,0),(0,3.8))):
            shape=tokens[idx][1].copy().next_to(ticks[j], UP,buff=.13)
            number=values[idx].copy().move_to(pt(x,-.95))
            play(7,.70+(.12*(x+3.8)/3.8),TransformFromCopy(tokens[idx][1],shape),
                 TransformFromCopy(values[idx],number))
        self.wait_until(scene_duration)


