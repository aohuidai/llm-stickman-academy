"""Table 6 preference pair and the two training paths in Figure 1."""
import json
from pathlib import Path

from manim import (
    Arc, Arrow, Create, DashedLine, DOWN, FadeIn, FadeOut, Indicate, LaggedStart,
    LEFT, Line, MathTex, Rectangle, ReplacementTransform, RIGHT, RoundedRectangle,
    Text, TransformFromCopy, UP, VGroup, VMobject,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, HEAD_PLUM, INK, KEY_AMBER, MONO_FONT, MUTED,
    QUERY_BLUE, SANS_FONT, VALUE_GREEN,
)


def label(words, size=25, color=INK, font=SANS_FONT):
    return Text(words, font=font, font_size=size, color=color)


def math(tex, color=INK, size=34):
    return MathTex(tex, font_size=size, color=color)


def card(content, x, y, width, color, height=.76):
    content.scale(min(1, (width-.36)/content.width, (height-.20)/content.height))
    border = RoundedRectangle(width=width, height=height, corner_radius=.10,
                              color=color, stroke_width=2, fill_color=color, fill_opacity=.09)
    return VGroup(border, content).move_to((x, y, 0))


def arrow(a, b, color=MUTED):
    return Arrow(a, b, buff=.07, color=color, stroke_width=2.3, tip_length=.13)


