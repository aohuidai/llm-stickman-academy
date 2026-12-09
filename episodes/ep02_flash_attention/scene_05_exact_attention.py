"""Exact row outputs, backward recomputation, and the Fig. 5 measurement."""
import json
from pathlib import Path

from manim import (
    Arrow, Circle, Create, DashedVMobject, Dot, DOWN, FadeIn, FadeOut,
    LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT,
    Rotate, SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MONO_FONT,
    MUTED, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def label(value, size=23, color=INK, font=SANS_FONT):
    return Text(value, font=font, font_size=size, color=color)


def math(value, color=INK, size=29):
    return MathTex(value, font_size=size, color=color)


def cell(value, color, width=.88):
    box = Rectangle(width=width, height=.47, color=color, stroke_width=1.2,
                    fill_color=CARD_BG, fill_opacity=1)
    return VGroup(box, math(value, color, 24))


class Scene05ExactAttention(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        data = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in data["scenes"] if s["scene_id"] == "scene_05_exact_attention")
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
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 02 / FlashAttention", "精确输出")
        badge = make_paper_badge("Dao et al., 2022").shift(LEFT*.2 + UP*.12)
        example = label("示例", 22, MUTED).move_to((-5.85, 2.52, 0))
        names = VGroup(*(label(w) for w in "风吹过桥"))
        outputs = VGroup(*(cell(v, HEAD_PLUM) for v in ("1.25", "2.00", "1.25", "2.00")))
        for i, (name, output) in enumerate(zip(names, outputs)):
            output.move_to((-4.98, 1.02-i*.59, 0))
            name.next_to(output, LEFT, buff=.28)
        o = math("O", HEAD_PLUM).next_to(outputs, UP, buff=.12)
        state = outputs[:3].copy().arrange(RIGHT, buff=.12).move_to((-3.88, -1.98, 0))
        axis = Line((-.95, -1.98, 0), (1.7, -1.98, 0), color=MUTED)
        point = Dot((1.16, -1.98, 0), color=HEAD_PLUM)
        value = math("2.00", HEAD_PLUM).next_to(point, UP, buff=.10)
        squares = VGroup(*(Rectangle(width=.52, height=.52, stroke_color=MUTED,
                            stroke_width=1) for _ in range(16)))
        squares.arrange_in_grid(4, 4, buff=.06).set_y(.12)
        def tile(i):
            cells = VGroup(squares[i], squares[i+1])
            return DashedVMobject(SurroundingRectangle(cells, color=QUERY_BLUE,
                                  buff=.025, stroke_width=2.5), num_dashes=20)
        cursor = tile(0)
        alg = label("Algorithm 1", 24, MUTED, MONO_FONT).move_to((4.28, 1.78, 0))
        steps = VGroup(*(VGroup(math(str(n), MUTED, 22), label(t, 22))
                        .arrange(RIGHT, buff=.4) for n, t in
                        zip(range(10, 14), ("块统计", "换基准", "合并输出", "写回"))))
        steps.arrange(DOWN, aligned_edge=LEFT, buff=.23).next_to(alg, DOWN, buff=.25)
        mark = Line(UP*.15, DOWN*.15, color=HEAD_PLUM, stroke_width=4)
        mark.next_to(steps[0], LEFT, buff=.18)
        self.add(badge, example, names, o, state, axis, point, value)
        begin(0)
        play(0, .19, ReplacementTransform(point, outputs[3]), FadeOut(axis), FadeOut(value),
             FadeIn(alg), FadeIn(steps), FadeIn(mark))
        play(0, .36, *(ReplacementTransform(a,b) for a,b in zip(state,outputs)),
             Create(squares), FadeIn(cursor))
        for n, idx in enumerate((4, 8, 12, 2, 6, 10, 14)):
            play(0, .44 + .075*n, Transform(cursor, tile(idx)),
                 mark.animate.next_to(steps[min((n+1)//2, 3)], LEFT, buff=.18))

        begin(1)
        qk = VGroup(math(r"q_4=1", QUERY_BLUE), math(r"K_{3:4}=(\ln4,0)", KEY_AMBER))
        qk.arrange(DOWN, buff=.26).move_to((4.35, .9, 0))
        scores = math(r"S_{4,3:4}=(\ln4,0)").next_to(qk, DOWN, buff=.34)
        sram = label("片上重算", 23, MUTED).next_to(qk, UP, buff=.3)
        play(1, .18, FadeOut(VGroup(alg, steps, mark)), FadeIn(qk), FadeIn(sram))
        play(1, .36, TransformFromCopy(qk, scores), cursor.animate.set_color(KEY_AMBER))
        stats = VGroup()
        extra = VGroup()
        for j, (symbol, color, vals) in enumerate((
                ("m", ACCENT_RED, ("0",r"\ln4")*2),
                (r"\ell", VALUE_GREEN, ("4","2")*2))):
            x = -3.93 + j*.88
            col = VGroup(*(cell(v,color,.79).move_to((x, outputs[i].get_y(), 0))
                           for i,v in enumerate(vals)))
            stats.add(col, math(symbol,color).next_to(col,UP,buff=.12))
            for k in range(4):
                extra.add(DashedVMobject(Rectangle(width=.79,height=.15,color=MUTED,
                    stroke_width=1).move_to((x,-1.15-.20*k,0)), num_dashes=12))
        play(1, .60, FadeIn(stats))
        play(1, .77, LaggedStart(*(Create(row) for row in extra), lag_ratio=.08))
        square = squares.copy().scale(.30)
        strip = VGroup(*(Rectangle(width=.45,height=.14,color=VALUE_GREEN,
                        stroke_width=1.2) for _ in range(4))).arrange(DOWN,buff=.016)
        storage = VGroup(label("辅存",22,MUTED),square,math(r"O(N^2)\ \to"),strip,
                         math(r"O(N)")).arrange(RIGHT,buff=.18).move_to((1.1,-2.02,0))
        play(1, .97, FadeIn(storage))

        begin(2)
        play(2, .17, FadeOut(VGroup(stats,extra,qk,scores,sram,storage,cursor)),
             LaggedStart(*(s.animate.set_fill(QUERY_BLUE,opacity=.38) for s in squares),
                         lag_ratio=.07))
        play(2,.28, FadeOut(squares))
        title = label("Fig. 5   /   A100", 30, INK, MONO_FONT).move_to((.95,1.62,0))
        params = math(r"B=8,\quad h=12,\quad d=64",MUTED).move_to((3.65,2.48,0))
        xs = [-1.85,-.15,1.55,3.25]
        ruler = Line((xs[0],0,0),(xs[-1],0,0),color=MUTED)
        ticks = VGroup()
        for i,x in enumerate(xs,1):
            tick = Line((x,.10,0),(x,-.12,0),color=MUTED)
            ticks.add(tick,math(rf"{i}\times").next_to(tick,DOWN,buff=.12))
        baseline = label("PyTorch",24,MUTED).move_to((xs[0],.45,0))
        interval = Line((xs[1],0,0),(xs[3],0,0),color=VALUE_GREEN,stroke_width=8)
        flash = label("FlashAttention",26,VALUE_GREEN).move_to((xs[2],.45,0))
        play(2,.55, Create(ruler), FadeIn(title),FadeIn(ticks), FadeIn(baseline))
        play(2,.78, FadeIn(params))
        play(2,.97, Create(interval),FadeIn(flash))

        begin(3)
        pills = VGroup(*(make_token_pill(w, HEAD_PLUM) for w in "风吹过桥"))
        for p,x in zip(pills,(-4.65,-1.55,1.55,4.65)):
            p.move_to((x,1.55,0))
        play(3,.17, FadeOut(VGroup(title,params,ruler,ticks,baseline,interval,flash,o)))
        play(3,.39, *(ReplacementTransform(VGroup(n,v),p) for n,v,p in zip(names,outputs,pills)))
        teaser = label("下一集 · 二维示意",22,MUTED).move_to((-5.05,2.52,0))
        play(3,.53, ReplacementTransform(example,teaser), pills[0].animate.shift(DOWN*.65),
             pills[-1].animate.shift(DOWN*.65))
        rings, arrows = VGroup(), VGroup()
        for pill,color in ((pills[0],QUERY_BLUE),(pills[3],KEY_AMBER)):
            ring = Circle(radius=.74,color=RULE_LINE,stroke_width=1.5).next_to(pill,DOWN,buff=.25)
            origin = ring.get_center()
            rings.add(ring,Dot(origin,radius=.045,color=MUTED))
            arrows.add(Arrow(origin,origin+RIGHT*.72,buff=0,color=color,stroke_width=4))
        end_title = label("EP 03 · RoPE",38,INK,MONO_FONT).move_to((0,-.58,0))
        play(3,.68, FadeIn(rings), *(Create(a) for a in arrows))
        play(3,.94, *(Rotate(a,angle=theta,about_point=a.get_start())
                     for a,theta in zip(arrows,(.65,2.60))),FadeIn(end_title))
        self.wait_until(scene_duration)
