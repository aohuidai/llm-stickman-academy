from episodes.ep30_qlora_quantized_finetuning.qlora_visuals import (
    BeatScene, VGroup, QUERY_BLUE, KEY_AMBER, math, rect, line, arrow,
)


class Scene03DoubleQuantization(BeatScene):
    scene_id = "scene_03_double_quantization"
    heading = "尺度账本"
    formulas = [
        "(k_j)_{j=0}^{63},\\ a_0",
        "32/64=0.50",
        "\\mu=(2+4)/2=3",
        "a_0-\\mu=-1",
        "c_2:\\mathrm{FP8}",
        "c_1:\\mathrm{FP32}",
        "\\frac{8}{64}+\\frac{32}{64\\cdot256}\\approx0.127",
        "4.500-4.127\\approx0.373"
    ]

    def diagram(self, i):
        g = VGroup()
        if i >= 6:
            for row, overhead in enumerate([.5, .126953125]):
                y = 1-row*1.5
                g.add(rect(-3.3, y, 4.8, .62, QUERY_BLUE, .65),
                      rect(-.9+.6*overhead, y, 1.2*overhead, .62, KEY_AMBER, .9),
                      math("4", -3.3, y), math(f"{overhead:.3f}", -.65, y-.58))
            return g
        for j in range(8):
            x = -5.65+.85*j
            g.add(rect(x, 1.45, .78, .52, QUERY_BLUE),
                  math("1010" if j == 0 else r"\cdots", x, 1.45, size=19))
        for j in range(1 if i < 2 else 8):
            x = -5.65+.85*j
            v = (2, 4)[j%2]
            if i == 3:
                g.add(arrow(x, -.44, x, -.44+.58*(v-3), KEY_AMBER))
            else:
                g.add(rect(x, -.44, .77, .54, KEY_AMBER),
                      math(str(v if i < 4 else v-3), x, -.44, size=23))
        if i == 5:
            g.add(line(-5.98, -.99, .63, -.99), math(r"256\to c_1=1", -2.68, -1.55))
        return g
