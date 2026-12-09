from manim import Line, Rectangle, VGroup
from academy_ui.theme import HEAD_PLUM, KEY_AMBER, QUERY_BLUE, RULE_LINE, VALUE_GREEN
from xl_stage import Chapter, EX, WORDS, X, at, edge, eq, label, words


class Scene04MaskedScores(Chapter):
    title = "打分"

    def diagram(self, i):
        g = words()
        stages = [None,"content","position","position","score","score","probability","probability"]
        for row,word in enumerate(WORDS[2:4]):
            y=.84-row*1.02
            g.add(label(word,-5.95,y,QUERY_BLUE))
            for j,x in enumerate(X):
                box=Rectangle(width=1.72,height=.84,color=RULE_LINE).move_to(at(x,y))
                g.add(box)
                if i:
                    val=EX[stages[i]][row][j]
                    masked=i==5 and row==0 and j==3
                    g.add(eq(r"-\infty" if masked else f"{val:.2f}",x,y+.12))
                    if not masked and abs(val)>.001:
                        scale=.7 if i>=6 else .2
                        g.add(Line(at(x,y-.22),at(x+val*scale,y-.22),stroke_width=6,
                                   color=VALUE_GREEN if i>=6 else HEAD_PLUM if i in (2,3) else KEY_AMBER))
        formulas=[r"A\in\mathbb R^{2\times4}",r"q_i k_j+u k_j=(0.75+0.25)k_j",
                  r"q_i r_{i-j}+v r_{i-j}=(0.75+0.25)\cos(i-j)",
                  r"3.00+\cos(2)",r"3.00+\cos(2)\approx2.58",r"j>i\Rightarrow A_{ij}=-\infty",
                  r"p_{ij}=\exp(A_{ij})/\sum_t\exp(A_{it})",r"\sum_j p_{2j}V_j\approx0.75"]
        g.add(eq(formulas[i],0,-2.15))
        if i==7:
            for j,x in enumerate(X[:3]):
                arrow=edge(x,-.74,0,-1.55,VALUE_GREEN)
                arrow.set_stroke(width=1+7*EX["probability"][0][j])
                g.add(arrow)
        return g
