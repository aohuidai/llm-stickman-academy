"""Algorithm 2: dispatch whole rows, then exchange fixed-size expert blocks."""
import json
from pathlib import Path

from manim import (
    Create, CubicBezier, DOWN, FadeIn, FadeOut, LEFT, Line, MathTex,
    Rectangle, ReplacementTransform, RIGHT, RoundedRectangle, SurroundingRectangle,
    Text, Transform, TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MUTED, PAPER_BG,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def tex(value, size=30, color=INK):
    return MathTex(value, font_size=size, color=color)


def box(w, h, stroke=RULE_LINE, fill=PAPER_BG):
    return RoundedRectangle(width=w, height=h, corner_radius=.065, stroke_color=stroke,
                            stroke_width=1.5, fill_color=fill, fill_opacity=1)


def vector(row):
    return VGroup(*(tex(str(int(row == col)), 27,
                        HEAD_PLUM if row == col == 1 else INK if row == col else MUTED)
                    for col in range(1, 5))).arrange(RIGHT, buff=.21)


class Scene03DispatchExchange(AcademicScene):
    def construct(self):
        root = Path(__file__).parent
        audio_dir = root / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_dispatch_exchange")
        beats = scene["beats"]
        scene_duration = scene["scene_duration"]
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
                point = line.get_start()
                point[1] = -2.90
                line.put_start_and_end_on(point, line.get_end())
        self.add_section_header("EP 23 / ALG. 2", "从组到专家")
        example = Text("示例", font=SANS_FONT, font_size=18, color=MUTED).move_to((5.94, 2.76, 0))
        badge = make_paper_badge("Lepikhin et al., 2020 · Alg. 2").shift(.28*LEFT + .10*UP)
        self.add(example, badge)

        slots = json.loads((root / "paper_brief.json").read_text("utf8"))["example"]["baseline"]["slots"]
        labels, rows = VGroup(), VGroup()
        letters = "ABCD"
        sources, targets = {}, {}
        headings = VGroup()
        input_title = tex(r"X_{0}=I_4").move_to((-3.9, 2.05, 0))
        for i in range(4):
            y = 1.35 - .72*i
            labels.add(tex(f"x_{i+1}", 30, MUTED).move_to((-5.3, y, 0)))
            rows.add(vector(i+1).move_to((-3.75, y, 0)))
            x, top = 1.92 + 2.98*(i//2), 1.72 - 1.85*(i%2)
            headings.add(tex(letters[i], 30, VALUE_GREEN).move_to((x, top+.39, 0)))
            for c, row in enumerate(slots[i]):
                pos = (x, top-.55*c-.12, 0)
                cell = box(2.18, .49, HEAD_PLUM if row == 1 else RULE_LINE)
                mark = tex(f"c={c}", 17, MUTED).move_to((-.82, 0, 0))
                content = tex(f"x_{row}", 26) if row else VGroup()
                if row:
                    content.shift(.26*RIGHT)
                sources[i,c] = VGroup(cell, mark, content).move_to(pos)
                targets[i,c] = vector(row).move_to(cell.get_center()+.25*RIGHT)

        track = SurroundingRectangle(rows[0], buff=.12, color=HEAD_PLUM, stroke_width=2)
        self.add(labels, headings, *sources.values())
        begin(0)
        play(0, .8, FadeIn(input_title), *(TransformFromCopy(a,b) for a,b in zip(labels,rows)),
             Create(track))

        begin(1)
        keys = [(0,0), (1,1)]
        paths = VGroup()
        for key in keys:
            a, b = track.get_right(), sources[key][0].get_left()
            paths.add(CubicBezier(a, a+1.9*RIGHT, b-1.8*RIGHT, b)
                      .set_stroke(HEAD_PLUM, 1.8, .72))
        play(1, .30, Create(paths))
        play(1, .89, *(FadeOut(sources[k][2]) for k in keys),
             *(TransformFromCopy(rows[0], targets[k]) for k in keys))

        begin(2)
        matrices = []
        for i, pair in enumerate(slots):
            x, y = headings[i].get_x(), headings[i].get_y()-.72
            frame = box(2.18, .90, VALUE_GREEN if i != 3 else RULE_LINE, CARD_BG)
            lines = VGroup()
            for c, row in enumerate(pair):
                obj = vector(row) if row else box(1.46, .28)
                lines.add(obj.set_y(.215-.43*c))
            matrices.append(VGroup(frame, lines).move_to((x,y,0)))
        play(2, .24, FadeOut(paths))
        # Assemble each block from its two slot outlines and their current contents.
        def visible_cell(i,c):
            cell = sources[i,c]
            return VGroup(cell[0], cell[1], targets[i,c] if (i,c) in keys else cell[2])

        play(2, .92, *(ReplacementTransform(VGroup(visible_cell(i,0), visible_cell(i,1)), matrices[i])
                        for i in range(4)))
        begin(3)
        zero_rows = VGroup(*(vector(None).move_to(line) for line in matrices[3][1]))
        formula = tex(r"C\times M=2\times4", 33).move_to((-2.8,-2.10,0))
        play(3,.8, Transform(matrices[3][1], zero_rows), FadeIn(formula))

        def card(g,i):
            accent = (QUERY_BLUE, KEY_AMBER)[g]
            shell = box(1.27, .55, accent)
            identity = tex(rf"{letters[i]}_{{{g}}}", 25, accent)
            tokens = VGroup()
            for row in slots[i]:
                cell = box(.29,.31, RULE_LINE, CARD_BG if row else PAPER_BG)
                tokens.add(VGroup(cell, tex(str(row), 21).move_to(cell)) if row else cell)
            tokens.arrange(RIGHT,buff=.035)
            body = VGroup(identity,tokens).arrange(RIGHT,buff=.08)
            return VGroup(shell,body).set_z_index(3)

        levels = (1.30,-.70)
        cards = [[card(g,i).move_to((-5.51+1.40*i,levels[g],0)) for i in range(4)] for g in range(2)]
        group_tags = VGroup(*(tex(rf"g={g}", 25, (QUERY_BLUE,KEY_AMBER)[g])
                              .move_to((-5.80,levels[g]+.55,0)) for g in range(2)))
        begin(4)
        play(4,.46, FadeOut(VGroup(input_title,labels,rows,track)), FadeIn(group_tags[0]),
             *(ReplacementTransform(VGroup(headings[i],matrices[i]),cards[0][i]) for i in range(4)))
        play(4,.90, FadeIn(group_tags[1]), *(FadeIn(obj,shift=.16*UP) for obj in cards[1]))

        devices, routes = VGroup(), VGroup()
        for d,y in enumerate(levels):
            panel = box(5.76,1.56).move_to((3.35,y,0))
            name = Text(f"设备 {d}", font=SANS_FONT, font_size=18, color=MUTED)
            owners = tex(("A,C","B,D")[d],23,VALUE_GREEN)
            title = VGroup(name,owners).arrange(RIGHT,buff=.16).move_to((1.28,y+.50,0))
            devices.add(VGroup(panel,title))
        for g,y in enumerate(levels):
            for d,dest in enumerate(levels):
                a, b = (-.62,y,0), (.80,dest,0)
                routes.add(Line(a,b,color=MUTED if g==d else (QUERY_BLUE,KEY_AMBER)[g],
                                stroke_width=1.5 if g==d else 2.7))
        exchange = tex(r"\mathrm{AllToAll}",32).move_to(formula)
        begin(5)
        play(5,.48, FadeIn(devices),ReplacementTransform(formula,exchange))
        play(5,.88, Create(routes))

        begin(6)
        # First receive two side-by-side bundles in each frame. Keep both slot cells
        # inside each moving card, including the entirely empty D payload.
        def arrival(g,i):
            d = i%2
            return (1.31+1.37*(2*g+i//2),levels[d]-.16,0)
        # Stagger the two members of each bundle equally for both sending devices.
        # Offset crossing trajectories so opposing bundles do not hide each other.
        for column,fraction in enumerate((.49,.94)):
            play(6,fraction, *(cards[g][i].animate(path_arc=(.20 if g==0 else -.20))
                              .move_to(arrival(g,i)) for g in range(2)
                              for i in (2*column,2*column+1)))
        begin(7)
        play(7,.22, FadeOut(routes))
        shape = tex(r"E\times G\times C\times M=4\times2\times2\times4",32).move_to(exchange)
        play(7,.85, ReplacementTransform(exchange,shape),
             *(cards[g][i].animate.move_to((3.00+2.10*(i//2),levels[i%2]+.33-.65*g,0))
               for g in range(2) for i in range(4)))
        self.wait_until(scene_duration)
