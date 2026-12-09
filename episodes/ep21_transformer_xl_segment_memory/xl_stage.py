"""Paper-stage geometry and beat playback shared by the five chapters."""
import json
from pathlib import Path

import numpy as np
from manim import Arrow, Dot, FadeIn, Line, MathTex, Rectangle, Text, Transform, VGroup
from academy_ui.theme import AcademicScene, INK, MUTED, SANS_FONT, RULE_LINE

ROOT = Path(__file__).parent
EX = json.loads((ROOT / "paper_brief.json").read_text(encoding="utf8"))["example"]
WORDS = sum(EX["segments"], [])
X = [-4.5, -1.5, 1.5, 4.5]


def at(x, y):
    return np.array([x, y, 0.])


def label(s, x, y, color=INK):
    return Text(s, font=SANS_FONT, font_size=26, color=color).move_to(at(x, y))


def eq(s, x, y, color=INK):
    return MathTex(s, font_size=32, color=color).move_to(at(x, y))


def tile(obj, color=RULE_LINE, w=1.5, h=.55):
    return VGroup(Rectangle(width=w, height=h, color=color, stroke_width=2,
                            fill_color=color, fill_opacity=.08).move_to(obj), obj)


def edge(x1, y1, x2, y2, color):
    return Arrow(at(x1, y1), at(x2, y2), buff=.06, color=color, stroke_width=3,
                 max_tip_length_to_length_ratio=.18)


def words(count=4, y=1.85):
    return VGroup(*(tile(label(s, x, y)) for s, x in zip(WORDS[:count], X)))


class Chapter(AcademicScene):
    def construct(self):
        cfg = json.loads((ROOT / "episode_config.json").read_text(encoding="utf8"))
        sid = next(s["scene_id"] for s in cfg["scenes"] if s["class_name"] == type(self).__name__)
        audio = ROOT / "output" / "audio"
        timing = json.loads((audio / "narration_timings.json").read_text(encoding="utf-8-sig"))
        scene = next(s for s in timing["scenes"] if s["scene_id"] == sid)
        self.add_section_header("EP 21", self.title)
        self.add_to_stage(label("示例", 5.93, 2.66, MUTED))
        previous = None
        for i, beat in enumerate(scene["beats"]):
            self.wait_until(beat["start"])
            self.add_sound(str(audio / beat["audio_path"]))
            frame = self.diagram(i)
            if previous is None:
                previous = frame
                anim = FadeIn(frame)
            else:
                anim = Transform(previous, frame)
            self.play(anim, run_time=min(.85, beat["end"] - beat["start"]))
        self.wait_until(scene["scene_duration"])
