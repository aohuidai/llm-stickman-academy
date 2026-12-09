"""Count logical decoder self-attention KV scalars for one sequence and one layer."""
import json
from pathlib import Path

from manim import (
    Create, DOWN, FadeIn, FadeOut, LaggedStart, LEFT, Line, MathTex,
    Polygon, Rectangle, ReplacementTransform, RIGHT, RoundedRectangle, Square,
    SurroundingRectangle, Text, Transform, TransformFromCopy, UP, VGroup,
)

from academy_ui.components import make_paper_badge
from academy_ui.theme import (
    AcademicScene, CARD_BG, HEAD_PLUM, INK, KEY_AMBER, MONO_FONT, MUTED,
    PAPER_BG, QUERY_BLUE, RULE_LINE, SANS_FONT, VALUE_GREEN,
)


class Scene03CountElements(AcademicScene):
    def construct(self):
        audio_dir = Path(__file__).parent / "output" / "audio"
        timings = json.loads((audio_dir / "narration_timings.json").read_text("utf-8-sig"))
        scene = next(s for s in timings["scenes"] if s["scene_id"] == "scene_03_count_elements")
        beats = scene["beats"]
        scene_duration = scene["scene_duration"]
        for beat in beats:
            self.add_sound(str(audio_dir / beat["audio_path"]), time_offset=beat["start"])

        def begin(i):
            if self.time < beats[i]["start"]:
                self.wait_until(beats[i]["start"])

        def play(i, fraction, *animations):
            beat = beats[i]
            self.play_timed(beat["start"] + fraction * (beat["end"] - beat["start"]), *animations)

        grid = self.add_paper_backdrop(show_grid=True)
        for line in grid:
            if line.get_top()[1] < -2.90:
                line.set_stroke(opacity=0)
            elif line.get_bottom()[1] < -2.90:
                start = line.get_start()
                start[1] = -2.90
                line.put_start_and_end_on(start, line.get_end())
        self.add_section_header("EP 19 / 03", "逐格计数")
        badge = make_paper_badge("Ainslie et al., 2023").shift(LEFT * .25 + UP * .12)
        self.add(badge)

        def formula(tex, size=32, color=INK):
            return MathTex(tex, font_size=size, color=color)

        def label(value):
            return Text(value, font=SANS_FONT, font_size=20, color=MUTED)

        dimensions = VGroup(label("位置"), formula("T=3"), label("头宽"), formula("d=1"))
        dimensions.arrange(DOWN, aligned_edge=LEFT, buff=.15).move_to((-5.25, 1.42, 0))
        dimension_box = SurroundingRectangle(dimensions, buff=.21, color=RULE_LINE, stroke_width=1.2,
                                             fill_color="#E6DECD", fill_opacity=1)
        scope = VGroup(label("单序列"), label("单层"), label("自注意力"), formula("2GTd", 33))
        scope.arrange(DOWN, aligned_edge=LEFT, buff=.15).next_to(dimensions, DOWN, buff=.5)
        xs = [-3.52 + .92*i for i in range(8)]
        ys = [1.9, .3, -1.3]
        queries, bundles, links, names, totals, brackets = [], [], [], [], [], []
        for row, (groups, name) in enumerate(((8, "MHA"), (2, "GQA-2"), (1, "MQA"))):
            y = ys[row]
            q = VGroup()
            for i, x in enumerate(xs):
                pill = RoundedRectangle(width=.48, height=.33, corner_radius=.08,
                                        color=QUERY_BLUE, fill_color=QUERY_BLUE, fill_opacity=1,
                                        stroke_width=1.3).move_to((x, y+.59, 0))
                q.add(VGroup(pill, formula(f"q_{i}", 22, PAPER_BG).move_to(pill)))
            cache = VGroup()
            for g in range(groups):
                centers = xs[g*8//groups:(g+1)*8//groups]
                cells = VGroup(*(Square(side_length=.235, stroke_width=1, color=color,
                                       fill_color=color, fill_opacity=.60)
                                 for color in (KEY_AMBER, VALUE_GREEN) for _ in range(3)))
                cells.arrange_in_grid(rows=2, cols=3, buff=.026)
                cache.add(cells.move_to((sum(centers)/len(centers), y, 0)))
            wires = VGroup(*(Line(p.get_bottom(), cache[i*groups//8].get_top(),
                                  color=QUERY_BLUE, stroke_width=1.25).set_z_index(-1)
                             for i, p in enumerate(q)))
            title = Text(name, font=MONO_FONT, font_size=26, color=MUTED).move_to((4.86, y+.36, 0))
            total = formula(rf"{groups}\times6={groups*6}", 36).move_to((4.86, y-.13, 0))
            bracket = VGroup(Line((3.32,y-.27,0),(3.32,y+.27,0)),
                             *(Line((3.19,y+d,0),(3.32,y+d,0)) for d in (-.27,.27)))
            bracket.set_stroke(MUTED, 1.5)
            queries.append(q)
            bundles.append(cache)
            links.append(wires)
            names.append(title)
            totals.append(total)
            brackets.append(bracket)

        cache_icon = bundles[2][0].copy()
        begin(0)
        play(0, .75, FadeIn(dimension_box), FadeIn(dimensions), LaggedStart(*(FadeIn(p, scale=1.18) for p in queries[0]),
                                                    lag_ratio=.1))
        begin(1)
        play(1, .44, LaggedStart(*(FadeIn(cell) for cell in bundles[0]), lag_ratio=.1),
             Create(links[0]), FadeIn(names[0]))
        scan = SurroundingRectangle(bundles[0][0], buff=.045, color=HEAD_PLUM, stroke_width=2)
        play(1, .53, Create(scan))
        for i in range(1, 8):
            play(1, .53+.065*i, scan.animate.move_to(bundles[0][i]))

        begin(2)
        rule = Line(bundles[0].get_corner(LEFT+DOWN), bundles[0].get_corner(RIGHT+DOWN),
                    color=MUTED, stroke_width=1.4).shift(DOWN*.10)
        play(2, .75, FadeOut(scan), Create(rule), Create(brackets[0]), FadeIn(scope),
             TransformFromCopy(bundles[0], totals[0]))

        def share(row, beat):
            previous = bundles[row-1]
            copies = previous.copy().shift(DOWN*1.6)
            play(beat, .38, TransformFromCopy(previous, copies),
                 TransformFromCopy(queries[row-1], queries[row]))
            n = len(copies)//len(bundles[row])
            play(beat, .86, *(ReplacementTransform(VGroup(*copies[g*n:(g+1)*n]), dest)
                              for g, dest in enumerate(bundles[row])),
                 Create(links[row]), FadeIn(names[row]))

        begin(3)
        share(1, 3)
        begin(4)
        outlines = VGroup(*(SurroundingRectangle(b, buff=.044, color=HEAD_PLUM, stroke_width=1.5)
                            for b in bundles[1]))
        play(4, .73, Create(outlines), Create(brackets[1]), TransformFromCopy(bundles[1], totals[1]))
        begin(5)
        share(2, 5)
        play(5, 1, FadeIn(totals[2]), Create(brackets[2]))

        begin(6)
        bars = VGroup(*(Rectangle(width=w, height=.38, stroke_width=0,
                                 fill_color=HEAD_PLUM, fill_opacity=.75).move_to(
                                     (-3.6+w/2, y, 0)) for w, y in zip((4, 1, .5), ys)))
        ratio = formula(r"48:12:6=8:2:1", 37).move_to((-.3, -2.25, 0))
        baseline = Line((-3.6,-1.63,0),(-3.6,2.26,0), color=MUTED, stroke_width=1.5)
        play(6, .58, FadeOut(VGroup(*queries, *links, outlines, rule, *brackets)),
             *(ReplacementTransform(cache, bar) for cache, bar in zip(bundles, bars)), Create(baseline))
        play(6, .90, FadeIn(ratio))

        begin(7)
        inset = VGroup(cache_icon, label("缓存")).arrange(RIGHT, buff=.12)
        inset.move_to((-5.4,-2.22,0))
        prior = VGroup(dimension_box, dimensions, scope, baseline,
                                                                      ratio, *names, *totals)
        files = VGroup()
        for i in range(8):
            contour = Polygon((-.59,-.93,0),(.59,-.93,0),(.59,.64,0),(.30,.93,0),(-.59,.93,0),
                              color=MUTED, stroke_width=1.5, fill_color=CARD_BG, fill_opacity=1)
            fold = VGroup(Line((.30,.93,0),(.30,.64,0)), Line((.30,.64,0),(.59,.64,0)))
            fold.set_stroke(MUTED, 1)
            columns = VGroup(*(VGroup(*(Square(side_length=.25, color=c, fill_color=c,
                                         fill_opacity=.40, stroke_width=1) for _ in range(3)))
                                .arrange(DOWN, buff=.035) for c in (KEY_AMBER, VALUE_GREEN)))
            columns.arrange(RIGHT, buff=.12)
            index = formula(str(i), 23).next_to(columns, DOWN, buff=.11)
            files.add(VGroup(contour, fold, columns, index))
        files.arrange(RIGHT, buff=.22).set_y(.15)
        heading = VGroup(label("投影权重"), formula(r"W_K", 32, KEY_AMBER),
                         formula(r"W_V", 32, VALUE_GREEN)).arrange(RIGHT, buff=.23)
        heading.next_to(files, UP, buff=.43).align_to(files, LEFT)
        play(7, .55, FadeOut(prior), ReplacementTransform(bars, inset), FadeIn(heading), LaggedStart(*(FadeIn(f, shift=UP*.13) for f in files),
                                                 lag_ratio=.09))
        self.wait_until(scene_duration)


