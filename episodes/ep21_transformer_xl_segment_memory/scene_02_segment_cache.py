from manim import VGroup
from academy_ui.theme import HEAD_PLUM, KEY_AMBER, QUERY_BLUE, VALUE_GREEN
from xl_stage import Chapter, WORDS, edge, eq, label, tile


class Scene02SegmentCache(Chapter):
    title = "缓存"

    def diagram(self, i):
        from xl_stage import EX
        g = VGroup()
        for r,word in enumerate(WORDS[:2 if i<2 else 4]):
            y=1.35-r*.75
            g.add(tile(label(word,-5,y),HEAD_PLUM if r<2 else QUERY_BLUE))
            g.add(tile(eq(r"h_{%d}"%r,-2.8,y),HEAD_PLUM if r<2 else QUERY_BLUE))
        if i == 0:
            for layer in range(3):
                g.add(eq(r"h_\tau^{%d}"%layer,layer*1.8+.4,.95-layer*.55))
        if i >= 1:
            g.add(eq(r"h_{\tau}^{n-1}",-3.8,2.15,HEAD_PLUM))
        if i >= 3:
            g.add(eq(r"(2+2)\times d",-3.4,-2.1))
        for start,x,tag,color,indices in [(4,.6,"K",KEY_AMBER,range(4)),(5,2.75,"V",VALUE_GREEN,range(4)),(6,4.95,"Q",QUERY_BLUE,range(2,4))]:
            if i >= start:
                g.add(eq(tag,x,2.12,color))
                for r in indices:
                    g.add(tile(eq(f"{EX[tag][r-2 if tag=='Q' else r]:.2f}",x,1.35-r*.75,color),color))
        if i in (4,5):
            g.add(edge(-1.95,.35,-.25,.35,KEY_AMBER))
        if i >= 6:
            g.add(eq(r"Q=H_{\rm cur}W_q^\top",3,-2.1,QUERY_BLUE))
        if i == 7:
            for r in (0,2):
                g.add(edge(4.9,-.49,.65,1.03-r*.75,QUERY_BLUE))
        return g
