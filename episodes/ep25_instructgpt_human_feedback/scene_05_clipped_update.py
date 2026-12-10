import json

from manim import Arrow, DashedLine, Dot, DOWN, FadeIn, FadeOut, LEFT, Line, Rectangle, ReplacementTransform, UP, VGroup

from academy_ui.components import make_paper_badge
from episodes.ep25_instructgpt_human_feedback.figures import (
    AcademicScene, AMBER, BLUE, E, GREEN, MUTED, PLUM, RED, ROOT, label, line, math,
)


def block(x, y, width, height, color, opacity):
    return Rectangle(width=width, height=height, color=color, stroke_width=1.5,
                     fill_opacity=opacity).move_to((x, y, 0))


def node(obj, x, y, color, width=2.8):
    return VGroup(block(x, y, width, .88, color, .16), obj.move_to((x, y, 0)))


def meter(x, y, width, fraction, color):
    filled = width * fraction
    return VGroup(block(x + width / 2, y, width, .32, color, .10),
                  block(x + filled / 2, y, filled, .32, color, .78))


def training(k):
    row = E["slider"][max(0, k - 2)]
    g = VGroup(node(label("Stores", 0, 0, color=BLUE), -3.6, 1.79, BLUE))
    old = E["p_old"][0]
    for name, value, y, color in [
        ("old", old, -.92, AMBER),
        ("new", row["new"], .46, BLUE),
    ]:
        if k == 0 and name == "new":
            continue
        g.add(math(rf"\pi_{{\rm {name}}}={value:.2f}", -3.6, y + .43, color=color),
              meter(-5.9, y, 4.6, value, color))

    if k < 2:
        g.add(label("回报与价值", 3.25, 1.85))
        for symbol, value, y, color in [("G", 2.008, .85, GREEN), ("V", 1.01, -.45, PLUM)]:
            g.add(math(rf"{symbol}={value}", 3.25, y + .36, color=color),
                  meter(.8, y - .12, 4.9, value / 2.2, color))
        g.add(math(r"A=G-V\approx1.00", 3.25, -1.58, color=PLUM))
    else:
        # Both curves and the moving point share one affine coordinate system.
        def point(rho, objective):
            return (.65 + (rho - .6) * 6.9, -.96 + (objective - .6) * 3.35, 0)

        def segment(a, b, color):
            return Line(point(*a), point(*b), color=color, stroke_width=4)

        g.add(label("正优势目标", 3.4, 2.28),
              segment((.6, .6), (1.42, .6), MUTED),
              segment((.6, .6), (.6, 1.45), MUTED))
        for bound in [.8, 1.2]:
            x, _, _ = point(bound, .6)
            g.add(DashedLine(point(bound, .6), point(bound, 1.42), color=RED, stroke_width=2),
                  math(f"{bound:.2f}", x, -1.30))
        g.add(DashedLine(point(1.2, 1.2), point(1.42, 1.42), color=MUTED),
              segment((.6, .6), (1.2, 1.2), PLUM),
              segment((1.2, 1.2), (1.42, 1.2), PLUM),
              Dot(point(float(row["ratio"]), float(row["objective"])), radius=.12, color=GREEN),
              math(r"\rho", 6.35, -1.26),
              math(r"L=\min(\rho A,\operatorname{clip}(\rho,0.80,1.20)A)", 3.1, -1.96, 6.4))
    if k:
        g.add(math(rf"\rho={row['new']:.2f}/{old:.2f}={row['ratio']}", -3.6, -1.96))
    return g


def arrow(x, y, u, v):
    return Arrow((x, y, 0), (u, v, 0), buff=.05, color=MUTED, stroke_width=3)


def next_batch():
    g = VGroup()
    for x, name, color in [(-4.4, "示范", BLUE), (0, "排序", PLUM), (4.4, "PPO-ptx", GREEN)]:
        g.add(node(label(name, 0, 0), x, .52, color))
    return g.add(arrow(-3, .52, -1.45, .52), arrow(1.43, .52, 2.98, .52),
                 label("预训练样本", 4.4, 2.08, color=AMBER), arrow(4.4, 1.8, 4.4, 1.02),
                 line(4.4, .08, 4.4, -1.24), arrow(4.4, -1.24, 2.55, -1.24),
                 math(r"x\longrightarrow\pi_{\rm new}\longrightarrow y", 0, -1.24, color=BLUE))


def evaluation(question):
    g = VGroup(node(math(r"x_{\rm test}", 0, 0), -5.2, .35, BLUE, 2))
    for y, name in [(1.35, "a"), (-.67, "b")]:
        g.add(arrow(-4.16, .35, -2.95, y),
              node(math("y_" + name, 0, 0), -2, y, PLUM, 1.8))
    if question:
        for y in (1.35, -.67):
            g.add(arrow(-1.05, y, 1.95, .35))
        return g.add(label("新标注员", 3.55, 1.5),
                     node(math("?", 0, 0), 3.55, .35, GREEN))
    g.add(label("175B PPO-ptx 偏好率", 3.2, 2.35, color=GREEN))
    for name, pct, err, y in [("GPT-3", 85, 3, 1.1), ("少样本 GPT-3", 71, 4, -.65)]:
        g.add(label(name, 1.6, y + .42), math(rf"({pct}\pm{err})\%", 4.9, y + .42),
              meter(.5, y - .12, 5.5, pct / 100, GREEN))
        x = .5 + 5.5 * pct / 100
        span = 5.5 * err / 100
        g.add(line(x - span, y - .12, x + span, y - .12, PLUM),
              Dot((x, y - .12, 0), radius=.07, color=PLUM))
        for end in [x - span, x + span]:
            g.add(line(end, y - .27, end, y + .03, PLUM))
    return g


class Scene05ClippedUpdate(AcademicScene):
    scene_id = "scene_05_clipped_update"

    def construct(self):
        audio = ROOT / "output" / "audio"
        timings = json.loads((audio / "narration_timings.json").read_text("utf-8-sig"))
        timing = next(s for s in timings["scenes"] if s["scene_id"] == self.scene_id)
        grid = self.add_paper_backdrop(show_grid=True)
        for ln in grid:
            if ln.get_top()[1] < -2.90:
                ln.set_stroke(opacity=0)
            elif ln.get_bottom()[1] < -2.90:
                start = ln.get_start()
                start[1] = -2.90
                ln.put_start_and_end_on(start, ln.get_end())
        self.add_section_header("EP 25", "裁剪更新")
        badge = make_paper_badge("Ouyang et al., 2022 · InstructGPT").shift(LEFT*.25 + DOWN*.15)
        tag = label("示例", -5.95, 2.78, color=AMBER)
        self.add(badge, tag)
        prev = None
        for k, beat in enumerate(timing["beats"]):
            if self.time < beat["start"]:
                self.wait_until(beat["start"])
            self.add_sound(str(audio / beat["audio_path"]))
            frame = training(k) if k < 5 else next_batch() if k == 5 else evaluation(k == 7)
            if k == 6:
                self.remove(tag)
            if k in (3, 4):
                self.play(ReplacementTransform(prev, frame), run_time=.8)
            else:
                animations = [FadeIn(frame)]
                if prev is not None:
                    animations.append(FadeOut(prev))
                self.play(*animations, run_time=.55)
            prev = frame
        self.wait_until(timing["scene_duration"])
