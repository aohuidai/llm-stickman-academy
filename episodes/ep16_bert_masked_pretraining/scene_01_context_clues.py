"""Context on both sides of a masked location, using five illustrative word cards."""
import json
from pathlib import Path

from manim import (
    Circle, Create, CubicBezier, DashedLine, DOWN, FadeIn, FadeOut, GrowFromCenter,
    LaggedStart, LEFT, Line, MathTex, MoveAlongPath, RIGHT, RoundedRectangle,
    Square, Text, Transform, TransformFromCopy, UP, VGroup, VMobject,
)
from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, CARD_BG, INK, KEY_AMBER, MONO_FONT, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SERIF_FONT, VALUE_GREEN,
)


class Scene01ContextClues(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_context_clues")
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
        self.add_section_header("EP 16 / BERT", "空格的两边")
        badge = make_paper_badge("Devlin et al. (2018)").shift(LEFT*.27 + UP*.22)
        example = make_token_pill("示例", accent=MUTED, font_size=17).move_to((5.77, 2.62, 0))
        self.add(badge, example)

        def card(word, x, masked=False):
            box = RoundedRectangle(width=1.86, height=.9, corner_radius=.08,
                                   stroke_width=2, color=QUERY_BLUE if masked else MUTED,
                                   fill_color=QUERY_BLUE if masked else "#EBE5D8", fill_opacity=1)
            label = Text(word, font=MONO_FONT if masked else SERIF_FONT,
                         font_size=31 if masked else 36, color=PAPER_BG if masked else INK)
            return VGroup(box, label).move_to((x, 1.55, 0))

        xs = (-4.8, -2.4, 0, 2.4, 4.8)
        cards = [card(word, x) for word, x in zip(("他", "在", "银行", "存入", "现金"), xs)]
        covers = []
        for token in cards[3:]:
            paper = token[0].copy().set_fill("#DFD8CA").set_stroke(RULE_LINE)
            marks = VGroup(*(Line((x-.08, -.13, 0), (x+.08, .13, 0),
                                  color=MUTED, stroke_width=1.4) for x in (-.18, 0, .18)))
            covers.append(VGroup(paper, marks.move_to(paper)).set_z_index(2))

        begin(0)
        play(0, .50, LaggedStart(*(FadeIn(t, shift=UP*.12) for t in cards), lag_ratio=.34))
        play(0, .68, cards[2].animate.stretch(.04, 0))
        play(0, 1, Transform(cards[2], card("[MASK]", 0, True)),
             *(FadeIn(c, shift=DOWN*.15) for c in covers))

        left_paths = VGroup()
        for token, height, offset in zip(cards[:2], (.94, .53), (-.27, 0)):
            a, b = token.get_top(), cards[2].get_top() + RIGHT*offset
            left_paths.add(CubicBezier(a, a+UP*height, b+UP*height, b,
                                       color=MUTED, stroke_width=2))
        rings = [Circle(radius=.61, color=MUTED, stroke_width=2.4).move_to((x,-1.15,0))
                 for x in (-2.4, 0, 2.4)]
        begin(1)
        play(1, .52, LaggedStart(*(Create(p) for p in left_paths), lag_ratio=.22))
        play(1, 1, LaggedStart(*(GrowFromCenter(r) for r in rings), lag_ratio=.16))

        names = [Text(s, font=SERIF_FONT, font_size=27, color=INK).move_to(r)
                 for s, r in zip(("银行", "邮局", "车站"), rings)]
        links = VGroup(*(DashedLine(r.get_top(), cards[2].get_bottom()+RIGHT*dx,
                                     dash_length=.07, color=RULE_LINE, stroke_width=1.7)
                         for r, dx in zip(rings, (-.30, -.16, 0))))
        begin(2)
        play(2, 1, LaggedStart(*(FadeIn(n, shift=DOWN*.16) for n in names), lag_ratio=.65),
             Create(links))

        def clue(source, destination, depth):
            return CubicBezier(source, source+DOWN*depth, destination+DOWN*depth,
                               destination, color=KEY_AMBER, stroke_width=3)

        end = cards[2].get_bottom() + RIGHT*.39 + DOWN*.12
        verb = cards[3].get_bottom()
        cash = cards[4].get_bottom()
        path = clue(verb, end, .96)
        begin(3)
        play(3, .40, FadeOut(covers[0], shift=UP*.45))
        play(3, 1, Create(path))
        relation = clue(cash, verb, .70)
        begin(4)
        play(4, 1, Create(relation), rings[2].animate.set_stroke(RULE_LINE, 1.4))
        direct = clue(cash, end, 1.42)
        begin(5)
        play(5, .32, FadeOut(covers[1], shift=UP*.45))
        play(5, 1, FadeOut(relation), Transform(path, direct),
             rings[0].animate.set_stroke(KEY_AMBER, 5))
        block = Square(side_length=.19, color=VALUE_GREEN, fill_opacity=1).move_to(cash)
        begin(6)
        play(6, .28, TransformFromCopy(cards[4], block))
        play(6, 1, MoveAlongPath(block, direct))

        ticks = [Line((x,-.32,0), (x,-.02,0), stroke_width=4,
                      color={2: QUERY_BLUE, 4: KEY_AMBER}.get(i, MUTED))
                 for i,x in enumerate(xs)]
        numbers = [MathTex(str(i), font_size=28, color=MUTED).next_to(t, UP, buff=.12)
                   for i,t in enumerate(ticks, 1)]
        elbow = VMobject(color=KEY_AMBER, stroke_width=3).set_points_as_corners(
            [ticks[4].get_bottom(), (4.8,-1.25,0), (0,-1.25,0), ticks[2].get_bottom()])
        begin(7)
        play(7, .19, FadeOut(links))
        play(7, .58, FadeOut(VGroup(*rings, *names, left_paths)), FadeOut(block),
             *(TransformFromCopy(t, tick) for t,tick in zip(cards, ticks)))
        play(7, 1, Transform(path, elbow), FadeIn(VGroup(*numbers)))
        self.wait_until(scene_duration)
