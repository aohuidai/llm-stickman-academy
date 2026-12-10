"""Warm-up by optimizer step, then IWSLT translation BLEU by epoch."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, GrowFromCenter,
    LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT,
    Succession, Text, Transform, TransformFromCopy, UP, VGroup, linear,
)

from academy_ui.components import make_paper_badge, make_prob_bars
from academy_ui.theme import (
    AcademicScene, CARD_BG, INK, KEY_AMBER, MONO_FONT, MUTED, QUERY_BLUE,
    RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def label(value, x, y, size=23, color=INK, font=SANS_FONT):
    return Text(value, font=font, font_size=size, color=color).move_to((x, y, 0))


def math(tex, x, y, size=31, color=INK):
    return MathTex(tex, font_size=size, color=color).move_to((x, y, 0))


def line(x1, y1, x2, y2, color=MUTED, width=1.6):
    return Line((x1, y1, 0), (x2, y2, 0), color=color, stroke_width=width)


def panel(width, height, x, y):
    return Rectangle(width=width, height=height, color=RULE_LINE, stroke_width=1.4,
                     fill_color=CARD_BG, fill_opacity=.74).move_to((x, y, 0))


class Scene05WarmupCurves(AcademicScene):
    def construct(self):
        episode = Path(__file__).parent
        audio_dir = episode / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_warmup_curves")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        data = json.loads((episode / "paper_brief.json").read_text("utf-8-sig"))["training"]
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
        self.add_section_header("EP 26 / 05", "预热与翻译得分")
        badge = make_paper_badge("Xiong et al., 2020").shift(LEFT*.28 + UP*.15)
        left = panel(3.9, 4.52, -4.35, .24)
        right = panel(8.15, 4.52, 2.175, .24)
        title = label("学习率预热", -4.35, 1.98, 29)
        axes = VGroup(line(-5.85, -.95, -2.8, -.95), line(-5.85, -.95, -5.85, 1.13),
                      label("step", -3.01, -1.57, 19), math("4000", -2.99, -1.19, 23),
                      math(r"\eta", -6.05, 1.06, 27))
        slope = line(-5.85, -.95, -2.99, .68, KEY_AMBER, 4)
        first = Dot(slope.point_from_proportion(1/4000), radius=.06, color=KEY_AMBER)
        peak = Dot(slope.get_end(), radius=.076, color=KEY_AMBER)
        first_value = math(r"\eta_1=1.25\times10^{-7}", -4.54, -.36, 24, KEY_AMBER)
        formula = math(r"\eta_t=0.0005\,t/4000", -4.29, 1.34, 28)
        begin(0)
        self.add(left, title, axes, badge)
        play(0, .26, GrowFromCenter(first), TransformFromCopy(first, first_value))
        play(0, .87, FadeOut(first_value), Create(slope), FadeIn(formula))
        play(0, 1, GrowFromCenter(peak))

        legend = VGroup(label("德英翻译", -4.35, 1.78, 30),
                        math(r"\eta_{\max}=0.0005", -4.35, .98))
        for y, name, dashed in ((.02, "预热", False), (-.79, "无预热", True)):
            cls = DashedLine if dashed else Line
            legend.add(cls((-5.82,y,0), (-4.83,y,0), color=INK, stroke_width=3),
                       label(name, -3.84, y, 25))
        def point(epoch, score):
            return np.array([-1.19 + (epoch-1)*.414, -1.27 + score*.0855, 0])

        chart = VGroup()
        for score in (0, 9, 18, 27, 36):
            p = point(1, score)
            chart.add(Line(p, point(15, score), color=RULE_LINE, stroke_width=1),
                      label(str(score), -1.54, p[1], 17))
        chart.add(Line(point(1,0), point(1,36), color=MUTED, stroke_width=1.8),
                  label("BLEU", -.99, 2.17, 21), label("Epochs", 5.45, -1.54, 20))
        for epoch in (1, 4, 8, 12, 15):
            p = point(epoch,0)
            chart.add(Line(p, p+DOWN*.07, color=MUTED), label(str(epoch), p[0], -1.55, 17))
        fig = label("FIG. 2(a)", 5.25, 2.16, 18, MUTED, MONO_FONT)
        begin(1)
        play(1, .38, ReplacementTransform(VGroup(title, axes, slope, first, peak, formula), legend))
        play(1, 1, FadeIn(right), FadeIn(chart), FadeIn(fig))

        def trace(key, color, dashed=False):
            vertices = [point(e, s) for e, s in zip(data["epochs"], data[key])]
            parts = VGroup(Dot(vertices[0], radius=.033, color=color))
            for a, b in zip(vertices, vertices[1:]):
                edge = (DashedLine(a,b,dash_length=.085,dashed_ratio=.56) if dashed else Line(a,b))
                parts.add(edge.set_stroke(color, 2.8), Dot(b,radius=.033,color=color))
            return parts

        def draw(curve):
            return Succession(*(Create(piece) for piece in curve), rate_func=linear)

        post = trace("fig2a_post_4000", KEY_AMBER)
        low = trace("fig2a_post_without", KEY_AMBER, True)
        identity = label("Post-LN", -4.35, -1.52, 22, KEY_AMBER)
        begin(2)
        play(2, 1, draw(post), draw(low), FadeIn(identity))

        def guide(epoch):
            return DashedLine(point(epoch,0), point(epoch,36), dash_length=.08,
                              color=MUTED, stroke_width=1.4).set_z_index(1)

        def endpoints(curves, colors):
            return VGroup(*(Dot(c[-1].get_center(), radius=.066, color=color).set_z_index(2)
                            for c,color in zip(curves,colors)))

        cursor = guide(15)
        dots = endpoints((post,low), (KEY_AMBER,KEY_AMBER))
        values = VGroup(*(math(tex,5.44,p.get_y(),27,KEY_AMBER) for tex,p in
                          zip((r"\approx33.22",r"\approx4.91"),dots)))
        begin(3)
        play(3, .45, Create(cursor))
        play(3, .89, FadeIn(dots), FadeIn(values))
        baseline = trace("fig4b_post_4000", KEY_AMBER)
        pre = trace("fig4b_pre_without", QUERY_BLUE, True)
        begin(4)
        play(4, .23, FadeOut(VGroup(low,post,dots,values,cursor,identity)),
             Transform(fig,label("FIG. 4(b)",5.25,2.16,18,MUTED,MONO_FONT)),
             legend[2].animate.set_color(KEY_AMBER), legend[4].animate.set_color(QUERY_BLUE),
             Transform(legend[3],label("Post · 预热",-3.72,.02,22,KEY_AMBER)),
             Transform(legend[5],label("Pre · 无预热",-3.72,-.79,22,QUERY_BLUE)))
        play(4, 1, draw(baseline), draw(pre))

        schedule = VGroup(label("Pre-LN", -4.35, 1.88, 30, QUERY_BLUE),
                          math(r"\eta", -5.91, 1.18),
                          line(-5.72,-1.08,-2.84,-1.08), line(-5.72,-1.08,-5.72,1.17),
                          math("0.0005",-5.02,.86,25), math("0.00005",-3.53,-.54,25),
                          label("epoch",-3.12,-1.49,19), math("8",-4.37,-1.36,23))
        step = VGroup(line(-5.71,.62,-4.37,.62,QUERY_BLUE,4),
                      line(-4.37,.62,-4.37,-.91,QUERY_BLUE,4),
                      line(-4.37,-.91,-2.93,-.91,QUERY_BLUE,4))
        cursor = guide(8)
        def callout(curve, tex, y, color):
            anchor = curve[-1].get_center()
            target = math(tex,5.44,y,24,color)
            return VGroup(Line(anchor, target.get_left()+LEFT*.06, color=color, stroke_width=1.5),target)
        tags = VGroup(callout(pre,r"\mathrm{Pre}",1.73,QUERY_BLUE),
                      callout(baseline,r"\mathrm{Post}",.97,KEY_AMBER))
        begin(5)
        play(5,.41,ReplacementTransform(legend,schedule),Create(cursor),FadeIn(tags))
        play(5,.91,Succession(*(Create(s) for s in step)))
        final_tags = VGroup(callout(pre,r"\approx33.41",1.76,QUERY_BLUE),
                            callout(baseline,r"\approx33.22",.84,KEY_AMBER))
        # Retain both architecture names beside the independently read endpoints.
        for tag, name, color in zip(final_tags, ("Pre","Post"), (QUERY_BLUE,KEY_AMBER)):
            tag.add(label(name,tag[1].get_x(),tag[1].get_y()-.29,17,color))
        head = label("预测头",-4.35,-1.30,25)
        post_eq = math(r"\mathrm{LN}(x+F(x))",-4.35,1.34,33,KEY_AMBER)
        pre_eq = math(r"x+F(\mathrm{LN}(x))",-4.35,.48,33,QUERY_BLUE)
        norm = math(r"\downarrow\ \mathrm{Final\ LN}",-4.35,-.12,25,QUERY_BLUE)
        merge = VGroup(line(-5.93,1.34,-6.02,1.34,KEY_AMBER),
                       line(-6.02,1.34,-6.02,-.89,KEY_AMBER),
                       line(-6.02,-.89,-4.35,-.89,KEY_AMBER),
                       Arrow((-4.35,-.39,0),(-4.35,-1.06,0),buff=.03,color=MUTED,stroke_width=2))
        architecture = VGroup(post_eq,pre_eq,norm,merge,head)
        begin(6)
        play(6,.48,Transform(cursor,guide(15)),ReplacementTransform(VGroup(schedule,step),architecture))
        finals = endpoints((baseline,pre),(KEY_AMBER,QUERY_BLUE))
        play(6,.92,ReplacementTransform(tags,final_tags),FadeIn(finals))

        bars = make_prob_bars(["A","B","C"],[.52,.31,.17],width=2.95,height=1.42).move_to((-4.35,.23,0))
        teaser = label("EP 27 / 检索生成",2.13,1.91,27)
        rows = VGroup()
        links = VGroup()
        for k,y in enumerate((.83,-.37),1):
            rows.add(label(f"段落 {k}",-.99,y,22),math(r"p(y\mid x,z_%d)"%k,1.18,y,29),
                     math(r"w_%d"%k,3.39,y+.22,23,VALUE_GREEN))
            links.add(Arrow((-.38,y,0),(.36,y,0),buff=.05,color=MUTED,stroke_width=2),
                      Arrow((2.13,y,0),(4.72,.22,0),buff=.06,color=VALUE_GREEN,stroke_width=2))
        answer = VGroup(label("答案概率",5.32,.72,22),math(r"p(y\mid x)",5.32,.21,29),
                        math("?",5.32,-.59,44,VALUE_GREEN))
        begin(7)
        play(7,.32,FadeOut(VGroup(chart,fig,baseline,pre,cursor,final_tags,finals)),
             FadeOut(VGroup(post_eq,pre_eq,norm,merge)),head.animate.move_to((-4.35,1.55,0)))
        play(7,.57,TransformFromCopy(head,bars),FadeIn(teaser))
        play(7,.93,FadeIn(rows),LaggedStart(*(Create(a) for a in links),lag_ratio=.15),FadeIn(answer))
        self.wait_until(scene_duration)
