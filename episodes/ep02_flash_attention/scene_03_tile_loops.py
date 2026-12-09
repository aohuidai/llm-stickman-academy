"""Algorithm 1: keep two keys and values resident while streaming query rows."""
import json
from pathlib import Path

from manim import (
    Arrow, Create, DashedVMobject, DOWN, FadeIn, FadeOut, LEFT, Line,
    MathTex, Rectangle, ReplacementTransform, RIGHT, SurroundingRectangle,
    Text, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge, make_token_pill
from academy_ui.theme import (
    ACCENT_RED, AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene03TileLoops(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_tile_loops")
        beats, scene_duration = scene["beats"], scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, part, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + part * (beat["end"] - beat["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 02 / FlashAttention", "分块双循环")
        badge = make_paper_badge("Dao et al., 2022 · Algorithm 1").shift(LEFT*.22 + UP*.13)

        def label(s, size=21, color=INK):
            return Text(s, font=SANS_FONT, font_size=size, color=color)

        def tex(s, color=INK, size=27):
            return MathTex(s, font_size=size, color=color)

        def cell(s, color, w=.62, h=.36):
            box = Rectangle(width=w, height=h, stroke_width=1.3, stroke_color=color,
                            fill_color=PAPER_BG, fill_opacity=1)
            value = tex(s, color, 23)
            value.scale(min(1, (w-.08)/value.width, (h-.07)/value.height))
            return VGroup(box, value)

        panel = Rectangle(width=3.80, height=3.44, stroke_color=RULE_LINE,
                          stroke_width=1.5, fill_color=CARD_BG, fill_opacity=.85)
        left = panel.copy().move_to((-4.45,.22,0))
        right = panel.copy().move_to((4.45,.22,0))
        titles = VGroup(label("HBM",29).next_to(left, UP, buff=.15),
                        label("SRAM",29).next_to(right, UP, buff=.15))
        example = label("示例",20,MUTED).move_to((-1.87,2.42,0))
        words = "风吹过桥"
        tokens = VGroup(*(make_token_pill(w,font_size=21) for w in words))
        tokens.arrange(RIGHT,buff=.12).next_to(example,RIGHT,buff=.24)
        shape = tex(r"B_r=1,\quad B_c=2",MUTED).move_to((0,-1.13,0))

        keys = ("0",r"\ln 2",r"\ln 4","0")
        values = ("0","2","3","0")
        bank = VGroup()
        kv_labels = VGroup()
        for name, entries, color, y in (("K",keys,KEY_AMBER,1.57),("V",values,VALUE_GREEN,1.12)):
            kv_labels.add(tex(name,color).move_to((-5.99,y,0)))
            bank.add(VGroup(*(cell(v,color).move_to((-5.39+.63*j,y,0))
                              for j,v in enumerate(entries))))
        headings = VGroup()
        xcols = (-5.38,-4.65,-3.88,-3.12)
        colors = (QUERY_BLUE,HEAD_PLUM,ACCENT_RED,VALUE_GREEN)
        for x,s,c in zip(xcols,("Q","o","m",r"\ell"),colors):
            headings.add(tex(s,c).move_to((x,.61,0)))
        initial = ("0",r"-\infty","0")
        rows = VGroup()
        names = VGroup()
        for i,w in enumerate(words):
            y = .18-.44*i
            names.add(label(w,19).move_to((-6.00,y,0)))
            rows.add(VGroup(*(cell(s,c,.65).move_to((x,y,0))
                              for s,c,x in zip((str(i%2),*initial),colors,xcols))))

        index = VGroup(*(Rectangle(width=.65,height=.48,color=RULE_LINE,stroke_width=1.7)
                         .move_to(((j-1.5)*.71,1.12-.55*i,0))
                         for i in range(4) for j in range(4)))
        dashed = VGroup(*(DashedVMobject(c.copy(),num_dashes=16) for c in index))
        self.add(left,right,titles,example,tokens,shape,kv_labels,bank,headings,names,rows,index,badge)
        begin(0)
        play(0,.29,ReplacementTransform(index,dashed))
        play(0,.50,*(line[j].animate.shift(RIGHT*.20) for line in bank for j in (2,3)))

        def resident(j):
            return VGroup(*(VGroup(*(line[k].copy() for k in (j,j+1))).arrange(RIGHT,buff=.06)
                            .move_to((4.65,y,0)) for line,y in zip(bank,(1.55,1.08))))
        tile = resident(0)
        fixed = VGroup(*(SurroundingRectangle(r,buff=.055,color=c,stroke_width=2.0)
                         for r,c in zip(tile,(KEY_AMBER,VALUE_GREEN))))
        def source(j):
            return VGroup(*(VGroup(line[j],line[j+1]) for line in bank))
        right_labels = VGroup(*(tag.copy().set_x(3.53) for tag in kv_labels))
        play(0,.87,TransformFromCopy(source(0),tile),FadeIn(right_labels))
        play(0,1,Create(fixed))
        dest_x = (3.19,4.00,4.84,5.69)
        right_heads = VGroup(*(h.copy().set_x(x).set_y(.48) for h,x in zip(headings,dest_x)))
        arrow = Arrow((2.54,-1.66,0),(-2.54,-1.66,0),buff=0,stroke_width=2,
                      color=ACCENT_RED,tip_length=.13)
        score_tag = label("分数",19,MUTED).move_to((3.23,-.93,0))

        def outline(i,j):
            return VGroup(*(dashed[4*i+k].copy().set_stroke(QUERY_BLUE,2.5)
                           for k in (j,j+1)))

        def scan(i,j,beat,start,span):
            incoming = rows[i].copy()
            for c,x in zip(incoming,dest_x):
                c.move_to((x,-.04,0))
            cue = SurroundingRectangle(rows[i],color=QUERY_BLUE,buff=.035,stroke_width=2)
            pair = VGroup(*(cell(keys[k] if i%2 else "0",KEY_AMBER,.88,.46)
                            for k in (j,j+1))).arrange(RIGHT,buff=.08).move_to((4.86,-.93,0))
            play(beat,start+span*.34,Create(cue),TransformFromCopy(rows[i],incoming))
            play(beat,start+span*.62,Create(outline(i,j)),FadeIn(pair))
            if j == 2 and i == 3:
                return pair
            if j == 0:
                updated = (r"4/3",r"\ln 2","1.50") if i%2 else ("1","0","2")
            else:
                updated = ("2",r"\ln 4","2") if i%2 else ("5/4","0","4")
            state = VGroup(*(cell(s,c,.65).move_to(old) for s,c,old in
                             zip(updated,colors[1:],incoming[1:])))
            play(beat,start+span*.77,Transform(incoming[1:],state))
            target = state.copy().move_to(rows[i][1:])
            # Use the same return lane for all three statistics. Hide the old
            # numerals before docking so two generations never overprint.
            packet = state.copy().scale(.62).move_to(arrow.get_start()+UP*.20)
            self.add(packet)
            play(beat,start+span*.91,packet.animate.move_to(arrow.get_end()+UP*.20),
                 FadeOut(incoming),*([] if i==3 else [FadeOut(pair)]))
            play(beat,start+span,ReplacementTransform(packet,target),FadeOut(cue),
                 rows[i][1:].animate.set_opacity(0))
            self.remove(target)
            for old,new in zip(rows[i][1:],target):
                old.become(new)
            return pair

        begin(1)
        play(1,.07,FadeIn(right_heads),FadeIn(score_tag),Create(arrow))
        for i in range(4):
            scores = scan(i,0,1,.07+i*.2325,.2325)
        begin(2)
        bridge = make_token_pill("桥",accent=QUERY_BLUE,font_size=23)
        formula = VGroup(bridge,tex(r"m=\ln 2",ACCENT_RED,34),tex(r"\ell=1.50",VALUE_GREEN,34),
                         tex(r"o=\frac{4}{3}",HEAD_PLUM,34)).arrange(RIGHT,buff=.45)
        formula.move_to((-.75,-2.20,0))
        highlight = SurroundingRectangle(rows[3][1:],color=HEAD_PLUM,buff=.04,stroke_width=2)
        play(2,.45,Create(highlight),TransformFromCopy(scores,formula))
        play(2,.85,FadeOut(scores))
        begin(3)
        second = resident(2)
        play(3,.16,FadeOut(tile),TransformFromCopy(source(2),second))
        for i in range(4):
            scores = scan(i,2,3,.16+i*.19,.19)
        mark = Line(scores[0].get_corner(UP+LEFT),scores[0].get_corner(UP+RIGHT),
                    color=ACCENT_RED,stroke_width=4).shift(UP*.07)
        play(3,1,Create(mark),scores[0][1].animate.set_color(ACCENT_RED))
        self.wait_until(scene_duration)