class Scene01PreferencePaths(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_preference_paths")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction*(beat["end"]-beat["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 08", "偏好路径")
        badge = make_paper_badge("Rafailov et al., 2023").shift(LEFT*.22 + UP*.08)
        source = label("TABLE 6", 21, MUTED, MONO_FONT).move_to((1.9, 2.53, 0))
        prompt = card(VGroup(math("x", QUERY_BLUE), label("low-cal", 34))
                      .arrange(RIGHT, buff=.29), -4.35, .45, 3.5, QUERY_BLUE, 1)
        ys = (1.25, -.35)
        quotes = VGroup(*(card(label(s, 35, font="Georgia"), 2.0, y, 5.7, MUTED, .98)
                          for s, y in zip(("cut back on calories", "lose weight"), ys)))
        links = VGroup(*(kind(prompt.get_right(), q.get_left(), color=QUERY_BLUE, stroke_width=2)
                         for kind, q in zip((Line, DashedLine), quotes)))
        begin(0)
        self.add(prompt, source, badge)
        for i in range(2):
            play(0, (.47, .88)[i], Create(links[i]), TransformFromCopy(prompt, quotes[i]))

        rows = VGroup(*(card(math("y_"+sub, c), -4.4, y, 2.25, c)
                        for sub, c, y in zip(("w", "l"), (VALUE_GREEN, ACCENT_RED), ys)))
        judge = label("GPT-4", 24, VALUE_GREEN, MONO_FONT).next_to(quotes[0], RIGHT)
        check = VMobject(color=VALUE_GREEN, stroke_width=4).set_points_as_corners(
            [(-6.11, 1.25, 0), (-5.99, 1.11, 0), (-5.72, 1.43, 0)])
        begin(1)
        play(1, .15, FadeIn(judge), quotes[0][0].animate.set_stroke(VALUE_GREEN))
        play(1, .38, FadeOut(links), prompt.animate.scale(.74).move_to((-4.4, -1.64, 0)),
             source.animate.move_to((-4.4, 2.53, 0)), ReplacementTransform(judge, check),
             *(ReplacementTransform(q, row) for q, row in zip(quotes, rows)))
        rm = card(label("RM", 32, HEAD_PLUM, MONO_FONT), .45, .45, 1.55, HEAD_PLUM)
        scores = VGroup(*(card(math(r"r_\phi(x,y_"+s+")", c), 3.68, y, 2.58, c)
                          for s, c, y in zip(("w", "l"), (VALUE_GREEN, ACCENT_RED), ys)))
        routes = VGroup(*(arrow(row.get_right(), rm.get_left()) for row in rows),
                        *(arrow(rm.get_right(), s.get_left()) for s in scores))
        fig = label("FIG. 1  /  RLHF", 22, MUTED, MONO_FONT).move_to((2.2, 2.53, 0))
        diff = math(r"r_\phi(x,y_w)-r_\phi(x,y_l)", HEAD_PLUM).move_to((3.68,-1.60,0))
        play(1, .66, FadeIn(fig), Create(routes[:2]), FadeIn(rm))
        play(1, .84, Create(routes[2:]), FadeIn(scores))
        play(1, 1, TransformFromCopy(scores, diff))

        policy = card(math(r"\pi_\theta", QUERY_BLUE), -.6, .45, 1.45, QUERY_BLUE)
        sample = card(label("采样"), 2.05, -1.05, 1.55, MUTED)
        ppo = card(label("PPO", 30, HEAD_PLUM, MONO_FONT), 4.85, .45, 1.65, HEAD_PLUM)
        cycle = VGroup(arrow(policy.get_bottom(), sample.get_left()),
                       arrow(sample.get_right(), ppo.get_bottom()), arrow(ppo.get_left(), policy.get_right()))
        rm_pos = (4.85, 1.92, 0)
        ref = math(r"\pi_{\rm ref}", KEY_AMBER).move_to((-.6, 1.92, 0))
        kl = card(math(r"D_{\rm KL}", KEY_AMBER), 2, 1.92, 1.25, KEY_AMBER)
        aux = VGroup(DashedLine(ref.get_right(), kl.get_left(), color=KEY_AMBER),
                     arrow(kl.get_bottom(), ppo.get_left()+UP*.19, KEY_AMBER),
                     arrow((4.85,1.54,0), ppo.get_top(), HEAD_PLUM))
        begin(2)
        play(2,.22, FadeOut(routes), FadeOut(scores), FadeOut(diff), rm.animate.move_to(rm_pos),
             FadeIn(policy), FadeIn(sample), FadeIn(ppo))
        play(2,.38, Create(cycle), FadeIn(ref), FadeIn(kl), Create(aux))
        for batch, words in enumerate((("cut", "back", "on", "calories"), ("lose", "weight"))):
            tokens = VGroup(*(card(label(w, 21), 0, 0, max(.72,.18*len(w)+.33), MUTED,.48)
                              for w in words)).arrange(RIGHT,buff=.08).next_to(sample,DOWN,buff=.20)
            play(2,.52+batch*.30, Indicate(cycle[0]), LaggedStart(*(FadeIn(t) for t in tokens),lag_ratio=.4))
            play(2,.65+batch*.30, Indicate(rm), Indicate(cycle[1]), Indicate(ppo))
            play(2,.70+batch*.30, Indicate(cycle[2]), FadeOut(tokens))

        # Rows specify the response, columns specify which policy scores its entire sequence.
        current = card(math(r"\pi_\theta",QUERY_BLUE), .15, 2.0, 2.75, QUERY_BLUE,.68)
        lock = VGroup(Arc(radius=.105, start_angle=0, angle=3.14159, color=KEY_AMBER)
                      .shift(UP*.07), Rectangle(width=.28,height=.20,color=KEY_AMBER,
                      fill_color=KEY_AMBER,fill_opacity=.7).shift(DOWN*.03))
        frozen = card(VGroup(lock,math(r"\pi_{\rm ref}",KEY_AMBER)).arrange(RIGHT,buff=.17),
                      3.7, 2.0, 2.8, KEY_AMBER,.68)
        pair = math(r"(x,y_w,y_l)", HEAD_PLUM).move_to((-1.45,-1.65,0))
        dpo = label("FIG. 1  /  DPO",22,MUTED,MONO_FONT).move_to(fig)
        begin(3)
        play(3,.27, ReplacementTransform(cycle,pair), ReplacementTransform(policy,current),
             ReplacementTransform(ref,frozen), ReplacementTransform(fig,dpo),
             FadeOut(VGroup(aux,kl,rm,sample,ppo)))
        cells = VGroup()
        for j,(s,y) in enumerate(zip(("w","l"),ys)):
            for sub,x,c in ((r"\theta",.15,QUERY_BLUE),(r"\rm ref",3.7,KEY_AMBER)):
                cell = card(math(r"\log \pi_{"+sub+"}(y_"+s+r"\mid x)",c,30), x,y-.18,2.8,c,.64)
                cells.add(cell)
            play(3,.43+j*.13, *(TransformFromCopy(rows[j], cell) for cell in cells[-2:]))
        loss = card(math(r"-\log\sigma\!\left(\beta\left[\log{\pi_\theta(y_w\mid x)\over\pi_{\rm ref}(y_w\mid x)}"
                         r"-\log{\pi_\theta(y_l\mid x)\over\pi_{\rm ref}(y_l\mid x)}\right]\right)",HEAD_PLUM,32),
                    2.45,-1.65,6.15,HEAD_PLUM,1.02)
        play(3,.83, TransformFromCopy(cells,loss))
        bend = (-1.76,-1.15,0)
        feedback = VGroup(Line(loss.get_left()+UP*.27,bend,color=QUERY_BLUE),
                          Line(bend,(-1.76,2,0),color=QUERY_BLUE),
                          arrow((-1.76,2,0),current.get_left(),QUERY_BLUE)).set_stroke(width=2)
        play(3,1,Create(feedback),Indicate(current))
        self.wait_until(scene_duration)
