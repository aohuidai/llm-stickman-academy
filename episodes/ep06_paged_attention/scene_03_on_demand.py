"""Fig. 6. Grow the KV cache one physical block at a time."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DashedVMobject, DOWN, FadeIn, FadeOut, Indicate, LEFT,
    Line, MathTex, Rectangle, RIGHT, Text, Transform, TransformFromCopy,
    Uncreate, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene03OnDemand(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_on_demand")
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
        self.add_section_header("EP 06", "增长")
        badge = make_paper_badge("Kwon et al., 2023 · Fig. 6").shift(LEFT*.25 + UP*.12)

        def label(s, size=22):
            return Text(s, font=SANS_FONT, font_size=size, color=INK)

        def box(w, h, color=RULE_LINE):
            return Rectangle(width=w, height=h, stroke_color=color, stroke_width=1.7,
                             fill_color=CARD_BG, fill_opacity=.7)

        def kv(slot):
            return VGroup(*(Rectangle(width=slot.width*.80, height=.078, stroke_width=0,
                                      fill_color=color, fill_opacity=1)
                            for color in (KEY_AMBER, VALUE_GREEN))).arrange(DOWN, buff=.035).move_to(slot)

        ids = (7, 1, 3)
        words = "Four score and seven years ago our fathers brought".split()
        headings = VGroup(*(label(s).move_to((x, 2.78, 0)) for x, s in
                            ((-4.53, "逻辑块"), (-1.00, "块表"), (4.16, "物理块"))))
        table_key = label("块号 / 已填", 17).next_to(headings[1], DOWN, buff=.18)
        logical, tokens, entries, pointers = [], [], [], []
        physical, addresses = [], []
        for p in range(8):
            y = 2.20 - .50*p
            color = MUTED if p in (1, 7) else RULE_LINE
            slots = VGroup(*(box(.93, .34, color) for _ in range(4))).arrange(RIGHT, buff=.055)
            slots.move_to((4.25, y, 0))
            address = MathTex(f"P_{p}", font_size=27, color=color).next_to(slots, LEFT, buff=.22)
            physical.append(slots)
            addresses.append(address)

        def entry(p, n, anchor):
            return MathTex(f"({p},{n})", font_size=34, color=INK).move_to(anchor)

        for i, p in enumerate(ids):
            y = 1.52 - 1.25*i
            cells = VGroup(*(box(.84, .49) for _ in range(4))).arrange(RIGHT, buff=.055)
            cells.move_to((-4.53, y, 0))
            tag = MathTex(f"L_{i}", font_size=23, color=MUTED).next_to(cells, UP, buff=.11)
            tag.align_to(cells, LEFT)
            logical.append(VGroup(cells, tag))
            for slot, word in zip(cells, words[4*i:4*i+4]):
                token = Text(word, font="Georgia", font_size=20, color=INK)
                token.scale(min(1, .75/token.width)).move_to(slot)
                tokens.append(token)
            frame = box(1.82, .55).move_to((-1, y, 0))
            entries.append(VGroup(frame, entry(p, (4, 3, 0)[i], frame)))
            pointers.append(Arrow(frame.get_right(), addresses[p].get_left(), buff=.09,
                                  color=MUTED, stroke_width=1.6, tip_length=.12))

        marks = [kv(physical[p][j]) for p, count in ((7, 4), (1, 4), (3, 1)) for j in range(count)]
        snapshot = VGroup(*logical[:2], *tokens[:7]).copy()
        self.add_to_stage(headings, badge, table_key, *logical[:2], *tokens[:7], *physical,
                          *addresses, *entries[:2], *pointers[:2], *marks[:7])

        begin(0)
        tail = logical[1][0][3]
        sampled = VGroup(DashedVMobject(box(.88, .43, QUERY_BLUE), num_dashes=17),
                         tokens[7].copy().center()).move_to(tail.get_center()+UP*.56)
        play(0, .36, FadeIn(sampled))
        play(0, .88, Transform(sampled, kv(tail)),
             physical[1][3].animate.set_stroke(QUERY_BLUE, width=2.4))

        def ruler(count, filled):
            slots = VGroup()
            for j in range(count):
                cell = box(.45, .22).move_to((-5.02 + .49*j + .13*(j//4), -2.11, 0))
                if j < filled:
                    cell.set_fill(VALUE_GREEN, .80)
                slots.add(cell)
            return slots

        begin(1)
        scale = ruler(8, 7)
        capacity = label("容量", 19).next_to(scale, LEFT, buff=.17)
        play(1, .22, FadeIn(scale), FadeIn(capacity))
        play(1, .51, TransformFromCopy(sampled, marks[7]), Transform(sampled, tokens[7]),
             physical[1][3].animate.set_stroke(MUTED, width=1.7),
             scale[7].animate.set_fill(VALUE_GREEN, .80))
        play(1, .82, Transform(entries[1][1], entry(1, 4, entries[1][0])))

        begin(2)
        play(2, .24, FadeIn(logical[2]), FadeIn(tokens[8]))
        play(2, .46, FadeIn(entries[2]), Create(pointers[2]),
             physical[3].animate.set_stroke(MUTED), addresses[3].animate.set_color(MUTED))
        play(2, .64, TransformFromCopy(tokens[8], marks[8]),
             Transform(entries[2][1], entry(3, 1, entries[2][0])))
        for i, p in enumerate(ids):
            play(2, .74+.09*i, Indicate(entries[i][1], color=QUERY_BLUE),
                 Indicate(pointers[i], color=QUERY_BLUE, scale_factor=1),
                 Indicate(addresses[p], color=QUERY_BLUE, scale_factor=1))

        begin(3)
        extended = ruler(12, 9)
        play(3, .18, Transform(scale, extended))
        a = extended[9].get_corner(DOWN+LEFT) + DOWN*.07
        b = extended[11].get_corner(DOWN+RIGHT) + DOWN*.07
        bracket = VGroup(*(Line(start, end, color=ACCENT_RED, stroke_width=2)
                           for start, end in ((a, a+DOWN*.10), (a+DOWN*.10, b+DOWN*.10),
                                              (b+DOWN*.10, b))))
        ratio = MathTex(r"9/12=75.00\%", font_size=32, color=INK).next_to(scale, RIGHT, buff=.34)
        play(3, .43, Create(bracket), FadeIn(ratio))
        play(3, .72, FadeOut(bracket), FadeOut(scale), FadeOut(capacity), FadeOut(ratio))
        play(3, .87, *(Uncreate(ptr) for ptr in pointers), FadeOut(VGroup(*marks)),
             FadeOut(VGroup(*entries, table_key)), FadeOut(VGroup(logical[2], sampled, tokens[8])),
             *(physical[p].animate.set_stroke(RULE_LINE) for p in ids))
        prompt = VGroup(*logical[:2], *tokens[:7])
        snapshot.scale(.79).move_to((-4.86, .52, 0))
        caption = label("预填快照", 18).next_to(snapshot, DOWN, buff=.21)
        play(3, .94, Transform(prompt, snapshot), FadeIn(caption))
        self.wait_until(scene_duration)
