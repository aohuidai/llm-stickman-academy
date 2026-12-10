from episodes.ep30_qlora_quantized_finetuning.qlora_visuals import (
    BeatScene, VGroup, np, QUERY_BLUE, KEY_AMBER, HEAD_PLUM, math, rect, arrow,
)


class Scene04AdapterGradient(BeatScene):
    scene_id = "scene_04_adapter_gradient"
    heading = "双路梯度"
    formulas = [
        "\\hat a_0=(-1)\\times1+3=2",
        "2q_{10}=0.4922246\\ldots",
        "\\hat w_0=0.4921875",
        "X=e_1^\\top,\\quad L_1=e_1",
        "Y=0.4921875+0.25=0.7421875",
        "\\partial E/\\partial Y=1",
        "\\nabla_{L_1}E=0.25e_1,\\ \\nabla_{L_2}E=1",
        "W^{\\mathrm{NF4}}_{0}=(1010)_2"
    ]

    def diagram(self, i):
        g = VGroup()
        if i < 3:
            stages = [[r"c_2=-1", r"\mu=3", "2"], ["1010", "q_{10}", "2q_{10}"],
                      [r"2q_{10}", r"\mathrm{BF16}", r"X\hat W"]][i]
            for j, s in enumerate(stages):
                x = -5.2+2.4*j
                g.add(rect(x, .4, 1.52, .98, KEY_AMBER if i == 0 else QUERY_BLUE),
                      math(s, x, .4, size=29))
                if j < 2:
                    g.add(arrow(x+.77, .4, x+1.6, .4))
            return g
        nodes = [(-5.7, 0, "X"), (-3, 1.3, r"\hat W"), (-4.1, -1, "L_1"),
                 (-1.9, -1, "L_2"), (.6, 0, "+")]
        for a, b, c in [(0,1,QUERY_BLUE),(1,4,QUERY_BLUE),(0,2,HEAD_PLUM),
                        (2,3,HEAD_PLUM),(3,4,HEAD_PLUM)]:
            start, end = nodes[a][:2], nodes[b][:2]
            if i in (5, 6):
                start, end = end, start
            diff = np.subtract(end, start)
            offset = diff/np.linalg.norm(diff)*.48
            g.add(arrow(*(start+offset), *(end-offset), c))
        for j, (x,y,s) in enumerate(nodes):
            color = HEAD_PLUM if j in (2,3) else QUERY_BLUE
            g.add(rect(x,y,.87,.86,color,.7 if i >= 6 and j in (2,3) else .23),
                  math(s,x,y))
        if i >= 4:
            g.add(math("0.25", -.87, -.98, HEAD_PLUM, 24))
        if i >= 6:
            g.add(math("0.25", -4.1,-1.75), math("1",-1.9,-1.75))
        return g
