"""Translate a seven-token prompt through its block table, then read both blocks."""
import json
from pathlib import Path

from manim import (
    Arrow, Brace, Create, DOWN, Dot, FadeIn, FadeOut, LaggedStart, LEFT,
    Line, MathTex, MoveAlongPath, Rectangle, ReplacementTransform, RIGHT,
    SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
    VMobject,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, INK, KEY_AMBER, MONO_FONT, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def label(string, size=23, color=MUTED):
    return Text(string, font=MONO_FONT if string.isascii() else SANS_FONT,
                font_size=size, color=color)


def math(tex, size=30, color=INK):
    return MathTex(tex, font_size=size, color=color)


def box(w, h, stroke=RULE_LINE, fill=PAPER_BG):
    return Rectangle(width=w, height=h, stroke_color=stroke, stroke_width=1.4,
                     fill_color=fill, fill_opacity=1)


def arrow(start, end, color=MUTED):
    return Arrow(start, end, buff=0.04, color=color, stroke_width=2,
                 max_tip_length_to_length_ratio=0.14, tip_length=0.13)


class Scene02BlockTable(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_block_table")
        beats = scene["beats"]
        scene_duration = scene["scene_duration"]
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
        self.add_section_header("EP 06", "映射")
        badge = make_paper_badge("Kwon et al. / SOSP 2023").shift(LEFT * 0.22 + UP * 0.06)
        fig = label("Fig. 5-6", 18).move_to((5.72, 2.80, 0))
        self.add(badge, fig)

        begin(0)
        words = "Four score and seven years ago our".split()
        tokens = VGroup()
        for i, word in enumerate(words):
            frame = box(.85, .52, fill=CARD_BG)
            text = label(word, 22, INK)
            tokens.add(VGroup(frame, text).move_to((-4.51, 1.88 - i * .54, 0)))
        self.add(tokens)
        titles = VGroup(label("逻辑块").move_to((-4.51, 2.59, 0)),
                        label("物理块").move_to((4.35, 2.80, 0)))
        cells = [(-5.86 + .90 * (i % 4), 1.34 - 1.72 * (i // 4), 0) for i in range(8)]
        empty = box(.85, .52).move_to(cells[7])
        slots, rows = [], []
        for p in range(8):
            row_y = 2.20 - p * .50
            row = VGroup(*(box(.79, .32) for _ in range(4))).arrange(RIGHT, buff=.055)
            row.move_to((4.62, row_y, 0))
            name = math(f"P_{p}", 27, MUTED).next_to(row, LEFT, buff=.20)
            slots.append(row)
            rows.append(VGroup(name, row))
        play(0, .32, FadeIn(titles), LaggedStart(*(FadeIn(r) for r in rows), lag_ratio=.09))
        play(0, .68, LaggedStart(*(t.animate.move_to(cells[i]) for i, t in enumerate(tokens)),
                                lag_ratio=.08), FadeIn(empty))
        braces = VGroup()
        for j in range(2):
            row = VGroup(*tokens[4*j:4*j+4])
            if j:
                row.add(empty)
            brace = Brace(row, DOWN, buff=.08, color=MUTED)
            braces.add(VGroup(brace, math(f"L_{j}", 28).next_to(brace, DOWN, buff=.06)))
        play(0, .91, FadeIn(braces))

        begin(1)
        table_title = label("Block Table", 26, INK).move_to((-.85, 2.59, 0))
        cols = label("块号 / 已填", 20).move_to((-.85, 1.95, 0))
        entries, incoming, outgoing, values = [], [], [], []
        for j, (p, count) in enumerate(((7, 4), (1, 3))):
            plate = box(1.8, .56, fill=CARD_BG).move_to((-.85, cells[4*j][1], 0))
            entries.append(VGroup(plate, math(f"({p},{count})").move_to(plate)))
            incoming.append(arrow(cells[4*j+3] + RIGHT*.44, plate.get_left()))
            outgoing.append(arrow(plate.get_right(), rows[p].get_left()))
            for slot in slots[p][:count]:
                bars = VGroup(*(box(.64, .084, c, c) for c in (KEY_AMBER, VALUE_GREEN)))
                values.append(bars.arrange(DOWN, buff=.033).move_to(slot))
        play(1, .18, FadeIn(table_title), FadeIn(cols))
        for j, (p, count) in enumerate(((7, 4), (1, 3))):
            base = 4*j
            play(1, .30+.38*j, Create(incoming[j]), FadeIn(entries[j]), Create(outgoing[j]))
            # Carry copies through the table entry and along its physical pointer.
            flights = []
            for k in range(count):
                pair = values[base+k].copy().move_to(tokens[base+k])
                path = VMobject().set_points_as_corners([
                    pair.get_center(), incoming[j].get_start(), entries[j].get_center(),
                    outgoing[j].get_end(), values[base+k].get_center()])
                flights.append(MoveAlongPath(pair, path))
                values[base+k] = pair
            play(1, .53+.38*j, LaggedStart(*flights, lag_ratio=.15))

        begin(2)
        our = tokens[6]
        cursor = SurroundingRectangle(our, buff=.025, color=QUERY_BLUE, stroke_width=3)
        play(2, .18, Create(cursor), outgoing[0].animate.set_opacity(.35))
        play(2, .42, Transform(cursor, SurroundingRectangle(entries[1], buff=.035, color=QUERY_BLUE)),
             incoming[1].animate.set_color(QUERY_BLUE))
        def focus(k):
            return SurroundingRectangle(slots[1][k], buff=.018, color=QUERY_BLUE, stroke_width=3)
        play(2, .62, Transform(cursor, focus(0)), outgoing[1].animate.set_color(QUERY_BLUE))
        play(2, .73, Transform(cursor, focus(1)))
        address = VGroup(label("零基地址"), math(r"6=1\times4+2", 37, QUERY_BLUE)).arrange(RIGHT, buff=.30)
        address.move_to((-3.87, -2.20, 0))
        play(2, .91, Transform(cursor, focus(2)), FadeIn(address))

        begin(3)
        blocks = [VGroup(rows[7], *values[:4]), VGroup(rows[1], *values[4:])]
        retired = VGroup(titles, braces, empty, *tokens[:6], table_title, cols,
                         *entries, *incoming, *outgoing, address, cursor,
                         *(rows[p] for p in (0, 2, 3, 4, 5, 6)))
        play(3, .14, FadeOut(retired), our.animate.move_to((-3.53, 2.46, 0)),
             blocks[0].animate.move_to((-2.95, 1.55, 0)),
             blocks[1].animate.move_to((2.65, 1.55, 0)))
        score = math(r"s_r=q_i^\top k_r/\sqrt{d}", 31, QUERY_BLUE).next_to(our, RIGHT, buff=.35)
        terms, stems = VGroup(), VGroup()
        for r in range(7):
            slot = slots[7 if r < 4 else 1][r % 4]
            term = math(f"e^{{s_{r+1}}}", 32, KEY_AMBER).next_to(slot, DOWN, buff=.18)
            terms.add(term)
            stems.add(Line(term.get_bottom()+DOWN*.05, (term.get_x(), .47, 0), color=KEY_AMBER, stroke_width=1.6))
        bus = Line(stems[0].get_end(), stems[-1].get_end(), color=KEY_AMBER, stroke_width=2)
        z = math("Z", 38, KEY_AMBER).next_to(bus, DOWN, buff=.07)
        play(3, .36, FadeIn(score), LaggedStart(*(TransformFromCopy(values[r], terms[r])
                                                  for r in range(7)), lag_ratio=.08))
        play(3, .49, Create(stems), Create(bus), FadeIn(z))
        nodes = [math(r"\div Z", 32, KEY_AMBER).move_to((x, -.47, 0)) for x in (-2.95, 2.65)]
        returns = VGroup(arrow(z.get_left(), nodes[0].get_right(), KEY_AMBER),
                         arrow(z.get_right(), nodes[1].get_left(), KEY_AMBER))
        play(3, .64, Create(returns), *(FadeIn(n) for n in nodes))
        products = [math(r"V_%d A_{i%d}^{\top}" % (j,j), 32, VALUE_GREEN)
                    .next_to(n, DOWN, buff=.22) for j,n in enumerate(nodes, 1)]
        join = Dot((0,-1.48,0), radius=.065, color=VALUE_GREEN)
        links = VGroup(arrow(products[0].get_right(), join.get_left(), VALUE_GREEN),
                       arrow(products[1].get_left(), join.get_right(), VALUE_GREEN))
        play(3, .79, *(TransformFromCopy(n, v) for n,v in zip(nodes, products)))
        eq = VGroup(math(r"o_i=\sum_j V_j A_{ij}^{\top}", 34),
                    label("Eq. (4)", 20)).arrange(RIGHT, buff=.32).move_to((0,-2.18,0))
        play(3, .94, Create(links), FadeIn(join), TransformFromCopy(join, eq))
        self.wait_until(scene_duration)
