"""Follow the same question through the two training graphs of Figure 4."""
import json
from pathlib import Path

from manim import (
    Arrow, Circle, Create, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, Line,
    MathTex, Rectangle, ReplacementTransform, RIGHT, RoundedRectangle, Text,
    Transform, TransformFromCopy, UP, VGroup, Write,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def label(words, size=24, color=INK):
    return Text(words, font=SANS_FONT, font_size=size, color=color)


def math(tex, size=36, color=INK):
    return MathTex(tex, font_size=size, color=color)


def card(content, x, y, width, color, height=.58):
    plate = RoundedRectangle(width=width, height=height, corner_radius=.08,
                             stroke_color=color, stroke_width=1.7,
                             fill_color=PAPER_BG, fill_opacity=1)
    content.scale(min(1, (width-.18)/content.width, (height-.14)/content.height))
    return VGroup(plate, content).move_to((x, y, 0))


def arrow(start, end, color=MUTED):
    return Arrow(start, end, color=color, buff=.025, stroke_width=2.1,
                 tip_length=.12, max_tip_length_to_length_ratio=.27)


def link(a, b, color=MUTED):
    return arrow(a.get_right(), b.get_left(), color)


class Scene01FigureFour(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_01_figure_four")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            b = beats[i]
            self.play_timed(b["start"] + fraction*(b["end"]-b["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 05 / FIG. 4", "同一道题，两种训练图")
        badge = make_paper_badge("DeepSeekMath · Shao et al., 2024 · Fig. 4")
        badge.shift(LEFT*.25 + UP*.10)
        example = label("示例", 21, MUTED).move_to((-5.94, 2.70, 0))
        question = RoundedRectangle(width=5.8, height=2.8, corner_radius=.12,
                                    color=QUERY_BLUE, stroke_width=2).move_to((-3.28,.32,0))
        q = math("q", 42, QUERY_BLUE).move_to((-5.80,1.35,0))
        eggs = VGroup(*(Circle(radius=.14, stroke_width=2, color=QUERY_BLUE,
                               fill_color=QUERY_BLUE, fill_opacity=.18)
                        for _ in range(16))).arrange_in_grid(rows=2, cols=8, buff=.26)
        eggs.move_to((-3.28,.32,0))
        begin(0)
        play(0,.27, FadeIn(badge), FadeIn(example), Create(question), FadeIn(q),
             LaggedStart(*(FadeIn(e, shift=DOWN*.30) for e in eggs), lag_ratio=.12))
        cuts = VGroup(*(Line(e.get_corner(DOWN+LEFT), e.get_corner(UP+RIGHT),
                             color=KEY_AMBER, stroke_width=3) for e in eggs[:7]))
        play(0,.42, Create(cuts[:3]))
        play(0,.57, Create(cuts[3:]))
        rest = eggs[7:]
        row = rest.copy().arrange(RIGHT,buff=.22).move_to((3.38,1.10,0))
        play(0,.72, Transform(rest,row))
        pairs = VGroup()
        for e in rest:
            x = e.get_x()
            pair = VGroup(*(Rectangle(width=.15,height=.22,color=KEY_AMBER,
                                      fill_color=KEY_AMBER,fill_opacity=.22,stroke_width=1.4)
                            for _ in range(2))).arrange(RIGHT,buff=.03).move_to((x,.18,0))
            pairs.add(VGroup(Line(e.get_bottom(), pair.get_top(),color=RULE_LINE), pair))
        amount = math(r"\$18", 56, KEY_AMBER).move_to((3.38,-.48,0))
        play(0,.87, LaggedStart(*(Create(p) for p in pairs),lag_ratio=.08))
        play(0,1, ReplacementTransform(pairs,amount))

        begin(1)
        first = math("16-3-4=9",51).move_to((-2.3,.65,0))
        second = math(r"9\times2=18",51).next_to(first,RIGHT,buff=.65)
        play(1,.24, ReplacementTransform(rest,first), FadeOut(eggs[:7]), FadeOut(cuts),
             FadeOut(question), FadeOut(amount))
        play(1,.45, Write(second))
        policy = card(label("Policy Model"),-4.56,.52,2.02,QUERY_BLUE)
        output = card(VGroup(first.copy(),second.copy()).arrange(DOWN,buff=.12),
                      -1.98,.52,2.04,QUERY_BLUE,.95)
        reward = card(label("Reward Model"),.95,1.74,2.32,KEY_AMBER)
        ref = card(label("Reference Model"),.95,.52,2.32,HEAD_PLUM)
        q_target = q.copy().move_to((-6.12,.52,0))
        upstream = VGroup(link(q_target,policy),link(policy,output,QUERY_BLUE))
        forks = VGroup(link(output,reward,KEY_AMBER),link(output,ref,HEAD_PLUM))
        ppo_title = label("PPO",29,QUERY_BLUE).move_to((-5.83,2.69,0))
        play(1,.70, Transform(q,q_target), FadeIn(policy), Create(upstream),
             ReplacementTransform(VGroup(first,second),output), FadeIn(ppo_title),
             example.animate.move_to((-4.66,2.69,0)))
        play(1,1, Create(forks), FadeIn(reward), FadeIn(ref))

        begin(2)
        value = card(label("Value Model"),.95,-.70,2.32,HEAD_PLUM)
        r = math("r_t",35,KEY_AMBER).move_to((3.7,1.28,0))
        kl = math(r"-\beta\log(\pi_\theta/\pi_{\rm ref})",25,HEAD_PLUM).move_to((2.99,.40,0))
        reward_edges = VGroup(link(reward,r,KEY_AMBER),arrow(ref.get_right(),r.get_left(),HEAD_PLUM))
        play(2,.37, Create(reward_edges), FadeIn(kl), FadeIn(r))
        vs = VGroup(*(card(math(v,28,HEAD_PLUM),0,0,.54,HEAD_PLUM,.46)
                      for v in ("v_1",r"\cdots","v_t"))).arrange(RIGHT,buff=.05)
        vs.move_to((3.44,-.70,0))
        value_edges = VGroup(link(output,value,HEAD_PLUM),link(value,vs,HEAD_PLUM))
        play(2,.66, FadeIn(value), Create(value_edges),
             LaggedStart(*(FadeIn(v) for v in vs),lag_ratio=.30))
        gae = card(label("GAE"),5.60,.39,1.16,VALUE_GREEN)
        inputs = VGroup(link(r,gae,KEY_AMBER),link(vs,gae,HEAD_PLUM))
        a, b = (gae.get_x(),-1.64,0),(policy.get_x(),-1.64,0)
        feedback = VGroup(Line(gae.get_bottom(),a),Line(a,b),arrow(b,policy.get_bottom(),VALUE_GREEN))
        feedback.set_color(VALUE_GREEN)
        advantage = math(r"\hat A_t",32,VALUE_GREEN).move_to((-.75,-1.37,0))
        play(2,1, FadeIn(gae), Create(inputs), Create(feedback), FadeIn(advantage))

        begin(3)
        graph = VGroup(q,policy,output,reward,ref,value,upstream,forks,r,kl,reward_edges,
                       vs,value_edges,gae,inputs,feedback,advantage)
        grpo_title = label("GRPO",29,QUERY_BLUE).move_to((.86,2.69,0))
        play(3,.22, graph.animate.scale(.49).move_to((-3.27,.42,0)), FadeIn(grpo_title),
             example.animate.move_to((2.18,2.69,0)))
        root = math("q",31,QUERY_BLUE).move_to((.42,.22,0))
        old = card(math(r"\pi_{\rm old}",35,QUERY_BLUE),1.38,.22,1.02,QUERY_BLUE)
        rows, scores, paths = VGroup(), VGroup(), VGroup()
        for i,y in enumerate((1.65,.70,-.25,-1.20),1):
            o = card(math(f"o_{i}"),2.84,y,.78,QUERY_BLUE,.52)
            score = math(f"r_{i}",32,KEY_AMBER).move_to((4.10,y,0))
            rows.add(o)
            scores.add(score)
            paths.add(VGroup(link(old,o,QUERY_BLUE),link(o,score,KEY_AMBER)))
        play(3,.53, TransformFromCopy(q,root), FadeIn(old), Create(link(root,old)),
             LaggedStart(*(FadeIn(o) for o in rows),lag_ratio=.13),
             LaggedStart(*(Create(path) for path in paths),lag_ratio=.13))
        bus = Line((4.68,-1.20,0),(4.68,1.65,0),color=KEY_AMBER,stroke_width=2)
        taps = VGroup(*(arrow(s.get_right(),(4.68,s.get_y(),0),KEY_AMBER) for s in scores))
        mean = math(r"\bar r",34,KEY_AMBER).move_to((4.68,1.96,0))
        objective = card(math(r"\mathcal J",36,VALUE_GREEN),5.90,.22,.77,VALUE_GREEN)
        adv = math(r"\hat A_i",30,VALUE_GREEN).move_to((5.12,.51,0))
        play(3,.80, FadeIn(scores),Create(taps),Create(bus),FadeIn(mean),FadeIn(adv),
             Create(arrow((4.68,.22,0),objective.get_left(),VALUE_GREEN)),FadeIn(objective))
        reference = card(math(r"\pi_{\rm ref}",34,HEAD_PLUM),2.84,-2.00,1.07,HEAD_PLUM,.50)
        corner = (objective.get_x(),reference.get_y(),0)
        bypass = VGroup(Line(reference.get_right(),corner,color=HEAD_PLUM,stroke_width=2),
                        arrow(corner,objective.get_bottom(),HEAD_PLUM))
        penalty = math(r"-\beta D_{\rm KL}",28,HEAD_PLUM).move_to((4.64,-1.75,0))
        play(3,1, TransformFromCopy(ref,reference), Create(bypass), FadeIn(penalty))
        self.wait_until(scene_duration)
