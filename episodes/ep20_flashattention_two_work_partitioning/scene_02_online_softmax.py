"""Two query rows scanning two key/value tiles (Dao, Algorithm 1)."""
import json
from pathlib import Path

import numpy as np
from manim import (
    Arrow, Create, DashedVMobject, Dot, DOWN, FadeIn, FadeOut, LEFT, Line,
    MathTex, Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle,
    Text, Transform, TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def tex(value, x, y, color=INK, size=32):
    return MathTex(value, color=color, font_size=size).move_to((x, y, 0))


def pair(values, digits=2):
    return "(" + ",".join(f"{v:.{digits}f}" for v in values) + ")"


def box(w, h, x, y, color, fill=0.06):
    return Rectangle(width=w, height=h, stroke_width=1.4, color=color,
                     fill_color=color, fill_opacity=fill).move_to((x, y, 0))


class Scene02OnlineSoftmax(AcademicScene):
    def construct(self):
        directory = Path(__file__).parent
        audio_dir = directory / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_online_softmax")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        example = json.loads((directory / "paper_brief.json").read_text("utf-8-sig"))["example"]
        q, k, v = (np.array(example[key], dtype=np.float32) for key in ("Q", "K", "V"))
        scores = q[:2] @ k.T
        first, second = np.hsplit(scores, 2)
        m1 = first.max(axis=1)
        m2 = np.maximum(m1, second.max(axis=1))
        w1, w2 = np.exp(first-m1[:, None]), np.exp(second-m2[:, None])
        alpha = np.exp(m1-m2)
        ell1, a1 = w1.sum(axis=1), w1 @ v[:2]
        old_sum, old_a = alpha*ell1, alpha[:, None]*a1
        ell2, a2 = old_sum+w2.sum(axis=1), old_a+w2 @ v[2:]

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 20 / ALG. 1", "在线更新分子")
        badge = make_paper_badge("Dao, 2023 / Alg. 1").shift(LEFT*.2+UP*.20)
        sample = make_token_pill("示例", MUTED, font_size=17).move_to((5.92, 2.48, 0))

        def title(word, x):
            return Text(word, font=SANS_FONT, font_size=24, color=INK).move_to((x, 2.48, 0))

        query = VGroup(tex(r"Q_{1:2}", -5.74, 1.50, QUERY_BLUE),
                       *(tex(pair(row, 0), -4.12, 1.76-i*.52, QUERY_BLUE)
                         for i, row in enumerate(q[:2])))
        hdr = VGroup(tex("K", -5.24, .58, KEY_AMBER), tex("V", -3.72, .58, VALUE_GREEN))
        kv = VGroup()
        for i in range(4):
            y = .09-i*.56
            kv.add(VGroup(tex(pair(k[i], 0), -5.24, y, KEY_AMBER),
                          tex(pair(v[i], 0), -3.72, y, VALUE_GREEN)))
        window = box(3.32, 1.05, -4.48, -.19, KEY_AMBER)
        waiting = DashedVMobject(window.copy().shift(DOWN*1.12).set_fill(opacity=0))
        kv[2:].set_opacity(.48)

        cells = VGroup()
        for i, row in enumerate(scores):
            for j, value in enumerate(row):
                x, y = -1.65+.94*j, 1.48-.59*i
                cell = box(.90, .56, x, y, QUERY_BLUE if j<2 else MUTED, .13 if j<2 else .03)
                cells.add(VGroup(cell, tex(f"{value:.0f}", x, y)).set_opacity(1 if j<2 else .4))
        score_title = title("分数块", -.24)
        begin(0)
        play(0, .42, FadeIn(title("片上输入", -4.48)), FadeIn(query),
             FadeIn(score_title), FadeIn(cells), FadeIn(sample), FadeIn(badge))
        play(0, .88, Create(window), FadeIn(hdr), FadeIn(kv, shift=RIGHT*.16), Create(waiting))

        xs, ys = [2.96, 3.99, 5.48], [.86, -.53]
        headers = VGroup(*(tex(s, x, 1.64, c) for s,x,c in
                           zip(("m",r"\ell","A"), xs, (ACCENT_RED, KEY_AMBER, HEAD_PLUM))))
        def state(maxima, sums, nums):
            return VGroup(*(VGroup(
                tex(r"-\infty" if np.isneginf(m) else f"{m:.0f}", xs[0], y, ACCENT_RED),
                tex(f"{s:.2f}" if s else "0", xs[1], y, KEY_AMBER),
                tex(pair(a, 2 if s else 0), xs[2], y, HEAD_PLUM, 28))
                for m,s,a,y in zip(maxima, sums, nums, ys)))

        ledger = VGroup(*(Line((2.53,y,0),(6.39,y,0), color=RULE_LINE, stroke_width=1.3)
                          for y in (1.32,.16,-1.21)))
        values = state([-np.inf]*2, [0]*2, np.zeros((2,2)))
        begin(1)
        play(1, .83, FadeIn(title("行状态", 3.72)), Create(ledger), FadeIn(headers), FadeIn(values))

        focus = SurroundingRectangle(cells[:2], color=QUERY_BLUE, buff=.03, stroke_width=2.5)
        base = -1.49
        def bar(x, bottom, weight, color):
            height = float(weight)*1.12
            return box(.52, height, x, bottom+height/2, color, .72)

        weights = w1[0]
        bars = VGroup(*(bar(x, base, w, KEY_AMBER) for x,w in zip((-1.45,-.44), weights)))
        def bar_labels(rects, weights):
            return VGroup(*(tex(f"{w:.2f}", b.get_x(), b.get_top()[1]+.18, KEY_AMBER, 25)
                            for b,w in zip(rects,weights)))
        labels = bar_labels(bars, weights)
        exact = tex(r"(e^{0-1},\,e^{1-1})", -.42, -1.97)
        begin(2)
        play(2,.32,Create(focus))
        play(2,.89,*(TransformFromCopy(cells[j][1],bars[j]) for j in range(2)),
             FadeIn(labels),FadeIn(exact))
        stack = VGroup(bar(-1.42,base,weights[0],KEY_AMBER),
                       bar(-1.42,base+weights[0]*1.12,weights[1],KEY_AMBER))
        # Head-to-tail V vectors use the same scalar weights as the bars.
        origin = np.array([-.56,base,0])
        def vectors(weights):
            start = origin.copy()
            result = VGroup()
            for weight, row in zip(weights,v[:2]):
                end = start + np.r_[row*weight,0]
                result.add(Arrow(start,end,buff=0,color=VALUE_GREEN,stroke_width=3))
                start = end
            return result
        arrows = vectors(np.ones(2))
        begin(3)
        play(3,.35,FadeOut(labels),TransformFromCopy(kv[:2],arrows),FadeOut(exact))
        subtotal = tex(rf"\ell={ell1[0]:.2f}", -1.4,-1.97,KEY_AMBER)
        vec_label = tex(pair(a1[0]),.68,-1.97,VALUE_GREEN)
        play(3,.88,Transform(bars,stack),Transform(arrows,vectors(weights)),FadeIn(subtotal),
             FadeIn(vec_label),Transform(values,state(m1,ell1,a1)))

        outline = bars.copy().set_fill(opacity=0).set_stroke(MUTED,1.7)
        smaller = stack.copy().stretch(alpha[0],1,about_edge=DOWN)
        new_focus = SurroundingRectangle(cells[2:4],color=QUERY_BLUE,buff=.03,stroke_width=2.5)
        ruler = VGroup(Line((-.4,-.58,0),(1.14,-.58,0),color=RULE_LINE),
                       tex("1",-.4,-.9,ACCENT_RED),tex("2",1.14,-.9,ACCENT_RED),
                       tex("m",.37,-.23,ACCENT_RED))
        marker = Dot((-.4,-.58,0),radius=.066,color=ACCENT_RED)
        begin(4)
        play(4,.44,FadeOut(waiting),window.animate.shift(DOWN*1.12),
             kv[:2].animate.set_opacity(.4),kv[2:].animate.set_opacity(1),
             FadeOut(arrows),FadeOut(vec_label),FadeOut(subtotal),Transform(focus,new_focus),
             cells[2:4].animate.set_opacity(1),cells[6:].animate.set_opacity(1))
        self.add(outline)
        play(4,.91,FadeIn(ruler),marker.animate.move_to((1.14,-.58,0)),
             Transform(bars,smaller),Transform(values,state(m2,ell1,a1)))

        factor = tex(r"\alpha=e^{1-2}=e^{-1}",2.28,-1.92,KEY_AMBER)
        branch = VGroup(Line(factor.get_right()+RIGHT*.12,(5.48,-1.92,0),color=KEY_AMBER,stroke_width=2),
                        *(Arrow((x,-1.92,0),(x,-.90,0),buff=0,color=KEY_AMBER,stroke_width=2,
                                tip_length=.12) for x in xs[1:]))
        begin(5)
        play(5,.44,FadeIn(factor),Create(branch))
        play(5,.88,Transform(values,state(m2,old_sum,old_a)))

        fresh = VGroup(*(bar(x,base,w,VALUE_GREEN) for x,w in zip((-.28,.90),w2[0])))
        fresh_labels = bar_labels(fresh,w2[0]).set_color(VALUE_GREEN)
        bottom = smaller.get_top()[1]
        combined = VGroup(bar(-1.42,bottom,w2[0,0],VALUE_GREEN),
                          bar(-1.42,bottom+1.12*w2[0,0],w2[0,1],VALUE_GREEN))
        begin(6)
        play(6,.26,FadeOut(branch),FadeOut(factor),FadeOut(ruler),FadeOut(marker))
        play(6,.57,TransformFromCopy(cells[2:4],fresh),FadeIn(fresh_labels))
        play(6,.94,Transform(fresh,combined),FadeOut(fresh_labels),Transform(values,state(m2,ell2,a2)))

        begin(7)
        play(7,.22,FadeOut(window),FadeOut(kv),FadeOut(hdr),FadeOut(bars),
             FadeOut(fresh),FadeOut(outline),FadeOut(focus),FadeOut(cells))
        normalized = a2/ell2[:,None]
        formula = tex(r"O=A/\ell",-.25,1.71,HEAD_PLUM)
        results = VGroup(*(tex(pair(row),-.25,y,HEAD_PLUM,38) for row,y in zip(normalized,ys)))
        frame = box(3.55,2.52,-.25,.04,HEAD_PLUM,.035)
        play(7,.55,ReplacementTransform(score_title,formula),
             Create(frame),*(TransformFromCopy(values[i][2],results[i]) for i in range(2)))
        log_header = tex(r"L=m+\log\ell",xs[2],1.64,HEAD_PLUM,25)
        play(7,.92,Transform(headers[2],log_header),
             *(Transform(values[i][2],tex(f"{m2[i]+np.log(ell2[i]):.2f}",xs[2],ys[i],HEAD_PLUM))
               for i in range(2)))
        self.wait_until(scene_duration)
