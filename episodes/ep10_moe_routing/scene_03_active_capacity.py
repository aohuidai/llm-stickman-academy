from episodes.ep10_moe_routing.routing_art import *


class Scene03ActiveCapacity(RoutingScene):
    sid, title = "scene_03_active_capacity", "容量剖面"

    def frame(self, i):
        if i < 2:
            g = row(tile(r"\mathrm{Attn}",QUERY_BLUE,1.6),math(r"\longrightarrow"),bank().scale(.65))
            return "Fig. 1 · Table 1",g,[r"x\to\mathrm{MoE}(x)",r"\mathrm{GQA}:\quad n_q=32,\quad n_{kv}=8"][i]
        if i == 2:
            return "Table 1", row(rect(2,.6,HEAD_PLUM),rect(2,.6,HEAD_PLUM),rect(.6,2,VALUE_GREEN)),r"3dh,\quad d=4096,\quad h=14336"
        if i == 3:
            grid = VGroup()
            for layer in range(32):
                grid.add(row(*(rect(.61,.09,HEAD_PLUM if (j-layer)%8 in (1,2) else RULE_LINE,.65)
                               for j in range(8)),gap=.06))
            return "Table 1 · 示例",grid.arrange(-UP,buff=.025),r"32\times8,\qquad K=2"
        def strip(active):
            return row(rect(.32,.62,QUERY_BLUE,.58),
                       *(rect(1,.62,HEAD_PLUM if j in active else RULE_LINE,.5 if j in active else .05)
                         for j in range(8)),gap=.015)
        g = VGroup(strip(range(8)))
        if i >= 5:
            g.add(strip((1,2) if i != 7 else (2,4))).arrange(-UP,buff=.35)
        return ("§2.1" if i!=7 else "§2.1 · 示例"),g,[r"N_{\rm total}\approx47\,\mathrm B",r"N_{\rm active}\approx13\,\mathrm B",r"\frac{13}{47}>\frac28",r"n=8,\quad K=2"][i-4]
