"""Joint content compression, DeepSeek-V2 equations (9) through (13)."""
import json
from pathlib import Path

from manim import (
    Arrow, Brace, Create, DOWN, FadeIn, FadeOut, ImageMobject, LEFT, Line,
    MathTex, Rectangle, RIGHT, SurroundingRectangle, Text, Transform,
    TransformFromCopy, UP, VGroup,
)
from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, ACCENT_RED, HEAD_PLUM, INK, KEY_AMBER, MUTED,
    QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


def tex(source, color=INK, size=34):
    return MathTex(source, color=color, font_size=size)


def slab(w, h, color, rows=1, cols=1):
    panel = Rectangle(width=w, height=h, color=color, stroke_width=1.6,
                      fill_color=color, fill_opacity=.18)
    rules = VGroup()
    for i in range(1, rows):
        y = h * (i / rows - .5)
        rules.add(Line((-w/2, y, 0), (w/2, y, 0)))
    for i in range(1, cols):
        x = w * (i / cols - .5)
        rules.add(Line((x, -h/2, 0), (x, h/2, 0)))
    return VGroup(panel, rules.set_stroke(color, 1, .5))


def link(start, end, color):
    return Arrow(start, end, buff=.10, stroke_width=2.5, tip_length=.15, color=color)


def vector(symbol, color, w, h, x, y, dim):
    body = slab(w, h, color, rows=6).move_to((x, y, 0))
    name = tex(symbol, color).next_to(body, UP, buff=.18)
    brace = Brace(body, RIGHT, buff=.09, color=MUTED)
    number = tex(dim, color, 29).next_to(brace, RIGHT, buff=.10)
    return VGroup(body, name, brace, number)


