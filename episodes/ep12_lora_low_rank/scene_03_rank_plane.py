"""两列成面 · EP 12."""
from episodes.ep12_lora_low_rank.lora_stage import *


class Scene03RankPlane(PaperShot):
    scene_id = "scene_03_rank_plane"
    heading = "两列成面"

    def frame_at(self, i):

        g = VGroup(matrix("B",EXAMPLE["B"],-4.48,.90,HEAD_PLUM),output_grid())
        if i >= 1:
            g.add(plane())
        if i < 3:
            g.add(arrow(ZERO,B1,HEAD_PLUM),arrow(ZERO,B2,VALUE_GREEN))
        if i >= 2:
            g.add(matrix("A",EXAMPLE["A"],-.8,.55,KEY_AMBER))
        if 3 <= i <= 5:
            j=i-3
            pivot=.5*SAMPLES[j]["x"][0]*B1
            g.add(arrow(ZERO,pivot,HEAD_PLUM),arrow(pivot,SHIFT[j],VALUE_GREEN),
                  marker(j,project(SHIFT[j]),ACCENT_RED,True))
            if j:
                g.add(arrow(ZERO,SHIFT[j],KEY_AMBER))
        if i>=6:
            if i==7:
                g.add(plane(BASE[1]))
            for a,b in zip(BASE,TARGET):
                g.add(arrow(a,b,HEAD_PLUM))
            g.add(marks(TARGET,ACCENT_RED,True))
        labels=[r"B=[b_1\;b_2]",r"z=x+y",r"Ax=(x_1,x_2)^\top",
                r"\Delta h_1=0.50b_1",r"\Delta h_2=-0.50b_1+0.50b_2",
                r"\Delta h_3=0.50b_1+0.50b_2",r"h_i=W_0x_i+sBAx_i",
                r"h_i\in W_0x_i+\mathrm{col}(B)"]
        return g.add(formula(labels[i]))
