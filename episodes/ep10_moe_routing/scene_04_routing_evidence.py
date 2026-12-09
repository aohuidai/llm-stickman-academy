from episodes.ep10_moe_routing.routing_art import *


# Layer 0 vector bar heights read from routing-assignments-short.pdf,
# divided by the spacing of the original y-axis ticks (0.05 per tick).
DOMAINS = [
    ("ArXiv", QUERY_BLUE, [.13053,.12306,.12804,.12248,.11646,.14778,.11029,.12136]),
    ("PhilPapers", HEAD_PLUM, [.13528,.11997,.12273,.11843,.12869,.13641,.10965,.12885]),
    ("PubMed Abstracts", VALUE_GREEN, [.12340,.13706,.11726,.12110,.13733,.13603,.09107,.13675]),
    ("DM Mathematics", KEY_AMBER, [.11900,.06019,.12722,.14003,.14770,.14744,.11850,.13991]),
]


class Scene04RoutingEvidence(RoutingScene):
    sid, title = "scene_04_routing_evidence", "路由证据"

    def frame(self, i):
        if i <= 2:
            g = VGroup()
            for j in range(8):
                x = j*.84
                g.add(tile("E_"+str(j),MUTED,.76,.48).move_to(point(x,-.75)))
                if j in (1,2):
                    for k in range(5):
                        if i == 0:
                            g.add(link(point(1+.8*k,1.05),point(x,-.4),HEAD_PLUM))
                        else:
                            g.add(rect(.63,.17,ACCENT_RED,.55).move_to(point(x,-.35+.21*k)))
                if i == 2:
                    g.add(rect(.63,.30,KEY_AMBER,.85 if j in (1,2) else .12).move_to(point(x,1.05)))
            return "示例",g,[r"x_t\longrightarrow E_1,E_2",r"f_i=\frac{n_i}{2T}",r"L_{\rm aux}=8\sum_i f_i\,\overline{p_i}"][i]
        if i in (3,4):
            g = VGroup()
            for k,(name,color,values) in enumerate(DOMAINS[:3 if i==3 else 4]):
                g.add(label(name,color,18).move_to(point(-3.8+k*2.45,1.8)))
                for j,v in enumerate(values):
                    g.add(rect(.17,v*16,color,.7).move_to(point(j*1.05-4+k*.19,-1.4+v*8)))
            for j in range(8):
                g.add(math(str(j),size=22).move_to(point(j*1.05-3.7,-1.68)))
            g.add(Line(point(-4.18,-1.4),point(4.2,-1.4),color=INK))
            return "Fig. 7 · Layer 0",g,r"\mathrm{Expert\ ID}\quad i=0,\ldots,7"
        if i == 5:
            return "Fig. 8 · First choice",row(code_lines(HEAD_PLUM,True),code_lines(KEY_AMBER,True),gap=.75),r"\mathrm{Layer}\ 0\qquad\qquad\mathrm{Layer}\ 31"
        g = VGroup()
        for x,pct,layer in zip((-2,0,2),(14.9,28.1,19.7),(0,15,31)):
            h = pct*.085
            g.add(rect(.95,h,HEAD_PLUM,.49).move_to(point(x,h/2)),
                  math(str(pct)+r"\%",size=25).move_to(point(x,h+.26)),
                  math(f"L_{{{layer}}}",size=24).move_to(point(x,-.3)))
        if i==7:
            g.add(DashedLine(point(-3,12.5*.085),point(3,12.5*.085),color=ACCENT_RED))
        return "Table 5 · Github",g,[r"\Pr(a_i=a_{i+1})",r"\Pr_{\rm uniform}(a_i=a_{i+1})=1/8=12.5\%"][i-6]
