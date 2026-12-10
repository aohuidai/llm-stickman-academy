"""Read reuse, measured decoder latency, and translation quality."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DOWN, Dot, FadeIn, FadeOut, GrowFromEdge, LaggedStart,
    LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT, Text,
    Transform, TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED, QUERY_BLUE, RULE_LINE,
    SANS_FONT, VALUE_GREEN,
)


def label(value, size=26, color=INK):
    return Text(value, font=SANS_FONT, font_size=size, color=color)


def math(value, size=32, color=INK):
    return MathTex(value, font_size=size, color=color)


def line(x1, y1, x2, y2, color=RULE_LINE, width=2):
    return Line((x1, y1, 0), (x2, y2, 0), color=color, stroke_width=width)


def read_band(x, y):
    stripes = VGroup(*(Rectangle(width=.22, height=.21, stroke_width=0,
                                 fill_color=c, fill_opacity=.82)
                       for c in (KEY_AMBER, VALUE_GREEN) * 5))
    return stripes.arrange(RIGHT, buff=.018).move_to((x, y, 0))


class Scene05DecodingCost(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_decoding_cost")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for segment in grid:
            if segment.get_top()[1] < -2.90:
                segment.set_stroke(opacity=0)
            elif segment.get_bottom()[1] < -2.90:
                start = segment.get_start()
                start[1] = -2.90
                segment.put_start_and_end_on(start, segment.get_end())
        self.add_section_header("EP 31 / 05", "读取与实测")
        badge = make_paper_badge("Shazeer, 2019").shift(.24 * LEFT + .13 * UP)
        words = VGroup(*(make_token_pill(w) for w in ("Fast", "Transformer", "Decoding")))
        title = VGroup(label("示例", 21, MUTED), words.arrange(RIGHT, buff=.23))
        title.arrange(RIGHT, buff=.23).move_to((-6.22, 2.58, 0), aligned_edge=LEFT)
        scan = Line(words[-1].get_corner(DOWN+LEFT), words[-1].get_corner(DOWN+RIGHT),
                    color=KEY_AMBER, stroke_width=3)
        self.add(badge, title, scan)
        rows = (1.10, -.82)
        colors = (KEY_AMBER, VALUE_GREEN)
        names = VGroup(*(make_token_pill(name, accent=c).move_to((-5.48, y, 0))
                         for name, c, y in zip(("MHA", "MQA"), colors, rows)))
        axes = VGroup(*(line(-4.48, y-.61, 6.14, y-.61) for y in rows))
        reads = VGroup(*(read_band(-3.2, y) for y in rows))
        boxes = VGroup()
        queries = VGroup()
        links = VGroup()
        for y in rows:
            boxes.add(VGroup(*(VGroup(Rectangle(width=1.74, height=.65, color=QUERY_BLUE,
                                               fill_color=CARD_BG, fill_opacity=1, stroke_width=2),
                                     label(name, 24, QUERY_BLUE)).move_to((x, y, 0))
                                for x, name in zip((.72, 2.92, 5.12), ("点积", "归一化", "求和")))))
            pair = VGroup(*(math(f"q_{j}", 27, QUERY_BLUE).move_to((-1.05, y+dy, 0))
                            for j, dy in ((1, .30), (2, -.30))))
            queries.add(pair)
            links.add(VGroup(*(Line(q.get_right()+.07*RIGHT, boxes[-1][0].get_left(),
                                    color=QUERY_BLUE, stroke_width=1.4) for q in pair)))
        begin(0)
        play(0, .45, ReplacementTransform(scan, axes[0]), TransformFromCopy(scan, axes[1]), FadeIn(names))
        play(0, .86, FadeIn(reads), FadeIn(boxes[0][0][0]), FadeIn(boxes[1][0][0]))
        begin(1)
        play(1, .38, FadeIn(queries), Create(links), *(FadeIn(row[0][1]) for row in boxes))
        play(1, .84, LaggedStart(*(FadeIn(VGroup(boxes[0][j], boxes[1][j])) for j in (1, 2)),
                                 lag_ratio=.45))
        begin(2)
        upper = read_band(-3.2, rows[0]+.30)
        lower = read_band(-3.2, rows[0]-.30)
        paths = VGroup()
        for i, pair in enumerate(queries):
            for j, query in enumerate(pair):
                source = (upper, lower)[j] if i == 0 else reads[1]
                paths.add(Line(source.get_right(), query.get_left() + LEFT*.08,
                               color=colors[j], stroke_width=2))
        note = label("读算重叠", 22, MUTED).move_to((-4.8, -2.16, 0))
        play(2, .48, Transform(reads[0], upper), TransformFromCopy(reads[0], lower))
        play(2, .85, Create(paths), FadeIn(note))

        def heading(value):
            return label(value, 30).move_to((-6.18, 2.58, 0), aligned_edge=LEFT)

        source = heading("WMT14 EN-DE   ·   8 核 TPUv2")
        conditions = VGroup(label("greedy"), math("b=1024"), label("源长 / 目标长"),
                            math("128 / 128")).arrange(RIGHT, buff=.34)
        conditions.move_to((-6.1, -2.12, 0), aligned_edge=LEFT)
        begin(3)
        play(3, .36, FadeOut(VGroup(title, axes, boxes, queries, links, paths, lower, note)),
             FadeIn(source))
        markers = VGroup(*(Dot(name.get_left()+LEFT*.19, radius=.075, color=c)
                           for name, c in zip(names, colors)))
        play(3, .80, *(ReplacementTransform(r, d) for r, d in zip(reads, markers)),
             FadeIn(conditions))

        origin, scale = -4.26, .195
        def bars(values):
            rectangles, numbers = VGroup(), VGroup()
            for value, y, c in zip(values, rows, colors):
                rect = Rectangle(width=value*scale, height=.48, stroke_width=0,
                                 fill_color=c, fill_opacity=.85)
                rect.move_to((origin, y, 0), aligned_edge=LEFT)
                rectangles.add(rect)
                numbers.add(math(str(value), 35, c).next_to(rect, RIGHT, buff=.16))
            return rectangles, numbers

        def timing_axis(unit):
            return VGroup(line(origin, -1.38, origin, 1.74),
                          line(origin, -1.38, 5.68, -1.38),
                          math("0", 21).move_to((origin, -1.61, 0)),
                          math(unit, 26).move_to((5.0, -1.66, 0)))

        begin(4)
        axis = timing_axis(r"\mathrm{ms/step}")
        bars_ms, values_ms = bars((47, 3.9))
        play(4, .32, Transform(source, heading("§4.3   ·   Decoder")), Create(axis))
        play(4, .83, *(GrowFromEdge(b, LEFT) for b in bars_ms), FadeIn(values_ms))
        begin(5)
        bars_us, values_us = bars((46, 3.8))
        ratio = math(r"46/3.8\approx12.11", 34).move_to((-4.15, -2.16, 0))
        play(5, .52, Transform(source, heading("Table 2   ·   Decoder")),
             Transform(axis, timing_axis(r"\mu\mathrm{s/output\ token}")),
             Transform(bars_ms, bars_us), Transform(values_ms, values_us), FadeOut(conditions))
        play(5, .87, FadeIn(ratio))

        begin(6)
        legend = VGroup(*(VGroup(d, n) for d, n in zip(markers, names)))
        positions = ((2.65, 2.60, 0), (4.67, 2.60, 0))
        play(6, .26, FadeOut(VGroup(axis, bars_ms, values_ms, ratio)),
             Transform(source, heading("Table 1   ·   WMT14 test BLEU")),
             *(item.animate.move_to(pos) for item, pos in zip(legend, positions)))
        quality = VGroup()
        for y, mode, a, b in zip(rows, ("greedy", "beam 4"), (27.7, 28.4), (27.5, 28.5)):
            x1, x2 = (-3.45+(v-27.4)*7.55 for v in (a, b))
            quality.add(VGroup(label(mode).move_to((-5.31, y, 0)),
                               line(-3.45, y, 5.60, y),
                               Arrow((x1,y,0), (x2,y,0), buff=.055, color=MUTED,
                                     stroke_width=2.5, max_tip_length_to_length_ratio=.22),
                               Dot((x1,y,0), color=colors[0]), Dot((x2,y,0), color=colors[1]),
                               math(str(a), 35, colors[0]).move_to((x1,y+.40,0)),
                               math(str(b), 35, colors[1]).move_to((x2,y-.40,0))))
        play(6, .78, LaggedStart(*(FadeIn(row) for row in quality), lag_ratio=.25))

        begin(7)
        play(7, .21, FadeOut(quality), FadeOut(legend), Transform(source, heading("下集 · ALiBi")))
        # Columns are visible positions. Both queries use the same K and V columns.
        columns = VGroup()
        for x, word, key, value, score in zip((-2.4, -.12, 2.16),
                ("Fast", "Transformer", "Decoding"), ("1,0", "0,1", "0,0"),
                ("1,0", "0,1", "1,1"), (1, 0, 0)):
            columns.add(VGroup(make_token_pill(word).move_to((x,1.58,0)),
                               math(f"({key})", 30, KEY_AMBER).move_to((x,.85,0)),
                               math(f"({value})", 30, VALUE_GREEN).move_to((x,.27,0)),
                               math(str(score), 35, QUERY_BLUE).move_to((x,-.53,0))))
        labels = VGroup(*(math(tex, 31, c).move_to((-4.62,y,0)) for tex,y,c in
                          (("K",.85,KEY_AMBER),("V",.27,VALUE_GREEN),
                           (r"q_1 K^\top",-.53,QUERY_BLUE))))
        heads = math(r"q_1,\ q_2", 32, QUERY_BLUE).move_to((-4.62,1.58,0))
        distances = VGroup(label("距离", 23).move_to((-4.62,-1.42,0)),
                           math("1").move_to((-.12,-1.42,0)), math("0").move_to((2.16,-1.42,0)))
        slope = line(4.1,-1.59,5.87,-.49,QUERY_BLUE,3)
        guides = VGroup(*(Line(d.get_bottom()+DOWN*.05, p, color=MUTED, stroke_width=1.2)
                          for d,p in zip(distances[1:], (slope.get_start(), slope.get_end()))))
        play(7, .55, FadeIn(heads), FadeIn(labels[:2]), *(FadeIn(col[:3]) for col in columns))
        play(7, .72, FadeIn(labels[2]), *(FadeIn(col[3]) for col in columns))
        play(7, .96, FadeIn(distances), Create(guides), Create(slope),
             FadeIn(label("偏置", 23, QUERY_BLUE).next_to(slope, UP, buff=.12)))
        self.wait_until(scene_duration)

