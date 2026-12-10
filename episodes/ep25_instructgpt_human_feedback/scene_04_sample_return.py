from manim import LEFT, Rectangle, VGroup

from academy_ui.theme import PAPER_BG
from episodes.ep25_instructgpt_human_feedback.figures import BLUE, PreferenceScene, label, math


class Scene04SampleReturn(PreferenceScene):
    chapter = 3

    def construct(self):
        # Keep the conditioning prompt visible as the three token columns evolve.
        card = Rectangle(width=5.65, height=1.16, color=BLUE, stroke_width=1.5)
        card.move_to((-3.35, -0.97, 0))
        tab = Rectangle(width=0.72, height=card.height, color=BLUE, fill_opacity=1)
        tab.align_to(card, LEFT).set_y(card.get_y())
        symbol = math("x", tab.get_x(), tab.get_y(), color=PAPER_BG)
        prompt = label("What is the purpose of the list C\nin the code below?",
                       -2.99, card.get_y(), width=4.55)
        self.add(VGroup(card, tab, symbol, prompt))
        super().construct()
