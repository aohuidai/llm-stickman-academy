from episodes.ep10_moe_routing.routing_art import *


class Scene02TopTwo(RoutingScene):
    sid, title = "scene_02_top_two", "两路合流"

    def frame(self, i):
        scores = [0, 2, 1, 0, -1, -2, 0, -1]
        if i < 3:
            g = VGroup()
            for j, score in enumerate(scores):
                col = math([r"\binom{1}{-1}",r"\binom11",r"\binom01",r"\binom1{-1}",
                            r"\binom{-1}0",r"\binom{-1}{-1}",r"\binom00",r"\binom0{-1}"][j])
                parts = VGroup(math(f"E_{j}", MUTED, 22), col)
                if i:
                    val = r"-\infty" if i == 2 and j not in (1,2) else str(score)
                    parts.add(tile(val, KEY_AMBER if j in (1,2) else MUTED, .78))
                g.add(parts.arrange(-UP, buff=.20))
            g.arrange(RIGHT, buff=.24)
            return "示例", g, [r"x=(1,1),\quad W_g:\ 4096\times8\ \mapsto\ 2\times8",
                               r"\ell=xW_g",r"\operatorname{Top2}(\ell)"][i]
        if i in (3,4):
            w = 1/(1+2.718281828459045**-1)
            g = row(rect(7*w,.65,HEAD_PLUM,.46), rect(7*(1-w),.65,VALUE_GREEN,.46),gap=0)
            for block, s in zip(list(g), ("0.73","0.27") if i==4 else ("e^2","e")):
                g.add(math(s).move_to(block))
            return "示例", g, r"G_1=\frac{e^2}{e^2+e},\qquad G_2=\frac{e}{e^2+e}"
        if i == 5:
            return "示例", bank(),r"E_1(x)=(2,0),\quad E_2(x)=(0,4)"
        if i == 6:
            a,b,c = point(-2,-1),point(.924,-1),point(.924,1.1515)
            return "示例", VGroup(link(a,b,HEAD_PLUM),link(b,c,KEY_AMBER),link(a,c,VALUE_GREEN)),r"y=G_1E_1(x)+G_2E_2(x)"
        return "示例", row(tile("x",QUERY_BLUE),math(r"(1,1)\quad\longrightarrow\quad"),tile("y",VALUE_GREEN),math(r"(1.46,1.08)")),r"x,y\in\mathbb R^{1\times d}"
