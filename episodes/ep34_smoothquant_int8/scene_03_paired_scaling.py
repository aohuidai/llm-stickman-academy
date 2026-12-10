from episodes.ep34_smoothquant_int8.diagram import *


class Scene03PairedScaling(BeatScene):
    sid = "scene_03_paired_scaling"
    heading = "成对缩放"

    def diagram(self, i):
        x, w = (X,W) if i < 2 else (SM["X"],SM["W"])
        left, right = grid(x,-3.2,.65), grid(w,3.2,.65,KEY_AMBER)
        out = example(left,right,math_at("X" if i<2 else r"\hat X",-3.2,2.12),
                      math_at("W" if i<2 else r"\hat W",3.2,2.12,color=KEY_AMBER))
        out.add(frame(VGroup(*[left[k] for k in (1,4,7)]) if i in (0,2,6,7) else left[1], HEAD_PLUM),
                frame(right[2:4],HEAD_PLUM))
        if 1<=i<=5:
            for j in range(2):
                # Route the lower path below the matrices so it clears the first coefficient.
                a=left[1].get_top() if j==0 else left[1].get_bottom()
                b=right[2+j].get_top() if j==0 else right[2+j].get_bottom()
                side=UP if j==0 else DOWN
                curve=CubicBezier(a,a+side*1.25,b+side*1.25,b)
                out.add(curve.set_stroke(HEAD_PLUM,2,.2 if (i,j) in ((3,1),(4,0)) else .85))
        formulas=[r"Y=XW",r"X_{12}=81",r"X_{:2}/9,\quad 9W_{2:}",
                  r"81(1)=9(9)=81",r"81(-1)=9(-9)=-81",
                  r"Y_{1,:}=(81.12,-80.76)",
                  r"Y=\begin{pmatrix}81.12&-80.76\\-71&71\\62.50&-62.25\end{pmatrix}",
                  r"Y=(XD^{-1})(DW)=\hat X\hat W,\quad D=\mathrm{diag}(s)\quad(3)"]
        out.add(math_at(formulas[i],0,-1.77,28,VALUE_GREEN if i>=3 else INK))
        return out
