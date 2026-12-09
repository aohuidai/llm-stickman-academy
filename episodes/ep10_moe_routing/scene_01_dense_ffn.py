from episodes.ep10_moe_routing.routing_art import *


class Scene01DenseFfn(RoutingScene):
    sid, title = "scene_01_dense_ffn", "稠密前馈"

    def frame(self, i):
        if i < 2:
            g = code_lines()
            if i:
                g = row(g, math(r"\longrightarrow"), tile("x", QUERY_BLUE))
            return "Fig. 8 · Python", g, [r"\mathrm{Layer}\ 0", r"x\in\mathbb R^{1\times4096}"][i]
        if i < 5:
            h = (1.4, 2.8, 2.8)[i-2]
            upper = rect(h, .55, HEAD_PLUM).shift(UP*.48)
            lower = upper.copy().shift(-UP*.96)
            down = rect(.58, h, VALUE_GREEN).shift(RIGHT*3)
            x = tile("x", QUERY_BLUE).shift(LEFT*3)
            g = VGroup(x, upper, lower, down)
            for block in (upper, lower):
                g.add(link(x.get_right(), block.get_left()), link(block.get_right(), down.get_left()))
            if i == 4:
                for j in range(1, 8):
                    g.add(Line(point(-h/2+j*h/8, -.77), point(-h/2+j*h/8,.77), color=PAPER_BG))
            return "SwiGLU", g, [r"d\to h\to d",r"h\to 2h:\quad 3dh\to6dh",r"N_{\rm active}\;?\;N_{\rm total}"][i-2]
        return ("Fig. 1" if i == 5 else "Fig. 1 · 示例", bank(() if i == 5 else (1,2)),
                [r"n=8",r"K=2",r"\ell=xW_g"][i-5])
