"""Native vector primitives and beat timing for the five Switch scenes."""
import json
from pathlib import Path

from manim import Arrow, DashedLine, FadeIn, FadeOut, Line, MathTex, Rectangle, Text, Transform, VGroup
from academy_ui.theme import (
    AcademicScene, INK, MUTED, RULE_LINE, QUERY_BLUE as BLUE, KEY_AMBER as AMBER,
    HEAD_PLUM as PLUM, VALUE_GREEN as GREEN, ACCENT_RED as RED, SANS_FONT,
)


def math(tex, x, y, color=INK, size=32):
    return MathTex(tex, color=color, font_size=size).move_to((x, y, 0))


def box(x, y, w, h, color=RULE_LINE, fill=0):
    return Rectangle(width=w, height=h, color=color, stroke_width=2,
                     fill_opacity=fill).move_to((x, y, 0))


def edge(x, y, u, v, color=MUTED, dashed=False):
    points = ((x, y, 0), (u, v, 0))
    if dashed:
        return DashedLine(*points, color=color, stroke_width=1.5)
    return Arrow(*points, color=color, buff=0, stroke_width=2, max_tip_length_to_length_ratio=.14)


def token(i, x, y, color=BLUE):
    return math(fr"x_{i+1}", x, y, color)


class SwitchScene(AcademicScene):
    def construct(self):
        root = Path(__file__).parent
        # Manim may assign an import name based on the absolute file path.
        import inspect
        sid = Path(inspect.getfile(type(self))).stem
        audio = root / "output" / "audio"
        timings = json.loads((audio / "narration_timings.json").read_text("utf-8-sig"))
        timeline = next(s for s in timings["scenes"] if s["scene_id"] == sid)
        self.add_section_header("EP 18", self.title)
        self.add(Text("示例", color=MUTED, font=SANS_FONT, font_size=20).move_to((6, 2.77, 0)))
        previous = {}
        for i, beat in enumerate(timeline["beats"]):
            self.add_sound(str(audio / beat["audio_path"]), time_offset=max(0, beat["start"]-self.time))
            frame = self.frame_objects(i)
            animations = [FadeOut(obj) for k, obj in previous.items() if k not in frame]
            for k, target in frame.items():
                if k in previous:
                    animations.append(Transform(previous[k], target))
                    frame[k] = previous[k]
                else:
                    animations.append(FadeIn(target))
            if self.time < beat["start"]:
                self.wait_until(beat["start"])
            self.play(*animations, run_time=min(.85, (beat["end"]-beat["start"])*.75))
            previous = frame
        self.wait_until(timeline["scene_duration"])
