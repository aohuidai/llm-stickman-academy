"""scene_05_device_traffic — EP 18."""
from episodes.ep18_switch_top_one_routing.switch_visuals import (
    SwitchScene, math, box, edge, PLUM, RULE_LINE, AMBER, BLUE, GREEN,
)


class Scene05DeviceTraffic(SwitchScene):
    title = "设备通信"

    def frame_objects(self,b):
        g={}
        xs=(-4.5,-1.5,1.5,4.5)
        for j,x in enumerate(xs):
            g[f"block{j}"]=box(x,.3,2.35,1.7,PLUM if j<2 else RULE_LINE)
            g[f"expert{j}"]=math(fr"E_{j+1}",x,.72)
            if b>=1:
                g[f"weights{j}"]=math("M",x,.03,PLUM)
            if b>=4:
                g[f"device{j}"]=math(r"\mathrm{"+chr(65+j)+"}",x,1.55)
        if b>=1:
            g["params"]=math(r"S+2(M+d)\ \longrightarrow\ S+4(M+d)",0,2.45)
        if b==2:
            g["scores"]=math(r"\begin{pmatrix}.64&.16&.16&.04\\.48&.32&.12&.08\\.56&.24&.14&.06\\.24&.56&.06&.14\end{pmatrix}",-1,-1.52,AMBER,24)
            g["choice"]=math(r"\to (1,1,1,2)",2,-1.5,PLUM)
        if b>=3:
            g["count"]=math(r"C=1,\quad n(x)=(1,0,0,1)",0,-2.12)
        if b>=4:
            g["source"]=math(r"x_1,x_2,x_3,x_4",-4.55,-.95,BLUE)
        if b>=5:
            g["send"]=edge(-4.5,-1.33,-1.5,-1.33,BLUE)
            g["recv"]=edge(-1.5,-1.63,-4.5,-1.63,GREEN)
            g["payload"]=math(r"x_4\quad 1+1",-1.5,-.95)
        if b>=6:
            for j,x in enumerate(xs):
                g[f"slot{j}"]=box(x+.75,.04,.29,.45,GREEN if j<2 else RULE_LINE,.55 if j<2 else 0)
        return g
