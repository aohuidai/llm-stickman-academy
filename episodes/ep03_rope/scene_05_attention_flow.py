"""From one rotated query row to value aggregation and the decoder cache."""
import json
from math import cos, exp
from pathlib import Path

from manim import (
    Arrow, Create, DashedLine, DOWN, FadeIn, FadeOut, GrowFromEdge, LEFT,
    Line, MathTex, Rectangle, ReplacementTransform, RIGHT, Text, Transform,
    TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene05AttentionFlow(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_attention_flow")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        def label(value, x, y, size=22, color=INK):
            return Text(value, font=SANS_FONT, color=color, font_size=size).move_to((x, y, 0))

        def math(tex, x, y, size=36, color=INK):
            return MathTex(tex, font_size=size, color=color).move_to((x, y, 0))

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        header = self.add_section_header("EP 03", "注意力流")
        example = make_paper_badge("示例").shift(LEFT*.25 + UP*.16)
        words = ("Enhanced", "Transformer")
        lx, rx = (-5.16, -2.88), (1.85, 4.87)
        tokens = VGroup(*(make_token_pill(w, accent=c, font_size=22).move_to((x, 1.45, 0))
                          for w, c, x in zip(words, (KEY_AMBER, QUERY_BLUE), lx)))
        ruler = DashedLine((-6.16, 2.04, 0), (-.53, 2.04, 0), color=MUTED, stroke_width=1.4)
        positions = VGroup(*(math(str(i), x, 2.34, 29) for i, x in enumerate(lx, 1)))
        values = VGroup(*(math(f"v_{i}", x, .60, 40, VALUE_GREEN) for i, x in enumerate(lx, 1)))
        cols = VGroup(*(label(w, x, 1.40, 22) for w, x in zip(words, rx)))
        content = math(r"q=k_1=k_2=(1,0,1,0)^{\mathsf T}", 3.35, 2.33, 31)
        raw = (cos(1) + cos(.01), 2.)
        scores = VGroup(*(math(f"{v:.2f}", x, .62) for v, x in zip(raw, rx)))
        score_rule = Line((.57, 1.05, 0), (6.12, 1.05, 0), color=RULE_LINE, stroke_width=2)
        operation = math(r"(R_2 q)^{\mathsf T}(R_j k_j)", 3.35, -.54, 33)
        begin(0)
        tokens[1].shift(RIGHT*1.15)
        self.add(ruler, tokens, example)
        play(0, .20, tokens[1].animate.shift(LEFT*1.15), FadeIn(positions))
        play(0, .48, TransformFromCopy(tokens, cols), FadeIn(content), Create(score_rule), FadeIn(values))
        play(0, .66, FadeIn(scores), FadeIn(operation))
        scaled = VGroup(*(math(f"{v/2:.2f}", x, .62) for v, x in zip(raw, rx)))
        play(0, .86, Transform(scores, scaled),
             Transform(operation, math(r"s_j=(R_2 q)^{\mathsf T}(R_j k_j)/\sqrt{4}", 3.35, -.54, 33)))

        begin(1)
        p = 1 / (1 + exp((raw[1] - raw[0])/2))
        weights = (p, 1-p)
        numbers = VGroup(*(math(f"{w:.2f}", x, .62, 36, VALUE_GREEN) for x, w in zip(rx, weights)))
        bars = VGroup()
        for x, w in zip(rx, weights):
            track = Rectangle(width=2.20, height=.13, stroke_width=0, fill_color=CARD_BG, fill_opacity=1)
            track.move_to((x, .12, 0))
            fill = track.copy().set_fill(VALUE_GREEN).stretch(w, 0, about_edge=LEFT)
            bars.add(VGroup(track, fill))
        play(1, .30, Transform(scores, numbers), *(GrowFromEdge(bar, LEFT) for bar in bars),
             Transform(operation, math(r"a_j=\operatorname{softmax}(s)_j"
                                       r"=\frac{e^{s_j}}{e^{s_1}+e^{s_2}}", 3.35, -.72, 31)))
        output = math(r"o_m\approx 0.44\,v_1+0.56\,v_2", -4.0, -1.03, 34, VALUE_GREEN)
        edges = VGroup(*(Arrow(v.get_bottom(), output.get_top()+RIGHT*offset, buff=.08,
                               color=VALUE_GREEN, stroke_width=7*w, tip_length=.13)
                         for v, offset, w in zip(values, (-.24,.24), weights)))
        play(1, .62, *(Create(edge) for edge in edges), FadeIn(output))
        result = label("Table 1    ·    WMT14 En-De    ·    BLEU    ·    Transformer-base  27.3    ·    RoFormer  27.5",
                       0, -2.08, 22)
        result.scale_to_fit_width(11.65)
        play(1, .86, FadeOut(example), FadeIn(result))

        begin(2)
        play(2, .20, FadeOut(VGroup(result, bars, operation, scores, edges, output, values, cols,
                                     content, score_rule, positions)))
        table_title = label("Table 5    ·    CAIL2019-SCM", 3.36, 2.30, 26)
        headings = VGroup(label("截断长度", rx[0], 1.12), label("测试准确率", rx[1], 1.12))
        table_rule = score_rule.copy().set_y(.77)
        model = label("RoFormer", 3.36, 1.72, 21, MUTED)
        rows = VGroup(*(VGroup(math(n, rx[0], y), math(acc, rx[1], y, 36, color))
                       for n, acc, y, color in (("512", r"68.29\%", .28, INK),
                                                ("1024", r"69.79\%", -.61, VALUE_GREEN))))
        play(2, .48, tokens[1].animate.shift(RIGHT*1.25), FadeIn(table_title), FadeIn(model))
        play(2, .68, FadeIn(headings), Create(table_rule), FadeIn(rows[0]))
        play(2, .89, FadeIn(rows[1]))

        begin(3)
        read = math(r"R_m q", -1.63, .52, 37, QUERY_BLUE)
        cache_title = label("键值缓存", 3.36, 2.30, 25)
        def entry(i, x, y, symbol, color):
            box = Rectangle(width=1.06, height=.58, stroke_color=color, stroke_width=1.5,
                            fill_color=CARD_BG, fill_opacity=1).move_to((x, y, 0))
            tex = rf"R_{i} k_{i}" if symbol == "k" else rf"v_{i}"
            return VGroup(box, math(tex, x, y, 28, color))

        cache = VGroup(*(VGroup(entry(i, x, 1.05, "k", KEY_AMBER), entry(i, x, -.06, "v", VALUE_GREEN))
                         for i, x in enumerate((1.85, 3.36, 4.87), 1)))
        play(3, .19, Transform(table_title, cache_title), FadeOut(VGroup(model, headings, table_rule)),
             FadeOut(ruler), TransformFromCopy(tokens[1], read),
             ReplacementTransform(rows, cache[0]))
        # Route each read below the keys and above the values.
        for i, col in enumerate(cache):
            link = Arrow(read.get_right(), col[0].get_bottom(), buff=.06, color=QUERY_BLUE,
                         tip_length=.12, stroke_width=2)
            animations = [Create(link)] if i == 0 else [Transform(link_now, link), FadeIn(col)]
            play(3, .33 + i*.16, *animations)
            if i == 0:
                link_now = link
        mla = Rectangle(width=.35, height=1.69, color=HEAD_PLUM, stroke_width=2).move_to((5.94, .50, 0))
        caption = label("DeepSeek MLA", 4.80, -.99, 23, HEAD_PLUM)
        next_header = self.add_section_header("EP 04", "MLA")
        self.remove(next_header)
        play(3, .93, Create(mla), FadeIn(caption), Transform(header, next_header))
        self.wait_until(scene_duration)
