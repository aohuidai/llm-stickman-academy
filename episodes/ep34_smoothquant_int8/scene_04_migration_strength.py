from episodes.ep34_smoothquant_int8.diagram import *


class Scene04MigrationStrength(BeatScene):
    sid = "scene_04_migration_strength"
    heading = "迁移强度"

    def transition(self, i, old, diagram):
        if i not in (4, 5, 6):
            return super().transition(i, old, diagram)
        start, end = {4:(0,.5), 5:(.5,1), 6:(1,.5)}[i]
        # Hide endpoint labels while the continuous peak values are moving.


        for index in (4, 7, 11, 12):
            old[index].set_opacity(0)

        def update(_group, t):
            alpha = (1-t)*start+t*end
            scale = 81**alpha
            old[3].become(bars([1,81/scale,1], -3.2, QUERY_BLUE))
            old[6].become(bars([1,scale,1], 3.2, KEY_AMBER))
            old[10].move_to([-2+4*alpha,-1.32,0])

        def finish(_scene):
            self.remove(old)
            self.add(diagram)

        return UpdateFromAlphaFunc(old, update, _on_finish=finish)

    def diagram(self, i):
        alpha = [0,0,0,0,.5,1,.5,.5][i]
        s = 81**alpha
        out = example(math_at(r"A_j=\max_t|X_{tj}|",-3.2,2.08,color=QUERY_BLUE),
                      math_at(r"B_j=\max_k|W_{jk}|",3.2,2.08,color=KEY_AMBER))
        if i<=2:
            out.add(grid([1,81,1],-3.2,.75),grid([1,1,1],3.2,.75,KEY_AMBER))
        else:
            for x, vals, color, name in [(-3.2,[1,81/s,1],QUERY_BLUE,r"A/s"),(3.2,[1,s,1],KEY_AMBER,r"Bs")]:
                out.add(bars(vals,x,color),math_at(name+r"=(1,"+f"{vals[1]:g}"+",1)",x,1.5,27,color),
                        Line([x-1.5,-.84,0],[x+1.5,-.84,0],color=RULE_LINE))
        if i>=2:
            out.add(Line([-2,-1.32,0],[2,-1.32,0],color=INK),
                    Dot([-2+4*alpha,-1.32,0],color=HEAD_PLUM),math_at(r"\alpha="+str(alpha),3.4,-1.32,26))
        eq=r"s_j=A_j^\alpha/B_j^{1-\alpha}\quad(4)"
        if i==6:
            eq=r"s=(1,9,1)"
        if i==7:
            eq=r"X\longrightarrow XD^{-1}\qquad W\longrightarrow DW"
        out.add(math_at(eq if i>=2 else r"A,B\in\mathbb R^{C_i}",0,-2.12))
        return out
