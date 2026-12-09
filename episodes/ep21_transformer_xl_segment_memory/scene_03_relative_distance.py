import numpy as np
from manim import ArcBetweenPoints, Circle, Dot, Line, VGroup
from academy_ui.theme import HEAD_PLUM, KEY_AMBER, QUERY_BLUE
from xl_stage import Chapter, X, at, eq, words


class Scene03RelativeDistance(Chapter):
    title = "距离"

    def diagram(self, i):
        g = words()
        axis = VGroup(Line(at(-5.65,.77),at(5.65,.77),color=KEY_AMBER))
        for j,x in enumerate(X):
            axis.add(Line(at(x,.68),at(x,.86),color=KEY_AMBER))
            axis.add(eq(str(j%2 if i<3 else 2-j),x,1.16))
        g.add(axis)
        if i>=1:
            g.add(Dot(at(1.5,.77),color=QUERY_BLUE))
        if i==2:
            for x in [X[0],X[2]]:
                g.add(eq("U_0",x,-.1,HEAD_PLUM))
        if i>=4:
            for j in [2,1]:
                g.add(ArcBetweenPoints(at(X[j],.64),at(X[j-1],.64),angle=-1,color=HEAD_PLUM).add_tip())
        if i>=5:
            g.add(Circle(radius=.12,color=QUERY_BLUE).move_to(at(1.5,.65)))
        if i>=6:
            for delta,x in [(2,-3),(0,2)]:
                center=at(x,-1.22)
                tip=center+.73*at(np.cos(delta),np.sin(delta))
                foot=at(tip[0],center[1])
                g.add(Circle(radius=.73,color=HEAD_PLUM).move_to(center),Line(center,tip,color=HEAD_PLUM))
                if delta:
                    g.add(Line(tip,foot,color=QUERY_BLUE))
                g.add(Dot(foot,color=KEY_AMBER),eq(r"\cos(%d)=%.2f"%(delta,np.cos(delta)),x,-2.34))
        if i==7:
            g.shift(at(.35,0))
        return g
