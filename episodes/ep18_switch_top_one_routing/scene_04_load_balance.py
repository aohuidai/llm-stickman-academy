"""From pre-capacity choices and mean probabilities to the auxiliary loss."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Circle, Create, DashedLine, DOWN, FadeIn, FadeOut, LEFT, Line,
    MathTex, PI, ReplacementTransform, RIGHT, Rotate, Text, TransformFromCopy,
    UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import AcademicScene, RULE_LINE, SANS_FONT
from episodes.ep18_switch_top_one_routing.switch_visuals import (
    AMBER, GREEN, MUTED, PLUM, RED, box, math, token,
)


class Scene04LoadBalance(AcademicScene):
    def construct(self):
        root = Path(__file__).parent
        audio_dir = root / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_load_balance")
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
        self.add_section_header("EP 18 / 04", "负载均衡")
        badge = make_paper_badge("Fedus et al., 2021 / Eq. 4-6").shift(LEFT*.20 + UP*.12)
        sample = Text("示例", font=SANS_FONT, font_size=22, color=MUTED).move_to((6, 2.77, 0))
        self.add(badge, sample)

        example = json.loads((root / "paper_brief.json").read_text("utf-8-sig"))["running_example"]
        prob = np.array(example["probabilities"], dtype=float)
        chosen = prob.argmax(axis=1)
        f = np.bincount(chosen) / len(prob)
        p = prob.mean(axis=0)
        xs = (-1.8, 1.8)
        unit = 1.35
        experts = VGroup(*(math(fr"E_{j+1}", x, .72) for j, x in enumerate(xs)))
        slots = VGroup(*(box(x, y, 1.5, .59) for x in xs for y in (-1.03, -.35)))
        capacity = VGroup(*(DashedLine((x-.91, 0, 0), (x+.91, 0, 0), color=RED)
                            for x in xs))
        labels = VGroup(*(token(i, xs[j], (-1.03, -.35, .32, -1.03)[i]) for i,j in enumerate(chosen)))
        markers = VGroup()
        for i,j in enumerate(chosen):
            target = labels[i].copy().move_to((xs[j]+(.8*(i-1) if j == 0 else 0), -.35, 0))
            ring = Circle(radius=.33, color=PLUM, fill_color=PLUM, fill_opacity=.15).move_to(target)
            markers.add(VGroup(ring, target))
        self.add(slots, capacity, labels, experts)
        begin(0)
        play(0, .36, labels[2].animate.set_color(RED))
        play(0, .86, FadeOut(slots), FadeOut(capacity),
             *(ReplacementTransform(a,b) for a,b in zip(labels, markers)))

        def bar(x, base, value, color):
            height = unit*value
            return VGroup(box(x, base+unit/2, .84, unit, color, .09),
                          box(x, base+height/2, .84, height, color, .66),
                          math(f"{value:.2f}", x+.99, base+.26, color))

        hard = VGroup(*(bar(x, 1, v, PLUM) for x,v in zip(xs,f)))
        soft = VGroup(*(bar(x, -.9, v, AMBER) for x,v in zip(xs,p)))
        hard_key = math("f_i", -4.7, 1.57, PLUM, 42)
        soft_key = math("P_i", -4.7, -.42, AMBER, 42)
        definition = math(r"f_i=\frac{1}{T}\sum_{x\in\mathcal B}\mathbf{1}\{\arg\max_j p_j(x)=i\}", 0,-2.16,PLUM,34)
        begin(1)
        play(1,.72, ReplacementTransform(VGroup(*markers[:3]),hard[0]),
             ReplacementTransform(markers[3],hard[1]), FadeIn(hard_key), FadeIn(definition))

        chips = VGroup(*(VGroup(box(x,1.56,1.44,.52,PLUM,.12),
                                math(f"{v:.2f}",x,1.56,PLUM)) for x,v in zip(xs,f)))
        rows = [.27-.47*i for i in range(4)]
        names = VGroup(*(token(i,-4.7,y) for i,y in enumerate(rows)))
        columns = VGroup(*(VGroup(*(VGroup(box(x,y,1.45,.41,AMBER,.09+.24*prob[i,j]),
                                    math(f"{prob[i,j]:.2f}",x,y,AMBER,29))
                                    for i,y in enumerate(rows))) for j,x in enumerate(xs)))
        mean_def = math(r"P_i=\frac{1}{T}\sum_{x\in\mathcal B}p_i(x)",0,-2.16,AMBER,35)
        begin(2)
        play(2,.31, *(ReplacementTransform(a,b) for a,b in zip(hard,chips)),
             ReplacementTransform(definition,mean_def))
        play(2,.78, FadeIn(names), FadeIn(columns))
        averages = VGroup(*(math(fr"{prob[:,j].sum():.2f}/4={p[j]:.2f}",x,-.45,AMBER)
                            for j,x in enumerate(xs)))
        begin(3)
        play(3,.43, *(ReplacementTransform(a,b) for a,b in zip(columns,averages)), FadeOut(names))
        play(3,.88, *(ReplacementTransform(a,b) for a,b in zip(averages,soft)), FadeIn(soft_key))

        begin(4)
        play(4,.28, *(ReplacementTransform(a,b) for a,b in zip(chips,hard)), FadeOut(mean_def),
             hard_key.animate.set_x(-5.7), soft_key.animate.set_x(-5.7))
        areas, widths, heights = VGroup(), VGroup(), VGroup()
        for j,x in enumerate((-4.15,4.15)):
            rect = box(x,.30,unit*f[j],unit*p[j],PLUM,.38)
            corner = rect.get_corner(DOWN+LEFT)
            widths.add(Line(corner,rect.get_corner(DOWN+RIGHT),color=PLUM,stroke_width=5))
            heights.add(Line(corner,rect.get_corner(UP+LEFT),color=AMBER,stroke_width=5))
            areas.add(rect)
        upright = VGroup(*(w.copy().rotate(PI/2) for w in widths))
        play(4,.64, *(TransformFromCopy(hard[j][1],upright[j]) for j in range(2)),
             *(TransformFromCopy(soft[j][1],heights[j]) for j in range(2)))
        play(4,.94, *(Rotate(w,-PI/2) for w in upright))
        products = VGroup(*(math(f"{a*b:.2f}",r.get_x(),0,PLUM,38).next_to(r,DOWN,buff=.18)
                            for a,b,r in zip(f,p,areas)))
        begin(5)
        play(5,.65, FadeIn(areas), FadeIn(products))
        bracket = VGroup(Line((-4.15,-1.13,0),(-4.15,-1.43,0)),
                         Line((-4.15,-1.43,0),(4.15,-1.43,0)),
                         Line((4.15,-1.43,0),(4.15,-1.13,0))).set_color(MUTED)
        total = math("0.55",0,-1.13,PLUM)
        loss = math(r"L=\alpha N\sum_i f_i P_i=0.01\times2\times0.55=0.011",0,-2.2,size=36)
        begin(6)
        play(6,.45, Create(bracket), TransformFromCopy(products,total))
        play(6,.86, TransformFromCopy(total,loss))
        arrows = VGroup(*(Arrow((x,-1.85,0),(x,-.95,0),buff=0,color=GREEN,
                                stroke_width=3) for x in xs))
        grads = VGroup(*(math(f"{.01*2*v:.3f}",x+.83,-1.39,GREEN) for x,v in zip(xs,f)))
        stops = VGroup(*(Line((x-.44,.94,0),(x+.44,.94,0),color=MUTED,stroke_width=4)
                          for x in xs))
        derivative = math(r"\partial L/\partial P_i=\alpha N f_i",0,-2.2,GREEN,37)
        begin(7)
        play(7,.25, FadeOut(bracket), FadeOut(total), ReplacementTransform(loss,derivative))
        play(7,.55, Create(arrows), FadeIn(grads), Create(stops))
        play(7,.96, FadeOut(VGroup(areas,products,heights,upright,derivative,arrows,grads,stops,
                                    hard_key,soft_key)),
             *(ReplacementTransform(a,b) for a,b in zip(hard,chips)),
             *(ReplacementTransform(a,b) for a,b in zip(soft,columns)), FadeIn(names))
        self.wait_until(scene_duration)
