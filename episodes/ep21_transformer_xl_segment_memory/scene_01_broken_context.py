from manim import ArcBetweenPoints, Cross, DashedLine, Line, Rectangle, VGroup
from academy_ui.theme import ACCENT_RED, KEY_AMBER, QUERY_BLUE, RULE_LINE
from xl_stage import Chapter, X, WORDS, at, eq, label, tile, words


class Scene01BrokenContext(Chapter):
    title = "段界"

    def diagram(self, i):
        if i < 3:
            g = words(2 if i == 0 else 4, .3)
            if i == 1:
                g.add(ArcBetweenPoints(at(1.5,.7), at(-4.5,.7), angle=1, color=QUERY_BLUE).add_tip())
            if i == 2:
                g.add(DashedLine(at(0,-1.4), at(0,2), color=ACCENT_RED))
                for x1,x2 in [(1.5,.22),(-.22,-4.5)]:
                    g.add(Line(at(x1,1), at(x2,1), color=QUERY_BLUE))
            return g
        g = words()
        for r, word in enumerate(WORDS[:4]):
            y = 1.1-r*.72
            g.add(label(word,-5.95,y))
            for j,x in enumerate(X):
                visible = j <= r and j//2 == r//2
                active = i >= 4 and visible
                box = Rectangle(width=1.45,height=.61,color=RULE_LINE,stroke_width=1.5,
                                fill_color=KEY_AMBER,fill_opacity=.48 if active else 0).move_to(at(x,y))
                g.add(box)
                if i >= 5 and r == 2 and j == 0:
                    g.add(Cross(box,stroke_color=ACCENT_RED,stroke_width=3))
        if i >= 5:
            g.add(Rectangle(width=10.65,height=.68,color=QUERY_BLUE).move_to(at(0,-.34)))
        if i == 6:
            g.add(DashedLine(at(-5.3,-1.47),at(-.7,-1.47),color=ACCENT_RED))
        if i == 7:
            g.add(eq(r"h_\tau^{n-1}",0,-2.16),tile(label("凯肖",-2,-2.16)),tile(label("回稳",2,-2.16)))
        return g
