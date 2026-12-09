"""DPO's implicit reward, measured win rates, and the scope of the comparisons."""
import json
from pathlib import Path

from manim import (
    Arrow, Circle, Create, DashedLine, Dot, DOWN, FadeIn, FadeOut, GrowFromEdge,
    LaggedStart, LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT,
    RoundedRectangle, SurroundingRectangle, Text, Transform, TransformFromCopy,
    UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER,
    MUTED, PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene05ScopeAndState(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_scope_and_state")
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

        def label(value, size=25, color=INK):
            return Text(value, font=SANS_FONT, font_size=size, color=color)

        def math(value, size=38, color=INK):
            return MathTex(value, font_size=size, color=color)

        def tab(obj, color=MUTED):
            box = SurroundingRectangle(obj, buff=.16, corner_radius=.08,
                                       color=color, stroke_width=1.5,
                                       fill_color=PAPER_BG, fill_opacity=1)
            return VGroup(box, obj)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 08", "适用边界")
        badge = make_paper_badge("Rafailov et al., 2023").shift(LEFT*.24 + UP*.14)
        divider = Line((-1.95, 2.78, 0), (-1.95, -1.97, 0), color=RULE_LINE, stroke_width=1.4)

        begin(0)
        sample = label("示例", 23, MUTED).move_to((-5.83, 2.47, 0))
        rows, tracks = VGroup(), VGroup()
        colors = (VALUE_GREEN, ACCENT_RED)
        for key, y, p, color in zip(("w", "l"), (1.20, -.46), (.75, .25), colors):
            rows.add(math("y_"+key, 36, color).move_to((-5.86, y, 0)))
            origin = (-5.32, y, 0)
            base = Line(origin, (-2.49, y, 0), color=RULE_LINE, stroke_width=2)
            bar = Line(origin, (-5.32+2.83*p, y, 0), color=color, stroke_width=9)
            ref = DashedLine((-5.32, y-.18, 0), (-5.32+2.83*.5, y-.18, 0),
                             color=KEY_AMBER, stroke_width=3, dash_length=.09)
            value = math(f"{p:.2f}", 25, color).next_to(bar, UP, buff=.12)
            tracks.add(VGroup(base, bar, ref, value))
        fixed = math(r"\pi_{\rm ref}\ {\rm fixed},\quad\beta>0", 32, KEY_AMBER).move_to((2.27, 2.45, 0))
        self.add(sample, rows, tracks, fixed, divider, badge)
        ratios = [rf"\frac{{\pi_\theta(y_{k}\mid x)}}{{\pi_{{\rm ref}}(y_{k}\mid x)}}" for k in ("w", "l")]
        terms = VGroup(*(math(r, 36, c).move_to((2.25, y, 0)) for r,c,y in zip(ratios,colors,(1.2,-.46))))
        play(0, .24, *(ReplacementTransform(a,b) for a,b in zip(tracks,terms)))
        logs = VGroup(*(math(r"\log "+r, 36, c).move_to(t) for t,r,c in zip(terms,ratios,colors)))
        play(0, .43, *(ReplacementTransform(a,b) for a,b in zip(terms,logs)))
        diff = MathTex(r"\log "+ratios[0], "-", r"\log "+ratios[1], font_size=34,color=INK)
        diff[0].set_color(colors[0])
        diff[2].set_color(colors[1])
        diff.move_to((2.24,.65,0))
        play(0,.61, ReplacementTransform(logs[0],diff[0]), ReplacementTransform(logs[1],diff[2]), FadeIn(diff[1]))
        margin = MathTex(r"\Delta_\theta=\beta\left[", r"\log "+ratios[0], "-", r"\log "+ratios[1],r"\right]",font_size=33,color=INK)
        margin[1].set_color(colors[0])
        margin[3].set_color(colors[1])
        margin.move_to(diff)
        play(0,.77, ReplacementTransform(diff,margin))
        identities = VGroup(*(tab(label(name,26,c),c).move_to((-3.38,y,0)) for name,c,y in zip(("DPO","PPO"),colors,(1.2,-.46))))
        check = math(r"\checkmark",32,VALUE_GREEN).next_to(identities[0],LEFT)
        source = label("Table 6",24,MUTED).move_to(sample)
        loss = math(r"\ell=-\log\sigma(\Delta_\theta)",38).move_to((2.24,-1.1,0))
        play(0,1, ReplacementTransform(sample,source),FadeIn(identities),FadeIn(check),FadeIn(loss))

        begin(1)
        page = tab(label("Table 6",26)).move_to((-4.24,2.35,0))
        prompt = tab(math("x",37,QUERY_BLUE),QUERY_BLUE).move_to((-5.68,.55,0))
        leaves = VGroup(*(math("y_"+k,31,c).move_to((-3.12,y,0)) for k,c,y in zip(("w","l"),colors,(1.10,0))))
        branches = VGroup(*(Line(prompt.get_right(),leaf.get_left()+LEFT*.13,color=c,stroke_width=2) for c,leaf in zip(colors,leaves)))
        tick = check.copy().scale(.8).next_to(leaves[0],RIGHT,buff=.09)
        context = label("Fig. 2   /   TL;DR",29).move_to((2.18,2.48,0))
        judge = VGroup(label("GPT-4   ·   vs. reference",22,MUTED),math("T=0",30,KEY_AMBER)).arrange(RIGHT,buff=.42).move_to((2.18,1.84,0))
        play(1,.23,ReplacementTransform(source,page),ReplacementTransform(rows,leaves),ReplacementTransform(check,tick),
             FadeOut(identities),FadeIn(prompt),Create(branches),ReplacementTransform(fixed,context),
             ReplacementTransform(margin,judge),FadeOut(loss))
        axis = Line((-.33,-1.15,0),(5.91,-1.15,0),color=MUTED,stroke_width=2)
        ticks = VGroup()
        for p in (0,50,100):
            pt = axis.point_from_proportion(p/100)
            mark = Line(pt,pt+DOWN*.10,color=MUTED,stroke_width=2)
            ticks.add(mark,math(str(p)+r"\%",26,MUTED).next_to(mark,DOWN,buff=.09))
        play(1,.40, Create(axis),FadeIn(ticks))
        stats = VGroup()
        for frac,p,y,name,c in zip((.69,.96),(61,57),(.89,-.16),("DPO","PPO"),colors):
            bar = Rectangle(width=axis.width*p/100,height=.33,stroke_width=0,fill_color=c,fill_opacity=.88)
            bar.move_to((axis.get_left()[0],y,0),aligned_edge=LEFT)
            method = label(name,24).next_to(bar,LEFT,buff=.19)
            rate = math(r"\approx "+str(p)+r"\%",32,c).next_to(bar,RIGHT,buff=.15)
            play(1,frac,FadeIn(method),GrowFromEdge(bar,LEFT),FadeIn(rate))
            stats.add(bar,method,rate)

        begin(2)
        tasks = VGroup(*(tab(label(s,22,c),c) for s,c in zip(("情感","摘要","对话"),(MUTED,QUERY_BLUE,MUTED))))
        tasks.arrange(RIGHT,buff=.15).move_to((-4.20,-1.40,0))
        title = label("提示分布",31).move_to(context)
        baseline = Line((-1.28,-.92,0),(5.97,-.92,0),color=MUTED,stroke_width=2)
        play(2,.30,LaggedStart(*(FadeIn(t) for t in tasks),lag_ratio=.48),
             ReplacementTransform(context,title),FadeOut(judge),FadeOut(stats),FadeOut(ticks),Transform(axis,baseline))
        region = RoundedRectangle(width=4.1,height=1.48,corner_radius=.11,color=QUERY_BLUE,
                                  stroke_width=2,fill_color=QUERY_BLUE,fill_opacity=.06).move_to((.80,.35,0))
        training = label("训练覆盖",24,QUERY_BLUE).next_to(region,UP,buff=.17)
        points = VGroup(*(Dot((x,y,0),radius=.082,color=QUERY_BLUE) for x,y in ((-.86,.25),(-.16,.72),(.52,.14),(1.42,.49),(2.12,.36))))
        edges = VGroup(*(Line(a,b,color=QUERY_BLUE,stroke_width=1.7) for a,b in zip(points,points[1:])))
        edges.add(Line(points[-1],region.get_right(),color=QUERY_BLUE,stroke_width=1.7))
        play(2,.62,Create(region),FadeIn(training),Create(edges),FadeIn(points))
        new = VGroup(*(Circle(radius=.105,color=HEAD_PLUM,stroke_width=2.3).move_to((x,y,0)) for x,y in ((3.58,.21),(4.44,.8),(5.49,.35))))
        test = label("待检验",24,HEAD_PLUM).move_to((4.5,training.get_y(),0))
        play(2,.94,FadeIn(new),FadeIn(test))

        begin(3)
        post = tab(label("low-cal",37,QUERY_BLUE),QUERY_BLUE).move_to((-4.28,.43,0))
        caption = label("逐词更新",28).move_to((2.24,2.42,0))
        play(3,.18,ReplacementTransform(prompt,post),FadeOut(VGroup(leaves,branches,tick,page,tasks)),
             ReplacementTransform(title,caption),FadeOut(VGroup(axis,region,training,points,edges,new,test)))
        nodes = VGroup(*(tab(math(k,40,HEAD_PLUM),HEAD_PLUM).move_to((x,.43,0))
                         for k,x in zip((r"h_{t-2}",r"h_{t-1}",r"h_t"),(-.72,2.03,4.85))))
        arrows = VGroup(*(Arrow(a.get_right(),b.get_left(),buff=.10,color=MUTED,stroke_width=2.6)
                         for a,b in zip([post,*nodes[:2]],nodes)))
        for i,word in enumerate(("low","-","cal")):
            token = label(word,23,QUERY_BLUE).next_to(nodes[i],UP,buff=.25)
            play(3,.32+.15*i,Create(arrows[i]),TransformFromCopy(post[1],token),FadeIn(nodes[i]))
        update = math(r"h_{t-1}\longrightarrow h_t",39,HEAD_PLUM).move_to((3.47,-.80,0))
        play(3,.78,ReplacementTransform(arrows[-1],update))
        next_ep = tab(VGroup(label("EP09",23,MUTED),label("Mamba",32)).arrange(RIGHT,buff=.24))
        next_ep.move_to((-4.28,-1.45,0))
        play(3,.95,FadeIn(next_ep))
        self.wait_until(scene_duration)
