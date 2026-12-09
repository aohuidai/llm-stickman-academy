"""Ordered affine prefix scan and the on-chip lifetime of its state."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DOWN, FadeIn, FadeOut, Indicate, LEFT, Line, MathTex,
    ReplacementTransform, RIGHT, RoundedRectangle, Square, SurroundingRectangle,
    Text, Transform, TransformFromCopy, Triangle, UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, INK, KEY_AMBER, MONO_FONT, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene04ParallelScan(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_parallel_scan")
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
        self.add_section_header("EP 09 / 04", "保持顺序，移动括号")
        badge = make_paper_badge("Gu & Dao, 2023 · §3.3").shift(.2 * LEFT + .06 * UP)
        self.add(badge)

        def math(s, size=34, color=INK):
            return MathTex(s, font_size=size, color=color)

        def label(s, size=22, color=MUTED, font=SANS_FONT):
            return Text(s, font=font, font_size=size, color=color)

        def box(w, h, x, y, color=RULE_LINE):
            return RoundedRectangle(width=w, height=h, corner_radius=.08,
                                    color=color, stroke_width=1.7, fill_color=CARD_BG,
                                    fill_opacity=1).move_to((x, y, 0))

        def card(content, w, h, x, y, color=RULE_LINE):
            frame = box(w, h, x, y, color)
            content.scale(min(1, (w-.16)/content.width, (h-.12)/content.height))
            return VGroup(frame, content.move_to(frame))

        def arrow(start, end, color):
            return Arrow(start, end, buff=.04, tip_length=.13, stroke_width=2.4, color=color)

        xs = [-4.8, -1.6, 1.6, 4.8]
        colors = [ACCENT_RED, MUTED, MUTED, QUERY_BLUE]
        leaves, pairs, slots = VGroup(), VGroup(), VGroup()
        values = ["+1", "0", "0", "-1"]
        coeffs = ["(0.25,0.75)", "(0.90,0)", "(0.90,0)", "(0.25,-0.75)"]
        for i, (x, color) in enumerate(zip(xs, colors)):
            mark = Triangle() if i == 3 else Square()
            mark.scale_to_fit_height(.26).set_stroke(color, 2)
            mark.set_fill(color if i in (0, 3) else PAPER_BG, 1)
            leaves.add(card(VGroup(mark, math(values[i])).arrange(RIGHT, buff=.2),
                            2.46, .76, x, 2.50))
            foot = VGroup(mark.copy().scale(.62), math(f"f_{i+1}", 22)).arrange(RIGHT, buff=.10)
            pairs.add(card(VGroup(math(coeffs[i]), foot).arrange(DOWN, buff=.08),
                           2.46, .88, x, 2.50))
            slots.add(card(math(f"h_{i+1}=" + r"\square", 30, MUTED), 2.22, .58, x, -1.89))

        begin(0)
        self.add(leaves)
        sweep = arrow((xs[0]-.8,-1.2,0), (xs[0]+.8,-1.2,0), KEY_AMBER)
        play(0, .21, FadeIn(slots), Create(sweep))
        for i, x in enumerate(xs):
            play(0, .37+.20*i, sweep.animate.set_x(x), Indicate(slots[i], color=KEY_AMBER))

        begin(1)
        affine = math(r"f_t(h)=a_t h+b_t", 46).set_y(.49)
        play(1, .79, ReplacementTransform(leaves, pairs), FadeOut(sweep), FadeIn(affine))
        parents = VGroup(*(card(math(s), 2.05, .60, x, .85) for x, s in
                           [(-3.2, r"f_2\circ f_1"), (3.2, r"f_4\circ f_3")]))
        root = card(math(r"f_{4:1}"), 1.92, .60, 0, -.70)

        def branch(child, parent, reverse=False):
            a, b = child.get_bottom(), parent.get_top()
            return arrow(b, a, VALUE_GREEN) if reverse else arrow(a, b, KEY_AMBER)

        edges = VGroup(*(branch(p, parents[i//2]) for i,p in enumerate(pairs)))
        trunk = VGroup(*(branch(p, root) for p in parents))
        begin(2)
        play(2, .32, FadeOut(affine), Create(edges), FadeIn(parents))
        nested = math(r"a_2(\underbrace{a_1h+b_1})+b_2", 40).move_to((3.2,.84,0))
        rule = math(r"(a_R a_L,\;a_R b_L+b_R)", 40, KEY_AMBER).set_y(-.55)
        play(2, .61, FadeOut(edges[2:]), ReplacementTransform(parents[1], nested))
        play(2, .94, TransformFromCopy(nested, rule))

        # Temporarily compare both bracketings on the first three fixed leaves.
        def bracket(i):
            a, b = xs[i], xs[i+1]
            pts = [(a,1.89,0),(a,1.69,0),(b,1.69,0),(b,1.89,0)]
            return VGroup(*(Line(p,q,color=KEY_AMBER,stroke_width=2.5)
                            for p,q in zip(pts,pts[1:])))

        begin(3)
        brace = bracket(0)
        left = math(r"f_3\circ(f_2\circ f_1)").move_to((-3.2,.75,0))
        right = math(r"(f_3\circ f_2)\circ f_1").move_to((3.2,.75,0))
        shared = card(math("(0.2025,0.6075)", 33, VALUE_GREEN), 3.22,.65,0,-.70)
        play(3, .30, FadeOut(rule), FadeOut(nested), FadeOut(edges[:2]),
             ReplacementTransform(parents[0], left), Create(brace), pairs[3].animate.set_opacity(.32))
        play(3, .60, Transform(brace, bracket(1)), TransformFromCopy(left, right))
        paths = VGroup(*(arrow(p.get_bottom(),shared.get_top(),VALUE_GREEN) for p in (left,right)))
        play(3, .94, Create(paths), FadeIn(shared))

        begin(4)
        play(4,.26, FadeOut(VGroup(left,right,paths,brace)), FadeOut(shared),
             pairs[3].animate.set_opacity(1), Create(edges), FadeIn(parents))
        play(4,.46, Create(trunk), FadeIn(root))
        identity = card(math("I=(1,0)", 29, VALUE_GREEN),1.92,.60,0,-.70)
        play(4,.60, Transform(root,identity))
        parent_prefix = [card(math(s,32,VALUE_GREEN),2.05,.60,x,.85)
                         for x,s in [(-3.2,"I"),(3.2,r"f_2\circ f_1")]]
        play(4,.77, *(Transform(e,branch(p,root,True)) for e,p in zip(trunk,parents)),
             *(Transform(p,t) for p,t in zip(parents,parent_prefix)))
        exclusive = VGroup(*(math(s,28,VALUE_GREEN).move_to((x,1.72,0))
                             for x,s in zip(xs,["I","f_1","f_{2:1}","f_{3:1}"])))
        play(4,1, *(Transform(e,branch(tag,parents[i//2],True))
                    for i,(e,tag) in enumerate(zip(edges,exclusive))), FadeIn(exclusive))

        begin(5)
        inclusive = VGroup(*(math(s,31,VALUE_GREEN).move_to(tag) for s,tag in zip(
            [r"(f_1\circ I)(0)",r"(f_2\circ f_1)(0)",r"(f_3\circ f_{2:1})(0)",
             r"(f_4\circ f_{3:1})(0)"],exclusive)))
        play(5,.42, ReplacementTransform(exclusive,inclusive))
        filled = VGroup(*(card(math(f"h_{i+1}={s}",32,VALUE_GREEN),2.22,.58,x,-1.89)
                          for i,(s,x) in enumerate(zip(["0.75","0.68","0.61","-0.60"],xs))))
        play(5,.79, ReplacementTransform(slots,filled),
             *(Indicate(t,color=KEY_AMBER,scale_factor=1.06) for t in inclusive))
        work = VGroup(label("工作量"),math("O(L)",28),label("深度"),math(r"O(\log L)",28))
        work.arrange(RIGHT,buff=.16).move_to((-3.92,-.76,0))
        play(5,1, FadeIn(work))

        begin(6)
        hbm, sram = box(4.1,4.32,-4.12,.39), box(6.34,4.32,2.97,.39)
        titles = VGroup(*(label(s,30,INK,MONO_FONT).move_to((x,2.03,0))
                          for s,x in [("HBM",-4.12),("SRAM",2.97)]))
        inputs = VGroup(label("输入"),math("x",35),label("紧凑参数"),math(r"A,B,C,\Delta",35))
        inputs.arrange(DOWN,buff=.17).move_to((-4.12,.48,0))
        transfer = arrow(hbm.get_right()+UP*.32,sram.get_left()+UP*.32,QUERY_BLUE)
        chunk = label("分块读入",17,QUERY_BLUE).next_to(transfer,UP,buff=.13)
        tree = VGroup(pairs,edges,parents,trunk,root)
        # Keep the topology legible at chip scale by replacing formulas with nodes.
        miniature = tree.copy()
        for level in (miniature[0],miniature[2]):
            for node in level:
                node.remove(node[1])
                node[0].set_fill(VALUE_GREEN,.8)
        miniature[-1].remove(miniature[-1][1])
        miniature.scale_to_fit_width(1.78).move_to((2.98,.40,0))
        for panel in (hbm,sram):
            panel.set_z_index(-2)
        play(6,.59, ReplacementTransform(tree,miniature), FadeOut(VGroup(inclusive,filled,work)),
             FadeIn(hbm), FadeIn(sram), FadeIn(titles))
        play(6,.97, FadeIn(inputs), Create(transfer), FadeIn(chunk))

        begin(7)
        stages = VGroup(label("离散化"),label("扫描"),math("C",33))
        for t,x in zip(stages,[.83,2.98,5.05]):
            t.move_to((x,1.10,0))
        state = card(math(r"h_t\in\mathbb{R}^{D\times N}",28,VALUE_GREEN),2.5,.57,2.98,-.43)
        play(7,.20, FadeIn(stages), FadeIn(state), Indicate(stages[0],color=KEY_AMBER))
        play(7,.40, Indicate(stages[1],color=VALUE_GREEN),
             Transform(state[1], math(r"h_{t+1}\in\mathbb{R}^{D\times N}",28,VALUE_GREEN).move_to(state)))
        write = arrow((-.23,-.99,0),(-2.04,-.99,0),QUERY_BLUE)
        y = math("y",32,QUERY_BLUE).next_to(write,UP,buff=.08)
        play(7,.64, Indicate(stages[2],color=QUERY_BLUE), Create(write), FadeIn(y))
        next_block = label("下一块",20).move_to((5.18,-1.24,0))
        carry = arrow(state.get_bottom(),next_block.get_left(),VALUE_GREEN)
        play(7,1, Transform(state[1],math(r"h_{\rm end}\in\mathbb{R}^{D\times N}",28,VALUE_GREEN).move_to(state)),
             Create(carry),FadeIn(next_block))
        self.wait_until(scene_duration)
