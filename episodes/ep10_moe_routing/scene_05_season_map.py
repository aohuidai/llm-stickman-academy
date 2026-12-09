from episodes.ep10_moe_routing.routing_art import *


class Scene05SeasonMap(RoutingScene):
    sid, title = "scene_05_season_map", "架构图谱"

    def frame(self, i):
        if i == 7:
            return "Fig. 1 · 示例",bank(),r"N_{\rm total}\approx47\,\mathrm B,\quad N_{\rm active}\approx13\,\mathrm B"
        branches = [
            ("上下文",("Attention","RoPE","MLA")),
            ("递推",("Mamba",)),
            ("访存",("FlashAttention","PagedAttention")),
            ("解码",("Speculative decoding",)),
            ("训练",("DPO","GRPO")),
            ("前馈",("MoE",)),
        ]
        diagram = VGroup()
        for n,(name,ops) in enumerate(branches[:min(i+1,6)]):
            color = [QUERY_BLUE,VALUE_GREEN,KEY_AMBER,MUTED,HEAD_PLUM,HEAD_PLUM][n]
            icons = VGroup()
            for op in ops:
                item = label(op,color,21)
                icons.add(VGroup(SurroundingRectangle(item,color=color,buff=.12),item))
            icons.arrange(RIGHT,buff=.22)
            diagram.add(row(label(name,size=21),math(r"\longrightarrow",color,24),icons))
        diagram.arrange(-UP,aligned_edge=LEFT,buff=.16)
        # Keep the season index separate from the changing mechanism diagram.
        if i == 0:
            code = code_lines().scale(.65)
            code.add(link(code[0].get_left(), code[1].get_left(), QUERY_BLUE))
        elif i == 1:
            code = row(tile("h_{t-1}"),math(r"\to"),tile("h_t"),math(r"\to"),tile("h_{t+1}"))
        elif i == 2:
            grid = VGroup(*(rect(.31,.31,QUERY_BLUE,.4) for _ in range(16))).arrange_in_grid(4,4,buff=.03)
            pages = VGroup(*(rect(1.4,.34,KEY_AMBER,.25) for _ in range(3))).arrange(-UP,buff=.12)
            code = row(grid, pages, gap=.50)
        elif i == 3:
            code = row(*(tile(f"z_{j}",VALUE_GREEN if j < 4 else RULE_LINE,.7) for j in range(1,5)))
            code.add(SurroundingRectangle(VGroup(*code[:3]),color=VALUE_GREEN))
        elif i == 4:
            pair = VGroup(tile("y_w",VALUE_GREEN),tile("y_l",MUTED)).arrange(-UP,buff=.16)
            rewards = row(*(rect(.26,h,HEAD_PLUM,.45) for h in (.48,.95,.62,1.25)))
            for block in rewards:
                block.align_to(rewards,-UP)
            code = row(pair,rewards,gap=.6)
        else:
            code = bank().scale(.50)
            if i == 6:
                code.add(math(r"\cdots").next_to(code,RIGHT))
        formulas = [r"x_t=\mathrm{Attn}(q_t,K_{\leq t},V_{\leq t})",
                    r"h_t=\overline A_t h_{t-1}+\overline B_t u_t",
                    r"QK^\top,\quad \mathrm{KV\ cache}",
                    r"\hat z_{1:k}\longrightarrow z_{1:m}",
                    r"y_w,y_l\qquad r_1,\ldots,r_G",
                    r"x_tW_g\longrightarrow\operatorname{Top2}",
                    r"n\to n+1,\qquad K=2"]
        return "Season 1",row(code,diagram,gap=.7),formulas[i]
