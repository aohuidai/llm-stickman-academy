"""Continuous KV allocation, from one prompt to the measurements in Fig. 2."""
import json
from pathlib import Path

from manim import (
    Arrow, Brace, Create, Dot, DoubleArrow, DOWN, FadeIn, FadeOut, GrowFromEdge,
    Indicate, LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform,
    RIGHT, Text, TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def label(value, x, y, size=23, color=INK):
    return Text(value, font=SANS_FONT, font_size=size, color=color).move_to((x, y, 0))


def box(w, h, fill=CARD_BG, stroke=RULE_LINE):
    return Rectangle(width=w, height=h, fill_color=fill, fill_opacity=1,
                     stroke_color=stroke, stroke_width=1.4)


def kv(w, h):
    return VGroup(*(box(w, h, c, PAPER_BG) for c in (KEY_AMBER, VALUE_GREEN))).arrange(DOWN, buff=.015)


class Scene01ContiguousCache(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_contiguous_cache")
        beats = scene["beats"]
        scene_duration = scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *actions):
            b = beats[i]
            self.play_timed(b["start"] + fraction * (b["end"] - b["start"]), *actions)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 06", "碎片")
        badge = make_paper_badge("Kwon et al., SOSP 2023").shift(LEFT*.26 + UP*.08)
        prompt_title = label("输入词元", -5.55, 2.22, 28)
        cache_title = label("连续缓存", 2.12, 2.22, 28)
        tokens, leads, local, memory = VGroup(), VGroup(), VGroup(), VGroup()
        for i, word in enumerate("Four score and seven years ago our".split()):
            x, y = -5.85 + (i % 4)*.99, 1.12 - (i//4)*1.43
            token = make_token_pill(word, font_size=23)
            token.scale(min(1, .93/token.width)).move_to((x, y, 0))
            pair = kv(.56, .115).move_to((x, y-.62, 0))
            wires = VGroup(*(Line((x+d, token.get_bottom()[1], 0),
                                  (x+d, pair.get_top()[1], 0), color=c, stroke_width=1.2)
                             for d, c in ((-.12, KEY_AMBER), (.12, VALUE_GREEN))))
            tokens.add(token)
            leads.add(wires)
            local.add(pair)
            memory.add(kv(.64, .27).move_to((1.62+.64*i, .55, 0)))
        legend = VGroup(*(MathTex(s, color=c, font_size=29).next_to(memory[0][j], LEFT, buff=.2)
                          for j, (s, c) in enumerate((("K", KEY_AMBER), ("V", VALUE_GREEN)))))
        axis = Arrow(memory.get_left()+DOWN*.62, memory.get_right()+DOWN*.62,
                     buff=0, color=MUTED, stroke_width=1.5, tip_length=.12)
        address = label("地址", 0, 0, 20, MUTED).next_to(axis, DOWN, buff=.12)
        begin(0)
        play(0, .34, FadeIn(VGroup(badge, prompt_title, cache_title)),
             LaggedStart(*(FadeIn(t) for t in tokens), lag_ratio=.32))
        play(0, .61, Create(leads), LaggedStart(*(TransformFromCopy(t, p)
             for t, p in zip(tokens, local)), lag_ratio=.14))
        play(0, .91, LaggedStart(*(TransformFromCopy(a, b) for a, b in zip(local, memory)),
                                 lag_ratio=.2), FadeIn(VGroup(axis, address, legend)))

        begin(1)
        # Expand just one position into the first and last layer of its KV state.
        first = kv(2.85, .19).move_to((3.52, 1.05, 0))
        last = first.copy().set_y(-.85)
        dots = MathTex(r"\vdots", color=MUTED, font_size=32).move_to((3.52,.14,0))
        brace = Brace(VGroup(first, last), RIGHT, color=MUTED, buff=.16)
        count = MathTex("40", color=INK, font_size=30).next_to(brace, RIGHT, buff=.12)
        layer_names = VGroup(label("首层", 1.6, 1.05), label("末层", 1.6, -.85))
        model = label("OPT-13B  /  FP16", 3.3, 2.22, 26)
        play(1, .25, FadeOut(VGroup(axis, address, legend, *memory[1:])),
             ReplacementTransform(memory[0], first), ReplacementTransform(cache_title, model))
        play(1, .43, TransformFromCopy(first, last), FadeIn(VGroup(dots, layer_names, brace, count)))
        formula = MathTex("2", r"\times", "5120", r"\times", "40", r"\times", "2",
                          r"=819200\,\mathrm{B}=800\,\mathrm{KiB}", color=INK,
                          font_size=35).set_y(-2.21)
        band = box(12.45, .53).move_to(formula)
        play(1, .53, FadeIn(band), FadeIn(formula))
        for j, (index, caption) in enumerate(zip((0, 2, 4, 6), ("键值", "宽度", "层数", "字节数"))):
            note = label(caption, 0, 0, 19, MUTED).next_to(formula[index], UP, buff=.22)
            transition = FadeIn(note) if j == 0 else ReplacementTransform(previous, note)
            play(1, .62+.10*j, Indicate(formula[index], color=KEY_AMBER), transition)
            previous = note

        begin(2)
        left, step, y = 1.15, .32, .46
        used = VGroup(*(kv(step, .25).move_to((left+(i+.5)*step, y, 0)) for i in range(7)))
        empty = VGroup(*(box(step, used.height, PAPER_BG).move_to((left+(i+.5)*step, y, 0))
                         for i in range(7,16)))
        example = label("示例", 5.83, 2.22, 21, MUTED)
        ruler_title = label("连续地址", 2.12, 2.22, 28)
        play(2, .26, ReplacementTransform(first, used), FadeIn(empty), FadeIn(example),
             ReplacementTransform(model, ruler_title),
             FadeOut(VGroup(last, dots, brace, count, layer_names, formula, band, previous)))
        current, end, limit = [left+i*step for i in (7, 12, 16)]
        def mark(x, name, color):
            tick = Line((x, y+.28, 0), (x, y+.59, 0), color=color, stroke_width=2)
            title = label(name, 0, 0, 19, color).next_to(tick, UP, buff=.10)
            if x == limit:
                title.align_to(tick, RIGHT)
            return VGroup(tick, title)
        now = mark(current, "当前位置", QUERY_BLUE)
        final = mark(end, "终点", INK)
        cap = mark(limit, "上限", MUTED)
        play(2, .43, Create(now), FadeIn(cap))
        reserve = VGroup(*(Dot((current+step*(i+.5), y, 0), radius=.039, color=MUTED)
                           for i in range(5)))
        def interval(a, b, name, color):
            line = Line((a, y-.29, 0), (b, y-.29, 0))
            bracket = Brace(line, DOWN, color=color, buff=.09)
            return VGroup(bracket, label(name, 0, 0, 21, color).next_to(bracket, DOWN, buff=.1))
        reserved = interval(current, end, "预留", MUTED)
        play(2, .65, Create(final), FadeIn(reserve), FadeIn(reserved))
        hatch = VGroup(*(Line((end+i*.16, y-.245, 0), (end+i*.16+.15, y+.245, 0),
                              color=ACCENT_RED, stroke_width=2) for i in range(8)))
        waste = interval(end, limit, "内部碎片", ACCENT_RED)
        play(2, .91, Create(hatch), FadeIn(waste))

        begin(3)
        segment = VGroup(used, empty, reserve, hatch)
        grey1 = box(.73,.44,RULE_LINE,MUTED).move_to((3.68,y,0))
        grey2 = box(1.16,.44,RULE_LINE,MUTED).move_to((5.63,y,0))
        gap = DoubleArrow(grey1.get_right(), grey2.get_left(), buff=.025,
                          color=ACCENT_RED, stroke_width=2, tip_length=.10)
        external = label("外部碎片", 0, 0, 21, ACCENT_RED).next_to(gap, DOWN, buff=.32)
        request = box(1.5,.36,PAPER_BG,MUTED).next_to(gap, UP, buff=.52)
        request_name = label("新请求", 0, 0, 18).move_to(request)
        play(3, .14, FadeOut(VGroup(now, final, cap, reserved, waste)),
             segment.animate.stretch_to_fit_width(2.15).move_to((2.23,y,0)),
             FadeIn(VGroup(grey1, grey2)))
        play(3, .29, Create(gap), FadeIn(external), FadeIn(VGroup(request, request_name)))
        play(3, .45, FadeOut(VGroup(segment, grey1, grey2, gap, external, request, request_name,
                                   ruler_title, example)))
        title = label("有效占比", 2.12, 2.22, 28)
        fig = label("Fig. 2", 5.78, 2.22, 21, MUTED)
        tracks, fills = VGroup(), []
        for i, (name, percent) in enumerate((("Max",20.4), ("Pow2",26.8), ("Oracle",38.2))):
            row_y = 1.04-.96*i
            track = box(3.12,.37).move_to((3.58,row_y,0))
            bar = box(track.width*percent/100,.37,VALUE_GREEN,VALUE_GREEN).align_to(track, LEFT).set_y(row_y)
            nameplate = label(name, 0, 0, 22).next_to(track, LEFT, buff=.18)
            number = MathTex(rf"{percent:.1f}\%", color=INK, font_size=26).next_to(track, RIGHT, buff=.15)
            tracks.add(track, nameplate)
            fills.append((bar, number))
        play(3, .58, FadeIn(VGroup(title, fig, tracks)))
        for i, (bar, number) in enumerate(fills):
            play(3, .67+.12*i, GrowFromEdge(bar, LEFT), FadeIn(number))
        self.wait_until(scene_duration)
