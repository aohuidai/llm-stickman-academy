"""Compare calibration residuals, then the measured WikiText2 perplexities."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Create, DashedLine, Dot, FadeIn, FadeOut, LaggedStart,
    LEFT, Line, MathTex, ReplacementTransform, Square,
    SurroundingRectangle, Text, TransformFromCopy, UP, VGroup, VMobject,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, INK, KEY_AMBER, MUTED, QUERY_BLUE, RULE_LINE,
    SANS_FONT, VALUE_GREEN,
)
from episodes.ep24_gptq_weight_quantization.figures import matrix


def label(value, x, y, color=INK, size=26):
    return Text(value, font=SANS_FONT, font_size=size, color=color).move_to((x, y, 0))


def formula(value, x, y, color=INK, size=34):
    return MathTex(value, color=color, font_size=size).move_to((x, y, 0))


def segment(x1, y1, x2, y2, color=RULE_LINE, width=2):
    return Line((x1, y1, 0), (x2, y2, 0), color=color, stroke_width=width)


class Scene05ResidualCheck(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_05_residual_check")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            b = beats[i]
            self.play_timed(b["start"] + fraction * (b["end"] - b["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 24 / 05", "从残差到困惑度")
        badge = make_paper_badge("Frantar et al. · GPTQ").shift(LEFT*.25 + UP*.10)
        brief = json.loads(Path(__file__).with_name("paper_brief.json").read_text("utf8"))
        ex, measured = brief["running_example"], brief["measured"]
        w, x = np.array(ex["W"]), np.array(ex["X"])
        red, green, blue = ACCENT_RED, VALUE_GREEN, QUERY_BLUE
        colors = [red, green]
        quantized = [np.array(ex[k]) for k in ("RTN", "Q")]
        residuals = [(q-w) @ x for q in quantized]
        example = label("示例", -5.82, 2.62, KEY_AMBER)
        codebook = formula(r"\mathcal G=\{-1,0,1,2\}", 0, -1.72)
        weight = VGroup(formula("W", 0, 1.53, blue), matrix(w, 0, .42, blue))
        centers = [-4.05, 4.05]
        names = VGroup(*(label(name, cx, 1.53, c) for name, cx, c in
                         zip(("RTN", "GPTQ"), centers, colors)))
        qs = [matrix(q, cx, .42, c) for q, cx, c in zip(quantized, centers, colors)]
        begin(0)
        play(0, .30, FadeIn(example), FadeIn(badge), FadeIn(weight), FadeIn(codebook),
             FadeIn(names[1]), FadeIn(qs[1]))
        play(0, .82, TransformFromCopy(weight[1], qs[0]), FadeIn(names[0]))

        inputs = VGroup(formula("X", 0, 1.53, blue), matrix(x, 0, .42, blue))
        arrows = VGroup(*(Arrow((sign*1.57,.42,0), (sign*2.47,.42,0),
                                buff=.04, color=blue, stroke_width=2) for sign in (-1, 1)))
        definition = formula(r"R=QX-WX", 0, -1.72)
        rs = [matrix(r.round(2), cx, .42, c) for r, cx, c in zip(residuals, centers, colors)]
        begin(1)
        play(1, .35, ReplacementTransform(weight, inputs), Create(arrows),
             ReplacementTransform(codebook, definition))
        play(1, .85, *(ReplacementTransform(q, r) for q, r in zip(qs, rs)))

        axes, pins = VGroup(), [VGroup(), VGroup()]
        columns = [-3.55, -1.45, .65]
        for j, cx in enumerate(columns):
            axes.add(formula(f"x_{j+1}", cx, 2.20, MUTED, 30))
        for i, y in enumerate((1.02, -1.03)):
            axes.add(formula(f"R_{{{i+1},:}}", -5.83, y))
            for v in (-.8, 0, .8):
                yy = y + v
                axes.add(segment(-4.50, yy, 1.85, yy, MUTED if v == 0 else RULE_LINE,
                                 2 if v == 0 else 1),
                         formula(f"{v:g}", -4.87, yy, MUTED, 22))
            for j, cx in enumerate(columns):
                for k, (r, c) in enumerate(zip(residuals, colors)):
                    px = cx + (-.17 if k == 0 else .17)
                    tip = y + r[i, j]
                    pin = VGroup(Dot((px,tip,0), radius=.07, color=c))
                    if abs(tip-y) > 1e-8:
                        pin.add_to_back(segment(px,y,px,tip,c,4))
                    pins[k].add(pin)

        begin(2)
        play(2, .23, FadeOut(inputs), FadeOut(arrows), *(FadeOut(r) for r in rs),
             names[0].animate.move_to((3.9,.96,0)), names[1].animate.move_to((3.9,-1.05,0)),
             definition.animate.move_to((4,2.2,0)))
        play(2, .43, Create(axes))
        # Grow each signed stem from its own zero; zero residuals retain a dot.
        for group in pins:
            for n, pin in enumerate(group):
                pin.save_state()
                zero = 1.02 if n < len(columns) else -1.03
                pin.stretch(.001, 1, about_point=np.array([0, zero, 0]))
        play(2, .88,
             LaggedStart(*(pin.animate.restore() for pair in zip(*pins) for pin in pair), lag_ratio=.07))

        values = VGroup(formula("-0.40", -.06,.52,red,26), formula("+0.60", 1.37,1.65,green,26))
        box = SurroundingRectangle(VGroup(pins[0][2], pins[1][2], values),
                                   color=KEY_AMBER, buff=.09, stroke_width=2)
        begin(3)
        play(3, .52, Create(box), FadeIn(values))

        totals = VGroup(*(formula(f"{np.sum(r*r):.2f}", 3.9, y, c, 43)
                          for r,y,c in zip(residuals,(.35,-1.66),colors)))
        norm = formula(r"\|R\|_F^2=\sum_{ij}R_{ij}^2", 4, 2.18)
        begin(4)
        play(4, .25, FadeOut(box), FadeOut(values), ReplacementTransform(definition,norm))
        play(4, .78, *(TransformFromCopy(p,t) for p,t in zip(pins,totals)))

        title = label("Table 3   /   OPT-175B   ·   WikiText2", -2.55, 2.47, INK, 30)
        metric = label("PPL", 4.94, 2.47, MUTED)
        def xpos(value):
            return -3.65 + 2.61*(value-8)

        rows = (1.28,.12,-1.04)
        chart = VGroup()
        points, diffs = [], VGroup()
        baseline = measured["FP16"]
        for i,(method,key,c,y) in enumerate(zip(("FP16","GPTQ · 4 bit","RTN · 4 bit"),
                ("FP16","GPTQ_4bit","RTN_4bit"),(blue,green,red),rows)):
            chart.add(label(method,-5.03,y,c,23), segment(xpos(8),y,xpos(11),y))
            for tick in range(8,12):
                px = xpos(tick)
                chart.add(segment(px,y-.06,px,y+.06,MUTED))
                if i == 2:
                    chart.add(formula(str(tick),px,y-.35,MUTED,25))
            val = measured[key]
            px = xpos(val)
            points.append(VGroup(Dot((px,y,0),radius=.085,color=c),formula(f"{val:.2f}",px,y+.34,c)))
            if i:
                diffs.add(VGroup(segment(xpos(baseline),y,px,y,c,4),
                                 formula(f"{val-baseline:+.2f}",5.28,y,c)))
        guide = DashedLine((xpos(baseline),1.38,0),(xpos(baseline),-1.18,0),
                           color=blue,stroke_width=1.8)
        begin(5)
        play(5,.22,FadeOut(VGroup(example, axes,*pins,names,norm,totals)))
        play(5,.45,FadeIn(title),FadeIn(metric))
        play(5,.90,Create(chart),Create(guide),FadeIn(points[0]))
        begin(6)
        for i in (1,2):
            play(6,.42*i,TransformFromCopy(points[0][0],points[i][0]),
                 FadeIn(points[i][1]),Create(diffs[i-1]))

        begin(7)
        play(7,.20,FadeOut(VGroup(chart,guide,*points,diffs,title,metric,badge)))
        teaser = label("EP25 · InstructGPT",-4.43,2.43,blue,29)
        prompt = label("同一提示",-3.45,.1,INK,34)
        answers, links, choices = VGroup(), VGroup(), VGroup()
        for name,y in (("回答 A",1.06),("回答 B",-.86)):
            answers.add(label(name,1.65,y))
            links.add(Arrow((-2.2,.1,0),(.78,y,0),color=MUTED,buff=.10,stroke_width=2))
            choices.add(Square(side_length=.48,color=MUTED,stroke_width=2).move_to((3.45,y,0)))
        tick = VMobject(color=green,stroke_width=4).set_points_as_corners([
            (3.28,-.86,0),(3.41,-.98,0),(3.64,-.70,0)])
        play(7,.44,FadeIn(teaser),FadeIn(prompt))
        play(7,.71,Create(links),FadeIn(answers),Create(choices))
        play(7,.87,Create(tick))
        self.wait_until(scene_duration)

