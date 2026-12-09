from manim import Circle, DashedLine, Dot, Line, Rectangle, VGroup
from academy_ui.theme import ACCENT_RED, HEAD_PLUM, INK, QUERY_BLUE, VALUE_GREEN
from xl_stage import Chapter, WORDS, at, edge, eq, label, tile


class Scene05GradientBoundary(Chapter):
    title = "梯度"

    def diagram(self, i):
        g = VGroup()
        for seg,x in enumerate([-4.5,0,4.5]):
            for r in range(2):
                g.add(tile(label(WORDS[2*seg+r],x+.8*(2*r-1),2.04)))
        for x,y in [(-4.5,-1.42),(0,-.3),(4.5,.9)]:
            g.add(Dot(at(x,y),radius=.12,color=VALUE_GREEN))
        g.add(Rectangle(width=2.25,height=.82,color=HEAD_PLUM).move_to(at(0,-.3)),
              eq(r"M=2",0,-1.14))
        if i>=1:
            g.add(Circle(radius=.22,color=HEAD_PLUM).move_to(at(0,-.3)))
        if i>=2:
            g.add(edge(.2,-.24,4.32,.86,VALUE_GREEN))
        if i>=3:
            g.add(edge(-4.3,-1.37,-.23,-.36,VALUE_GREEN))
        if i>=4:
            g.add(eq(r"\mathcal L",5.52,1.3,ACCENT_RED),edge(5.3,1.16,4.74,.99,ACCENT_RED))
            g.add(DashedLine(at(4.48,.69),at(4.48,-.61),color=ACCENT_RED),
                  eq(r"W^n_{k,E}",4.48,-.96,ACCENT_RED))
        if i>=5:
            g.add(DashedLine(at(4.25,.66),at(1.28,-.12),color=ACCENT_RED))
            for x in [1.15,1.25]:
                g.add(Line(at(x,-.48),at(x,.26),color=ACCENT_RED))
        if i>=6:
            g.add(eq(r"\mathrm{SG}(m)=m,\quad \partial\,\mathrm{SG}(m)/\partial m=0",0,-2.17))
        if i==7:
            for x,y in [(-4.5,-1.42),(0,-.3),(4.5,.9)]:
                g.add(Circle(radius=.26,color=VALUE_GREEN).move_to(at(x,y)))
        return g
