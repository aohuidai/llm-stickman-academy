from episodes.ep30_qlora_quantized_finetuning.qlora_visuals import (
    BeatScene, VGroup, Polygon, np, QUERY_BLUE, KEY_AMBER, VALUE_GREEN, HEAD_PLUM,
    ACCENT_RED, math, line, arrow, tag,
)


class Scene05PagedOptimizer(BeatScene):
    scene_id = "scene_05_paged_optimizer"
    heading = "分页峰值"
    formulas = [
        "t\\longrightarrow",
        "W^{\\mathrm{NF4}},c_1,c_2,\\mu",
        "L_1,L_2,\\ m,v",
        "M_{\\mathrm{GPU}}",
        "\\mathrm{GPU}\\to\\mathrm{CPU}",
        "\\mathrm{CPU}\\to\\mathrm{GPU}",
        "t_{\\rm transfer}\\gtrsim D/B_{\\rm link}",
        "1010,\\quad L'_1,L'_2"
    ]

    def diagram(self, i):
        g = VGroup()
        xs = np.array([-6., -4.8, -3.6, -2.8, -2.65, -2., -1., -.8, .9])
        bottom = np.full(len(xs), -1.65)
        def band(height, color):
            top = bottom + height
            vertices = [(x,y,0) for x,y in zip(xs,bottom)]
            vertices.extend((x,y,0) for x,y in reversed(list(zip(xs,top))))
            g.add(Polygon(*vertices, color=color, stroke_width=1.5, fill_opacity=.63))
            bottom[:] = top
        band(.91, QUERY_BLUE)
        if i >= 1:
            band(.08, KEY_AMBER)
        if i >= 2:
            band(.29, HEAD_PLUM)
            state = np.full(len(xs), .75)
            if i >= 4:
                state[4:7 if i >= 5 else len(xs)] = .23
            band(state, VALUE_GREEN)
        if i >= 3:
            band(np.array([.12,.34,.58,.94,1.12,1.55,.46,.18,.1]), KEY_AMBER)
            g.add(line(-6,1.63,.96,1.63,ACCENT_RED))
        g.add(line(-6,-1.77,.96,-1.77))
        for x, s in [(-5.55,"前向"),(-3.25,"重算"),(-1.78,"反向"),(.54,"更新")]:
            g.add(tag(s,x,-2.1))
        if i in (4,5,6):
            g.add(math(r"\mathrm{CPU}", -2.2,2.26,VALUE_GREEN))
            g.add(arrow(-2.75,.05,-2.55,2.,VALUE_GREEN))
            if i >= 5:
                g.add(arrow(-1.86,2.,-.87,.06,VALUE_GREEN))
            if i == 6:
                g.add(math(r"\Delta t_1",-3.47,1.92,size=23),
                      math(r"\Delta t_2",-.67,1.92,size=23))
        if i == 7:
            g.add(math("1010",-5.2,-1.22), math("L'_1,L'_2",-.19,-.49,HEAD_PLUM,23))
        return g
