from episodes.ep34_smoothquant_int8.diagram import *


class Scene01ChannelPeaks(BeatScene):
    sid = "scene_01_channel_peaks"
    heading = "通道峰值"

    def diagram(self, i):
        row = [0, 0, 1, 2, 0, 0, 0, 0][i]
        cells = grid(X, -3.2, .55)
        out = example(cells, math_at(r"X\in\mathbb R^{3\times3}", -3.2, 2.1))
        if i == 0:
            # Retain all rows for the following row scan.
            return out
        if i in (4, 5, 6):
            out.add(frame(VGroup(*[cells[j] for j in (1,4,7)])),
                    grid([1,81,1], 3.2, 1.5), math_at(r"A_j=\max_t|X_{tj}|", 3.2, 2.35))
            if i >= 5:
                out.add(bars([1,81,1], 3.2, QUERY_BLUE))
            if i == 6:
                out.add(math_at(r"\mathrm{OPT\!-\!13B}\quad\mathrm{Fig.}\,4:\quad |X_{tj}|>70", 0,-1.95))
        else:
            out.add(frame(cells[3*row:3*row+3], QUERY_BLUE), grid(X[row],3.2,.55),
                    math_at(r"j=1,\;2,\;3",3.2,1.62))
            if i == 3:
                out.add(frame(VGroup(*[cells[j] for j in (1,4,7)])))
        return out
