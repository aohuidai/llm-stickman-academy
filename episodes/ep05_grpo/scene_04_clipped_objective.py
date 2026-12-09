"""GRPO Eq. (3–4): from a sampled operator to the group objective."""
import json
from math import log
from pathlib import Path

from manim import (
    Arrow, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, LEFT, Line,
    MathTex, RIGHT, RoundedRectangle, SurroundingRectangle, Text, Transform,
    TransformFromCopy, UP, VGroup, VMobject, Write,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene04ClippedObjective(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_clipped_objective")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        def eq(tex, size=34, color=INK):
            return MathTex(tex, font_size=size, color=color)

        def tag(words, color=MUTED):
            return Text(words, font=SANS_FONT, font_size=21, color=color)

        def line(a, b, color=MUTED, width=1.5):
            return Line(a, b, color=color, stroke_width=width)

        grid = self.add_paper_backdrop(show_grid=True)
        for rule in grid:
            if rule.get_top()[1] < -2.90:
                rule.set_stroke(opacity=0)
            elif rule.get_bottom()[1] < -2.90:
                start = rule.get_start()
                start[1] = -2.90
                rule.put_start_and_end_on(start, rule.get_end())
        self.add_section_header("EP 05 / 04", "两种概率比，各管哪一项")
        badge = make_paper_badge("DeepSeekMath · Eq. (3–4)").shift(LEFT * .25 + UP * .12)
        title = VGroup(tag("示例"), eq(r"q", color=QUERY_BLUE),
                       eq(r"o_i\sim\pi_{\rm old}(\cdot\mid q)", color=QUERY_BLUE))
        title.arrange(RIGHT, buff=.32).move_to((-6.25, 2.67, 0), aligned_edge=LEFT)
        ys = (1.65, .70, -.25, -1.20)
        paths = [(r"16-3-4=9", "9", r"\times", "2=18"),
                 ("3+4=7", "(16-7)", r"\times", "2=18"),
                 ("16-3=13", "13", r"\times", "2=26"),
                 ("16-3-4=9", "9", "+", "2=11")]
        rows = VGroup()
        for i, ((prefix, n, op, rest), y) in enumerate(zip(paths, ys)):
            frame = RoundedRectangle(width=12.5, height=.77, corner_radius=.08,
                                     stroke_color=RULE_LINE, stroke_width=1,
                                     fill_color=CARD_BG, fill_opacity=.75).set_y(y)
            suffix = MathTex(n, op, rest, font_size=32, color=INK)
            suffix.move_to((-2.82, y, 0), aligned_edge=LEFT)
            sign = VALUE_GREEN if i < 2 else ACCENT_RED
            rows.add(VGroup(frame, eq(f"o_{i+1}", 27, QUERY_BLUE).move_to((-5.91,y,0)),
                            eq(prefix, 32).move_to((-5.43,y,0), aligned_edge=LEFT),
                            eq(r"\to", 27, MUTED).move_to((-3.19,y,0)), suffix,
                            eq("+1" if i < 2 else "-1", 30, sign).move_to((3.48,y,0))))
        selected = SurroundingRectangle(rows[0][4][1], buff=.045, color=VALUE_GREEN)
        fourth_mark = SurroundingRectangle(rows[3][4][1], buff=.045, color=ACCENT_RED)
        self.add(rows, selected, fourth_mark, title, badge)

        def sample(i, op, advantage, color):
            return VGroup(eq(f"o_{i}", 31, QUERY_BLUE), eq(r"9\;", 38), eq(op, 42, color),
                          eq(r"\hat A="+advantage, 32, color)).arrange(RIGHT, buff=.32
                          ).move_to((-3.40, 1.60, 0))

        def ruler(current, color):
            def pos(p):
                return (-5.65 + (p-.20)*10, .30, 0)
            axis = line(pos(.20), pos(.60))
            old, new = Dot(pos(.40), color=MUTED), Dot(pos(current), color=color)
            arrow = Arrow(old, new, buff=.11, color=color, stroke_width=3)
            labels = VGroup()
            for p, dot, name, c in ((.40, old, "旧策略", MUTED), (current, new, "当前", color)):
                labels.add(eq(f"{p:.2f}", 32, c).next_to(dot, UP, buff=.15),
                           tag(name, c).next_to(dot, DOWN, buff=.16))
            return VGroup(axis, arrow, old, new, labels)

        def ratio(negative=False):
            values = "0.28/0.40=0.70" if negative else "0.52/0.40=1.30"
            return eq(r"\rho="+values, 37).move_to((-3.55,-1.05,0))

        # Both surrogate plots use the same horizontal magnification.
        def xy(r, a, negative=False):
            return (.95+(r-.5)*4.75, -1.15+(a+(1.5 if negative else -.5))*2.65, 0)

        def axes(negative=False):
            lo = -1.5 if negative else .5
            base = xy(.5, lo, negative)
            g = VGroup(line(base, xy(1.56, lo, negative)),
                       line(base, xy(.5, lo+1.05, negative)),
                       eq(r"\rho", 29).move_to((6.15,-1.12,0)),
                       tag("目标贡献").move_to((1.03,1.97,0)))
            for x in (.8, 1.2):
                p = Dot(xy(x,lo,negative), radius=.025, color=MUTED)
                g.add(p, eq(f"{x:.1f}", 25).next_to(p, DOWN, buff=.10))
            for y in ((-1.2,-.8) if negative else (.8,1.2)):
                p = Dot(xy(.5,y,negative), radius=.025, color=MUTED)
                g.add(p, eq(f"{y:.1f}", 25).next_to(p, LEFT, buff=.08))
            return g

        def curve(points, color, negative=False):
            return VMobject().set_points_as_corners([xy(x,y,negative) for x,y in points]
                        ).set_stroke(color, width=4)

        def guide(r, a, neg=False):
            return DashedLine(xy(r,-1.5 if neg else .5,neg), xy(r,a,neg),
                              color=QUERY_BLUE, stroke_width=1.8, dash_length=.07)

        def footer(tex, color=INK):
            m = eq(tex, 32, color)
            m.scale(min(1, .56/m.height, 8.5/m.width))
            return m.move_to((-6.20,-2.25,0), aligned_edge=LEFT)

        begin(0)
        token = sample(1,r"\times","+1",VALUE_GREEN)
        scale = ruler(.52, VALUE_GREEN)
        quotient, graph = ratio(), axes()
        raw = curve([(.5,.5),(1.2,1.2),(1.5,1.5)], MUTED)
        marker = Dot(xy(1.30,1.30), radius=.075, color=VALUE_GREEN)
        dash = guide(1.30,1.30)
        f = footer(r"\rho=\pi_\theta(a\mid s)/\pi_{\rm old}(a\mid s),\quad s=(q,o_{i,<t})")
        play(0,.25,TransformFromCopy(rows[0][4][1],token), FadeOut(rows),
             FadeOut(selected), FadeOut(fourth_mark))
        play(0,.53,FadeIn(scale),Write(f))
        play(0,.77,Write(quotient),FadeIn(graph),Create(raw))
        play(0,1,Create(dash),FadeIn(marker))

        begin(1)
        thresholds = VGroup(*(DashedLine(xy(x,.5),xy(x,1.5),color=RULE_LINE,
                                  stroke_width=2) for x in (.8,1.2)))
        eps = eq(r"\epsilon=0.20", 30).move_to((4.74,1.98,0))
        pos = curve([(.5,.5),(1.2,1.2),(1.5,1.2)],VALUE_GREEN)
        point_label = eq("(1.30,1.20)",28,VALUE_GREEN).next_to(marker, UP, buff=.12)
        play(1,.38,Create(thresholds),FadeIn(eps),
             Transform(f,footer(r"L=\min(\rho,\mathrm{clip}(\rho,0.8,1.2))",VALUE_GREEN)))
        play(1,.78,Transform(raw,pos),marker.animate.move_to(xy(1.30,1.20)),
             Transform(dash,guide(1.30,1.20)))
        play(1,1,Write(point_label))

        begin(2)
        neg = curve([(.5,-.8),(.8,-.8),(1.5,-1.5)],ACCENT_RED,True)
        dest = Dot(xy(.7,-.8,True), radius=.075, stroke_color=ACCENT_RED,
                   stroke_width=3,fill_color=PAPER_BG,fill_opacity=1)
        play(2,.55,Transform(token,sample(4,"+","-1",ACCENT_RED)),
             Transform(scale,ruler(.28,ACCENT_RED)),Transform(quotient,ratio(True)),
             Transform(graph,axes(True)),Transform(raw,neg),Transform(marker,dest),
             Transform(dash,guide(.7,-.8,True)),Transform(point_label,
                 eq("(0.70,-0.80)",28,ACCENT_RED).next_to(dest,UP+RIGHT,buff=.09)),
             Transform(f,footer(r"L=\min(-\rho,-\mathrm{clip}(\rho,0.8,1.2))",ACCENT_RED)))
        ref = VGroup(tag("参考策略",HEAD_PLUM),line((0,0,0),(1.7,0,0),HEAD_PLUM),
                     eq(r"\pi_{\rm ref}",34,HEAD_PLUM)).arrange(RIGHT,buff=.22).move_to(scale)
        play(2,1,FadeOut(scale),FadeIn(ref))

        begin(3)
        u = eq(r"u=\frac{\pi_{\rm ref}(a\mid s)}{\pi_\theta(a\mid s)}",39,HEAD_PLUM).move_to(quotient)
        play(3,.08,FadeOut(VGroup(graph,raw,thresholds,eps,dash,marker,point_label)),
             Transform(quotient,u),FadeOut(f))
        def kp(x,y):
            return (.85+2.06*x,-1.12+2.50*y,0)
        kaxes = VGroup(line(kp(0,0),kp(2.45,0)),line(kp(0,0),kp(0,1.15)),
                      eq("u",30).move_to((6.12,-1.12,0)),
                      eq("1",26).move_to((2.91,-1.44,0)),
                      eq("0",26).move_to((.65,-1.31,0)))
        k = VMobject().set_points_smoothly([kp(j/100,j/100-log(j/100)-1)
                  for j in range(15,241, 1)]).set_stroke(HEAD_PLUM,4)
        estimate = eq(r"k(u)=u-\log u-1",33,HEAD_PLUM).move_to((3.5,1.87,0))
        expectation = footer(r"\mathbb E_{a\sim\pi_\theta(\cdot\mid s)}[k(u)]"
                             r"=D_{\rm KL}(\pi_\theta\Vert\pi_{\rm ref})",HEAD_PLUM)
        tangent = Dot(kp(1,0), color=HEAD_PLUM)
        play(3,.23,FadeIn(kaxes),Create(k),Write(estimate),FadeIn(tangent))
        play(3,.59,Write(expectation))

        terms = VGroup(eq(r"z_{i,t}=L_{i,t}",32),eq(r"-\beta\,k(u_{i,t})",32,HEAD_PLUM))
        terms.arrange(RIGHT,buff=.10).move_to((-6.20,-2.25,0),aligned_edge=LEFT)
        # Carry the per-token deduction into each response, then reduce across responses.
        play(3,.72,FadeOut(VGroup(token,ref,quotient,kaxes,k,tangent,expectation)),
             Transform(estimate,terms[1]),FadeIn(terms[0]),FadeIn(rows))
        means = VGroup(*(eq(r"\bar z_"+str(i+1)+r"=\frac{1}{|o_"+str(i+1)+
                         r"|}\sum_t z_{"+str(i+1)+r",t}",26).move_to((1.7,y,0))
                         for i,y in enumerate(ys)))
        for mean in means:
            mean.scale(min(1,.58/mean.height))
        play(3,.85,*(TransformFromCopy(row[4],m) for row,m in zip(rows,means)),
             *(row[0].animate.stretch_to_fit_width(9.65,about_edge=LEFT) for row in rows),
             *(FadeOut(row[5]) for row in rows))
        group_mean = eq(r"\frac14\sum_{i=1}^4\bar z_i",31,QUERY_BLUE).move_to((5.05,.23,0))
        play(3,.93,TransformFromCopy(means,group_mean))
        play(3,1,rows[3][0].animate.set_stroke(ACCENT_RED,2.6),
             rows[3][4][1].animate.set_color(ACCENT_RED))
        self.wait_until(scene_duration)
