from episodes.ep30_qlora_quantized_finetuning.qlora_visuals import (
    BeatScene, VGroup, np, Q, Z, INDEX, QUERY_BLUE, KEY_AMBER, VALUE_GREEN,
    ACCENT_RED, math, rect, line, arrow, axis, pos, dots, histogram, ticks,
)


class Scene02Nf4Grid(BeatScene):
    scene_id = "scene_02_nf4_grid"
    heading = "四位码尺"
    formulas = [
        "2^4=16",
        "Z\\sim\\mathcal N(0,1)",
        "q_i\\in[-1,1]",
        "q_7=0",
        "k_j=\\arg\\min_i|z_j-q_i|",
        "0.25-0.246112\\ldots",
        "10=(1010)_2",
        "-0.09105,\\;0,\\;0.07958"
    ]

    def transition_start(self, i):
        if i == 4:
            return VGroup(VGroup(axis(), ticks(), dots(Z)),
                          math(self.formulas[i], 4.13, .2, width=4.2))
        return None

    def diagram(self, i):
        group = VGroup(axis(), ticks())
        if i < 4:
            group.add(histogram())
        if i == 1:
            points = np.linspace(-1, 1, 61)
            for a, b in zip(points, points[1:]):
                group.add(line(pos(a), 1.45+.64*np.exp(-5*a*a), pos(b),
                               1.45+.64*np.exp(-5*b*b), KEY_AMBER))
        if i == 2:
            for k in (0, 7):
                group.add(line(pos(Q[k]), -1.36, pos(Q[k+1]), -1.36, KEY_AMBER))
        if i == 3:
            group.add(arrow(pos(0), .9, pos(0), -.76, VALUE_GREEN))
        if i == 4:
            group.add(dots(Q[INDEX]))
        if i == 5:
            group.add(line(-4.3, .7, -.5, .7, ACCENT_RED),
                      math("q_{10}", -4.3, 1.2), math("0.25", -.5, 1.2))
        if i == 6:
            for j, bit in enumerate("1010"):
                x = -4.2+j
                group.add(rect(x, .7, .82, .86, QUERY_BLUE), math(bit, x, .7))
        if i == 7:
            for v in Q[6:9]:
                x = -2.4+22*v
                group.add(line(x, .54, x, 1.04, VALUE_GREEN))
            group.add(line(-4.5, .75, -.56, .75))
        return group
