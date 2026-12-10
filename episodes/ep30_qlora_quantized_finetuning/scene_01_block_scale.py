from episodes.ep30_qlora_quantized_finetuning.qlora_visuals import (
    BeatScene, VGroup, Z, QUERY_BLUE, KEY_AMBER, math, rect, line, axis, pos, dots,
    histogram,
)


class Scene01BlockScale(BeatScene):
    scene_id = "scene_01_block_scale"
    heading = "分块缩放"
    formulas = [
        "65\\,\\mathrm{B}",
        "W\\to(w_j)_j",
        "B=64",
        "w_0=0.50",
        "a=\\max_j |w_j|=2.00",
        "z_j=w_j/a",
        "0.50/2.00=0.25",
        "\\sum_k n_k=64"
    ]

    def transition_start(self, i):
        if i == 5:
            return VGroup(VGroup(axis(), dots(Z), math("-2", pos(-1), -1.37),
                                 math("2", pos(1), -1.37)),
                          math(r"w_j", 4.13, .2))
        return None

    def diagram(self, i):
        group = VGroup()
        if i < 5:
            for j, v in enumerate(Z):
                if i in (1, 2):
                    x, y, w, h = -6+.107*j, .3, .096, .65
                else:
                    x, y, w, h = -4.3+.51*(j%8), 1.8-.48*(j//8), .48, .44
                color = KEY_AMBER if i == 4 and abs(v) == 1 else QUERY_BLUE
                group.add(rect(x, y, w, h, color, .09+.7*abs(v)))
            if i == 2:
                group.add(line(-6.05, -.25, .79, -.25), math("64", -2.6, -.6))
            if i == 4:
                group.add(math("+2", -3.79, 1.8, size=21), math("-2", -3.28, 1.8, size=21))
            return group
        group.add(axis(), histogram() if i == 7 else dots(Z))
        group.add(math("-1", pos(-1), -1.37), math("1", pos(1), -1.37))
        if i >= 6:
            group.add(line(pos(.25), -1.17, pos(.25), -.65, QUERY_BLUE),
                      math("0.25", pos(.25), -1.55, QUERY_BLUE))
        return group
