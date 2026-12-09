"""Shared KV blocks during parallel sampling, beam pruning and prefix reuse."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DashedVMobject, Dot, DOWN, FadeIn, FadeOut, Indicate, LEFT,
    Line, MathTex, Rectangle, RIGHT, SurroundingRectangle, Text, Transform,
    TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def label(word, size=22):
    return Text(word, font=SANS_FONT, font_size=size, color=MUTED)


def math(tex, anchor, color=INK):
    return MathTex(tex, font_size=32, color=color).move_to(anchor)


def box(width, height):
    return Rectangle(width=width, height=height, stroke_color=MUTED, stroke_width=1.4,
                     fill_color=CARD_BG, fill_opacity=1)


def kv(slot):
    return VGroup(*(Rectangle(width=slot.width*.79, height=.105, stroke_width=0,
                              fill_color=c, fill_opacity=1)
                    for c in (KEY_AMBER, VALUE_GREEN))).arrange(DOWN, buff=.045).move_to(slot)


def pointer(source, dest, color):
    return Arrow(source.get_right(), dest.get_left(), buff=.10, color=color,
                 stroke_width=2, tip_length=.14)


class Scene04SharedPrefix(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_shared_prefix")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction*(beat["end"]-beat["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 06", "共享")
        badge = make_paper_badge("Kwon et al., 2023 · Fig. 8–10").shift(LEFT*.24 + UP*.08)
        headings = VGroup(*(label(s).move_to((x, 2.69, 0)) for x, s in
                            ((-4.53, "逻辑块"), (-1.38, "块表"), (3.70, "物理块"), (5.89, "引用"))))

        def branch(i, y):
            words = "Four score and seven years ago our".split()
            rows, table = VGroup(), VGroup()
            for j, values in enumerate(("(7,4)", "(1,3)")):
                cells = VGroup(*(box(.82, .44) for _ in range(4))).arrange(RIGHT, buff=.04)
                cells.move_to((-4.53, y-.52*j, 0))
                for cell, word in zip(cells, words[4*j:4*j+4]):
                    token = Text(word, font="Georgia", font_size=20, color=INK)
                    token.scale(min(1, .74/token.width)).move_to(cell)
                    cell.add(token)
                rows.add(cells)
                frame = box(1.52, .44).move_to((-1.38, cells.get_y(), 0))
                table.add(VGroup(frame, math(values, frame)))
            name = math(f"A_{i}", rows).next_to(rows, UP, buff=.10).align_to(rows, LEFT)
            return VGroup(rows, name, table)

        a, b = branch(1, 1.63), branch(2, -.55)

        def block(p, y, filled):
            slots = VGroup(*(box(.68, .49) for _ in range(4))).arrange(RIGHT, buff=.055)
            slots.move_to((3.72, y, 0))
            marks = VGroup(*(kv(slot) for slot in slots[:filled]))
            addr = math(f"P_{p}", slots).next_to(slots, LEFT, buff=.22)
            return VGroup(addr, slots, marks)

        head, tail, clone = block(7, 1.76, 4), block(1, -.91, 3), block(3, .44, 3)

        def count(n, page):
            return math(str(n), (5.89, page.get_y(), 0), HEAD_PLUM if n == 2 else MUTED)

        hc, tc, cc = count(1, head), count(1, tail), count(1, clone)
        wires = [pointer(table[2][i], page[0], HEAD_PLUM)
                 for table in (a, b) for i, page in enumerate((head, tail))]
        seed = a[0].copy().scale(.79).move_to((-4.86, .52, 0))
        self.add_to_stage(seed, badge, headings)
        begin(0)
        play(0, .28, Transform(seed, a[0]), FadeIn(a[1]), FadeIn(a[2]))
        self.remove(seed)
        self.add(a[0])
        play(0, .49, FadeIn(head), FadeIn(tail), FadeIn(hc), FadeIn(tc),
             Create(wires[0]), Create(wires[1]))
        play(0, .85, TransformFromCopy(a, b), Create(wires[2]), Create(wires[3]),
             Transform(hc, count(2, head)), Transform(tc, count(2, tail)))

        begin(1)
        pending = []
        for row, word in ((a, "fathers"), (b, "mothers")):
            slot = row[0][1][3]
            outline = DashedVMobject(box(.80, .41).set_stroke(QUERY_BLUE, 2), num_dashes=15)
            token = Text(word, font="Georgia", font_size=19, color=QUERY_BLUE)
            pending.append(VGroup(outline, token).move_to(slot))
        play(1, .24, *(FadeIn(t) for t in pending))
        # Route both write probes through the table and stop outside the empty slot.
        probes = [Dot(t.get_center(), radius=.052, color=QUERY_BLUE) for t in pending]
        for i, probe in enumerate(probes):
            probe.move_to((a, b)[i][2][1].get_right()+RIGHT*.08)
        stop = tail[1][3].get_top()+UP*.12
        play(1, .47, *(p.animate(path_arc=.22).move_to(stop+RIGHT*(i-.5)*.19)
                       for i, p in enumerate(probes)))
        play(1, .64, Indicate(tc, color=ACCENT_RED), Indicate(tail[1][3], color=ACCENT_RED))
        play(1, .90, TransformFromCopy(tail, clone), *(FadeOut(p) for p in probes))

        begin(2)
        def entry(row, pair):
            old = row[2][1][1]
            return Transform(old, math(pair, old))

        play(2, .27, Transform(wires[1], pointer(a[2][1], clone[0], MUTED)),
             wires[3].animate.set_color(MUTED), entry(a, "(3,3)"),
             Transform(tc, count(1, tail)), FadeIn(cc))
        writes = [kv(page[1][3]) for page in (clone, tail)]
        for i, (row, pair) in enumerate(((a, "(3,4)"), (b, "(1,4)"))):
            play(2, .48+.19*i, TransformFromCopy(pending[i], writes[i]), entry(row, pair),
                 FadeOut(pending[i][0]), pending[i][1].animate.set_color(INK))
        metrics = VGroup(label("示例"), label("共享"), math(r"3\times4=12", a),
                         label("独占"), math(r"4\times4=16", a),
                         label("节省"), math(r"25.00\%", a)).arrange(RIGHT, buff=.18)
        metrics.move_to((-1.70, -2.18, 0))
        play(2, .91, FadeIn(metrics))

        begin(3)
        # Keep the state before pruning as a capacity snapshot for the next scene.
        snapshot = VGroup(a, b, head, tail, clone, *wires, hc, tc, cc,
                          *writes, *(t[1] for t in pending)).copy()
        snapshot.scale_to_fit_width(3.40).move_to((-4.50, -1.20, 0))
        beam = label("Beam search").move_to(headings[0])
        root = head.copy().scale(.86).move_to((-3.95, .83, 0))
        tree = [pointer(root, page[0], MUTED) for page in (clone, tail)]
        play(3, .27, FadeIn(snapshot), FadeOut(VGroup(a,b,*wires,metrics,*[t[1] for t in pending])),
             Transform(head, root), hc.animate.next_to(root, UP, buff=.14),
             Transform(headings[0], beam), FadeOut(headings[1]), *(Create(e) for e in tree))
        play(3, .43, FadeOut(tree[1]), Transform(tc, count(0, tail)),
             Transform(hc, math("1", hc, MUTED)))
        play(3, .54, FadeOut(VGroup(tail, tc, writes[1])))
        shared = root.copy().move_to((3.62, 1.05, 0))
        rim = SurroundingRectangle(shared, buff=.16, color=HEAD_PLUM, stroke_width=2)
        caption = label("Shared prefix").next_to(rim, DOWN, buff=.16)
        requests = VGroup(*(VGroup(label("请求"), math(f"R_{i}", a),
                                    math("(7,4)", a)).arrange(RIGHT, buff=.21)
                            for i in (1,2))).arrange(DOWN, buff=.52).move_to((-3.99, 1.12, 0))
        links = [pointer(req, rim, HEAD_PLUM) for req in requests]
        play(3, .74, FadeOut(VGroup(tree[0],clone,cc,writes[0])), Transform(head, shared),
             Transform(headings[0], label("请求表").move_to(headings[0])), FadeIn(requests),
             Transform(hc, count(2, shared)))
        play(3, .92, Create(rim), FadeIn(caption), *(Create(link) for link in links))
        self.wait_until(scene_duration)
