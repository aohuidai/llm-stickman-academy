"""Replay five sampled arithmetic paths on a shared frequency scale."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Circle, Create, CubicBezier, DashedLine, Dot, DOWN, FadeIn, FadeOut,
    LEFT, Line, MathTex, MoveAlongPath, Rectangle, RIGHT, SurroundingRectangle,
    Text, Transform, UP, VGroup, VMobject, Write,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def pt(x, y):
    return np.array([x, y, 0.])


def tex(value, size=34, color=INK):
    return MathTex(value, font_size=size, color=color)


def label(value, size=21):
    return Text(value, font=SANS_FONT, font_size=size, color=MUTED)


class Scene04RunningVote(AcademicScene):
    def construct(self):
        episode = Path(__file__).parent
        audio_dir = episode / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_04_running_vote")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *anims):
            b = beats[i]
            self.play_timed(b["start"] + fraction * (b["end"] - b["start"]), *anims)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 28", "依序计票")
        badge = make_paper_badge("Wang et al. (2022)").shift(LEFT*.24 + UP*.13)
        pencils = VGroup(*(Line(pt(i*.09, 0), pt(i*.09, .30), color=KEY_AMBER,
                                stroke_width=2.8) for i in range(8)))
        sleeve = Rectangle(width=.73, height=.15, stroke_color=MUTED, stroke_width=1.4,
                           fill_color=CARD_BG, fill_opacity=1).align_to(pencils, DOWN)
        sleeve.set_x(pencils.get_x())
        crate = VGroup(pencils, sleeve)
        problem = VGroup(label("示例"), *(crate.copy() for _ in range(3)), tex("-5", 33))
        problem.arrange(RIGHT, buff=.14).move_to(pt(-6.32, 2.69), aligned_edge=LEFT)
        greedy = VGroup(Circle(.23, color=KEY_AMBER, stroke_width=2),
                        tex("9", 27, KEY_AMBER)).move_to(pt(6.04, 2.70))
        greedy_name = label("贪心").next_to(greedy, LEFT, buff=.16)
        self.add_to_stage(problem, greedy, greedy_name, badge)

        example = json.loads((episode / "paper_brief.json").read_text("utf-8-sig"))["running_example"]
        replay = example["sample_replay"]
        colors = (ACCENT_RED, VALUE_GREEN)
        ys = (1.14, -.36)
        zero, unit = 1.77, 3.68
        timeline = [pt(-3.32, 1.37 - .67*i) for i in range(len(replay))]
        axis = Line(timeline[0], timeline[-1], color=HEAD_PLUM, stroke_width=1.6)
        entries, dots, slots, rows = [], [], [], []
        counts = [0, 0]
        for sample, pos in zip(replay, timeline):
            row = example["bucket_order"].index(sample["answer"])
            rows.append(row)
            slots.append(pt(-.58 + .35*counts[row], ys[row]))
            counts[row] += 1
            expr = example["paths"][sample["path"]].replace("×", r"\times ")
            entries.append(VGroup(tex(str(sample["i"]), 25, HEAD_PLUM).move_to(pt(-6.1, pos[1])),
                                  tex(expr, 32).next_to(pos, LEFT, buff=.27),
                                  Circle(.07, color=HEAD_PLUM, stroke_width=1.3,
                                         fill_color=PAPER_BG, fill_opacity=1).move_to(pos)))
            dots.append(Dot(slots[-1], radius=.101, color=colors[row]).set_z_index(4))

        def bar(row, count, total):
            width = unit*count/total if total else 0
            return Rectangle(width=max(.001, width), height=.25, stroke_width=0,
                             fill_color=colors[row], fill_opacity=float(count > 0)
                             ).move_to(pt(zero + width/2, ys[row]))

        def fraction(row, n, m):
            x = zero + (unit*n/m if m else 0)
            value = tex(rf"\frac{{{n}}}{{{m}}}", 32, colors[row])
            # Lift the label clear of the unfilled portion of the ruler.
            return value.move_to(pt(x+.31, ys[row]+.38))

        bars, fractions = [], []
        self.add_to_stage(axis, *entries[:3], *dots[:3])
        for j, (y, initial) in enumerate(zip(ys, (1, 2))):
            cup = VMobject().set_points_as_corners([pt(-.87,y+.23), pt(.47,y+.23),
                         pt(.47,y-.23), pt(-.87,y-.23)]).set_stroke(colors[j], 2.6)
            key = tex(str(example["bucket_order"][j]), 36, colors[j]).next_to(cup, UP, buff=.08)
            track = Rectangle(width=unit, height=.25, stroke_width=.9, stroke_color=RULE_LINE,
                              fill_color=CARD_BG, fill_opacity=1).move_to(pt(zero+unit/2, y))
            bars.append(bar(j, initial, 3))
            fractions.append(fraction(j, initial, 3))
            self.add_to_stage(cup, key, track, bars[j], fractions[j])
        self.add_to_stage(label("到达顺序").move_to(pt(-4.65, 2.05)),
                          label("答案桶").move_to(pt(-.22, 2.05)),
                          tex(r"N(a)/m", 33).move_to(pt(3.52, 2.22)))
        begin(0)
        play(0, 1, *(d.animate.move_to(p) for d,p in zip(dots[:3],timeline)),
             *(Transform(b, bar(j,0,0)) for j,b in enumerate(bars)),
             *(FadeOut(f) for f in fractions))
        tie_x = zero + unit/2
        tie = DashedLine(pt(tie_x, ys[1]-.18), pt(tie_x, ys[0]+.18),
                         color=MUTED, dash_length=.09, stroke_width=1.8)
        paths = VGroup()
        for i, sample in enumerate(replay, 1):
            begin(i)
            k = i-1
            pos, end, row = timeline[k], slots[k], rows[k]
            route = CubicBezier(pos, pos+RIGHT*1.15, end-1.1*RIGHT, end)
            route.set_stroke(colors[row], 1.6, .55).set_z_index(-1)
            paths.add(route)
            if i > 3:
                dots[k].move_to(pos)
                play(i,.20, FadeIn(entries[k]), FadeIn(dots[k]))
            play(i,.53, Create(route), MoveAlongPath(dots[k], route))
            updates = []
            for j,n in enumerate(sample["votes"]):
                updates.append(Transform(bars[j], bar(j,n,i)))
                target = fraction(j,n,i)
                if i == 1:
                    fractions[j] = target
                    updates.append(FadeIn(target))
                else:
                    updates.append(Transform(fractions[j], target))
            if i in (2,4):
                updates.append(Create(tie))
            elif i in (3,5):
                updates.append(FadeOut(tie))
            play(i,.87,*updates)
        ring = Circle(.18,color=VALUE_GREEN,stroke_width=3).move_to(pt(zero+.6*unit,ys[1]))
        play(5,1,Create(ring))

        begin(6)
        winner = tex("19", 36, VALUE_GREEN).move_to(pt(3.97,-1.58))
        frame = SurroundingRectangle(winner, color=VALUE_GREEN, buff=.13, stroke_width=2.5)
        aggregate = label("票选").next_to(frame, LEFT, buff=.16)
        greedy_target = pt(1.37,-1.58)
        play(6,.59,Transform(ring,frame), FadeIn(winner), FadeIn(aggregate),
             greedy.animate.move_to(greedy_target),
             greedy_name.animate.next_to(greedy_target+LEFT*.23, LEFT, buff=.16))
        # Separate callouts below the evidence, drawn after the baseline has moved.
        source_a = CubicBezier(slots[0]+DOWN*.24,pt(-1.7,.16),pt(-1.1,-1.57),
                               greedy_name.get_left()-RIGHT*.09)
        source_b = Line(pt(zero+.6*unit,ys[1]-.16),frame.get_top()+UP*.07)
        sources = VGroup(source_a.set_stroke(KEY_AMBER,1.8),source_b.set_stroke(VALUE_GREEN,1.8))
        play(6,1,Create(sources))
        begin(7)
        formula = tex(r"\underset{a}{\arg\max}\, N(a)=19",36).move_to(pt(-.45,-2.29))
        highlights = VGroup(*(Circle(.145,color=VALUE_GREEN,stroke_width=2).move_to(d)
                              for d,row in zip(dots,rows) if row == 1))
        play(7,.38,FadeOut(paths), FadeOut(sources))
        play(7,1,Write(formula),Create(highlights))
        self.wait_until(scene_duration)
