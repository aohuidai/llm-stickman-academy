from episodes.ep34_smoothquant_int8.diagram import *


class Scene05OutputError(BeatScene):
    sid = "scene_05_output_error"
    heading = "输出误差"

    def diagram(self, i):
        if i >= 5:
            out=VGroup(math_at(r"\mathrm{OPT\!-\!175B}\quad\mathrm{Table}\;3",-3.45,1.78),
                       math_at(r"\mathrm{Average}\;(\%)",-3.45,.66))
            axis=NumberLine(x_range=[0,100,25],length=5.25,color=INK).move_to([3.1,-1,0])
            out.add(axis)
            for v in range(0,101,25):
                out.add(math_at(str(v),axis.n2p(v)[0],-1.39,23))
            results=[("FP16",66.9,1.82,INK),("W8A8",35.5,.84,ACCENT_RED),("O3",66.8,-.12,VALUE_GREEN)]
            for name,v,h,c in results[:i-4]:
                pos=axis.n2p(v)
                dot=Dot([pos[0],h,0],color=c)
                tag=math_at(r"\mathrm{"+name+r"}\;\;"+str(v),0,0,25,c).next_to(
                    dot, LEFT if name=="W8A8" else RIGHT, buff=.14)
                out.add(DashedLine(pos,[pos[0],h,0],color=c),dot,tag)
            return out
        out=example()
        for cx,data,title in [(-3.2,RAW,r"X,W"),(3.2,SM,r"\hat X,\hat W")]:
            out.add(math_at(title,cx,2.15))
            if i==0:
                out.add(grid(data["QX"],cx-1.05,.55,pitch=.76),grid(data["QW"],cx+1.18,.55,KEY_AMBER,pitch=.76))
            else:
                err = i>=2
                cells=grid(data["error_abs"] if err else data["output"],cx,.55,ACCENT_RED if err else VALUE_GREEN,
                           limit=.26 if err else 81.2,decimals=2,pitch=1.35)
                out.add(cells)
                if i>=3:
                    out.add(frame(cells[1 if i==3 else 4]))
        eq=[r"Q_X=\mathrm{round}(X/\Delta_X),\quad Q_W=\mathrm{round}(W/\Delta_W)",
            r"\frac{81}{127}\frac{1}{127}(Q_XQ_W)\qquad\frac{9}{127}\frac{9}{127}(Q_{\hat X}Q_{\hat W})",
            r"E_{tk}=|\tilde Y_{tk}-Y_{tk}|,\quad 0\le E_{tk}\le0.26",
            r"0.24\;\longrightarrow\;0.03",r"E_{31}:\quad 0.00394\;\longrightarrow\;0.14958"]
        return out.add(math_at(eq[i],0,-1.9,29))
