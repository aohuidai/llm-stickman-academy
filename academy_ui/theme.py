"""Shared paper palette, scene coordinates and absolute-time choreography."""
from manim import MovingCameraScene, VGroup, Line, Text, RIGHT, LEFT, config

FRAME_WIDTH, FRAME_HEIGHT = 14.222, 8.0
HEADER_Y = (3.25, 3.85)
STAGE_X, STAGE_Y = (-6.55, 6.55), (-2.65, 3.05)
SUBTITLE_Y = (-3.85, -2.90)

PAPER_BG, CARD_BG = "#F8F5EE", "#F1ECE1"
GRID_LINE, RULE_LINE = "#E5DFD2", "#CFC7B8"
INK, MUTED = "#1E2430", "#5A6475"
QUERY_BLUE, KEY_AMBER, VALUE_GREEN = "#1D4ED8", "#B45309", "#047857"
ACCENT_RED, HEAD_PLUM = "#B91C1C", "#6D28D9"
HEAD_PALETTE = (HEAD_PLUM, QUERY_BLUE, KEY_AMBER, VALUE_GREEN, ACCENT_RED,
                "#316978", "#89546D", "#627139")
SERIF_FONT, SANS_FONT, MONO_FONT = "Noto Serif SC", "Noto Sans SC", "Consolas"


class AcademicScene(MovingCameraScene):
    def __init__(self, *args, **kwargs):
        config.frame_width, config.frame_height = FRAME_WIDTH, FRAME_HEIGHT
        super().__init__(*args, **kwargs)
        self.camera.background_color = PAPER_BG

    def add_paper_backdrop(self, show_grid=True):
        grid = VGroup()
        if show_grid:
            for x in range(-14, 15):
                grid.add(Line((x/2, -4, 0), (x/2, 4, 0)))
            for y in range(-8, 9):
                grid.add(Line((-7.111, y/2, 0), (7.111, y/2, 0)))
            grid.set_stroke(GRID_LINE, width=0.55, opacity=0.38).set_z_index(-10)
            self.add(grid)
        return grid

    def add_section_header(self, ep_tag, chapter_title):
        labels = VGroup(Text(ep_tag, font=MONO_FONT, font_size=19, color=MUTED),
                        Text(chapter_title, font=SERIF_FONT, font_size=24, color=INK))
        labels.arrange(RIGHT, buff=0.32)
        labels.scale(min(1, 13.1/labels.width, 0.43/labels.height))
        labels.move_to((-6.55, 3.59, 0), aligned_edge=LEFT)
        rule = Line((-6.55, 3.25, 0), (6.55, 3.25, 0), color=RULE_LINE, stroke_width=1)
        header = VGroup(labels, rule)
        self.add(header)
        return header

    def play_timed(self, target_end_t, *anims):
        self.play(*anims, run_time=max(0.05, target_end_t - self.time))

    def add_to_stage(self, *objects):
        """Validate positioned figures before adding them to the central stage."""
        for obj in objects:
            if (obj.get_left()[0] < STAGE_X[0]-1e-6 or obj.get_right()[0] > STAGE_X[1]+1e-6
                    or obj.get_bottom()[1] < STAGE_Y[0]-1e-6 or obj.get_top()[1] > STAGE_Y[1]+1e-6):
                raise ValueError(f"{type(obj).__name__} exceeds the central stage bounds")
        return self.add(*objects)

    def wait_until(self, target_t):
        self.wait(max(0.05, target_t - self.time))


__all__ = [name for name in globals() if name.isupper() and name not in ("LEFT", "RIGHT")] + ["AcademicScene"]