class Scene02JointCompression(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_02_joint_compression")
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

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 04", "联合压缩")
        self.add(make_paper_badge("DeepSeek-AI, 2024 · (9)–(13)").shift(.18*LEFT+.12*UP))
        figure = ImageMobject(str(Path(__file__).resolve().parent / "assets" / "dsattn_warm.png"))
        figure.scale_to_fit_height(2.48)
        if figure.width > 12.7:
            figure.scale_to_fit_width(12.7)
        figure.set_y(1.6)
        focus = Rectangle(width=figure.width*.24, height=figure.height+.04,
                          color=ACCENT_RED, stroke_width=2).move_to(
                              figure.get_right() - RIGHT*(figure.width*.12))
        tick = VGroup(Line((0,-.18,0),(0,.18,0), color=MUTED),
                      tex("n", MUTED, 27).shift(.43*DOWN)).move_to((-6,-.85,0))
        seed = slab(.48,.82,HEAD_PLUM,4).move_to((-2,-.85,0))
        ports = VGroup()
        for y,color in ((-.52,KEY_AMBER),(-1.28,VALUE_GREEN)):
            bar = slab(2,.40,color,cols=4).move_to((2,y,0))
            ports.add(link(seed.get_right(),bar.get_left(),color),bar)
        self.add(figure,focus,tick,seed,ports)
        begin(0)
        hidden = vector("h_n",INK,.82,2.12,-4.90,.35,"5120")
        latent = vector("c_n^{KV}",HEAD_PLUM,.46,.94,4.08,.35,"512")
        down = slab(2.60,.76,HEAD_PLUM,3,9).set_y(.35)
        down_info = VGroup(tex("W^{DKV}",HEAD_PLUM).next_to(down,UP),
                           tex(r"512\times5120",MUTED,28).next_to(down,DOWN))
        inbound = link(hidden.get_right(),down.get_left(),MUTED)
        outbound = link(down.get_right(),latent[0].get_left(),HEAD_PLUM)
        play(0,.13,FadeOut(figure),FadeOut(focus),FadeOut(ports),FadeOut(seed))
        play(0,.35,TransformFromCopy(tick[0],hidden[0]),FadeIn(hidden[1:]))
        play(0,.65,Create(inbound),FadeIn(down),FadeIn(down_info))
        play(0,.94,Create(outbound),TransformFromCopy(hidden[0],latent[0]),FadeIn(latent[1:]))
        begin(1)
        play(1,.22,FadeOut(VGroup(hidden,tick,down,down_info,inbound,outbound)),
             latent.animate.shift(LEFT*9.12))
        matrices, outputs, dimensions, branches, exits = (VGroup() for _ in range(5))
        for y, suffix, symbol, color in ((1.55,"UK","k",KEY_AMBER),(-.95,"UV","v",VALUE_GREEN)):
            block = slab(2.45,.86,color)
            name = tex("W^{"+suffix+"}",color).move_to(block)
            matrix = VGroup(block,name).move_to((0,y,0))
            cells = VGroup(tex(symbol+"^C_{n,1}",color,29),tex(r"\cdots",MUTED,30),
                           tex(symbol+"^C_{n,128}",color,29)).arrange(RIGHT,buff=.32)
            for cell in (cells[0],cells[2]):
                cell.add_background_rectangle(color=color,opacity=.14,buff=.12)
            cells.move_to((4.35,y,0))
            brace = Brace(cells,DOWN,buff=.06,color=MUTED)
            dimensions.add(VGroup(brace,tex(r"128\times128",color,27).next_to(brace,DOWN,buff=.06)))
            matrices.add(matrix)
            outputs.add(cells)
            branches.add(link(latent.get_right(),matrix.get_left(),color))
            exits.add(link(matrix.get_right(),cells.get_left(),color))
        for i,f in enumerate((.55,.91)):
            play(1,f,Create(branches[i]),FadeIn(matrices[i]),Create(exits[i]),
                 TransformFromCopy(latent[0],outputs[i]),FadeIn(dimensions[i]))
        begin(2)
        targets = [m.copy().set_y(y) for m,y in zip(matrices,(.78,-.08))]
        play(2,.16,FadeOut(dimensions))
        stack_moves = []
        for i,(target,color) in enumerate(zip(targets,(KEY_AMBER,VALUE_GREEN))):
            stack_moves.extend((Transform(matrices[i],target),
                Transform(branches[i],link(latent.get_right(),target.get_left(),color)),
                Transform(exits[i],link(target.get_right(),outputs[i].get_left(),color))))
        rank = tex(r"\operatorname{rank}\!\begin{bmatrix}W^{UK}\\ W^{UV}\end{bmatrix}\leq512",HEAD_PLUM,30).move_to((0,-1.42,0))
        shape = tex(r"W^{UK},\ W^{UV}\in\mathbb{R}^{16384\times512}",MUTED,28).set_y(2.29)
        play(2,.48,*stack_moves,FadeIn(rank),FadeIn(shape))
        selected = VGroup()
        for i,(suffix,symbol,color) in enumerate((("UK","k",KEY_AMBER),("UV","v",VALUE_GREEN))):
            row = slab(.55,.18,color).move_to(matrices[i][0].get_left()+RIGHT*.36)
            head = tex("W_i^{"+suffix+"}",color,33).move_to(matrices[i][1])
            result = tex(symbol+"^C_{n,i}",color,36).move_to(outputs[i])
            frame = SurroundingRectangle(result,buff=.19,color=color,stroke_width=2)
            selected.add(row,frame)
            play(2,.68+i*.23,FadeIn(row),Transform(matrices[i][1],head),
                 Transform(outputs[i],result),TransformFromCopy(row,frame))
        begin(3)
        cache = slab(3.55,.68,HEAD_PLUM,cols=8).move_to((0,-1.02,0))
        cache_label = tex("c_n^{KV}",HEAD_PLUM).next_to(cache,UP,buff=.17)
        rail = SurroundingRectangle(cache,buff=.11,color=RULE_LINE)
        history = VGroup(Text("历史行",font=SANS_FONT,font_size=23,color=MUTED),
                         tex("n",MUTED,28)).arrange(RIGHT,buff=.12).next_to(rail,LEFT)
        count = tex("512",HEAD_PLUM,29).next_to(cache,DOWN,buff=.23)
        play(3,.34,FadeOut(VGroup(matrices,outputs,branches,exits,rank,shape,selected)),
             Transform(latent[0],cache),Transform(latent[1],cache_label),
             FadeOut(latent[2]),Transform(latent[3],count),Create(rail),FadeIn(history))
        h = tex("h_m",INK,40).move_to((-4.6,1.42,0))
        middle = slab(.52,.78,QUERY_BLUE,rows=5).set_y(1.42)
        qlatent = VGroup(middle,tex("c_m^Q",QUERY_BLUE).next_to(middle,UP,buff=.12),
                        tex("1536",QUERY_BLUE,29).next_to(middle,DOWN,buff=.12))
        q = tex("q^C_{m,i}",QUERY_BLUE,40).move_to((4.55,1.42,0))
        a = link(h.get_right(),middle.get_left(),QUERY_BLUE)
        b = link(middle.get_right(),q.get_left(),QUERY_BLUE)
        weights = VGroup(tex("W^{DQ}",QUERY_BLUE,28).next_to(a,UP,buff=.12),
                         tex("W_i^{UQ}",QUERY_BLUE,28).next_to(b,UP,buff=.12))
        play(3,.60,FadeIn(h),Create(a),FadeIn(weights[0]),TransformFromCopy(h,middle),FadeIn(qlatent[1:]))
        play(3,.82,Create(b),FadeIn(weights[1]),TransformFromCopy(middle,q))
        play(3,1,FadeOut(VGroup(h,qlatent,a,b,weights,q)))
        self.wait_until(scene_duration)
