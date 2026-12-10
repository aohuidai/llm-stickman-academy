"""Shared vector drawing primitives for the five views of the same projection."""
import json
from pathlib import Path
from manim import (
    Arrow, Dot, FadeIn, FadeOut, Line, MathTex, Rectangle, RoundedRectangle,
    SurroundingRectangle, Transform, VGroup, UP, DOWN, LEFT, RIGHT,
)
from academy_ui.theme import (
    AcademicScene, QUERY_BLUE as BLUE, KEY_AMBER as AMBER, ACCENT_RED as RED,
    HEAD_PLUM as PLUM, VALUE_GREEN as GREEN, INK, RULE_LINE,
)

ROOT = Path(__file__).parent
E = json.loads((ROOT / 'paper_brief.json').read_text(encoding='utf8'))['running_example']
X, W = E['X'], E['W']


def math(tex, x=0, y=-1.75, color=INK, size=32):
    return MathTex(tex, font_size=size, color=color).move_to((x, y, 0))


def box(objects, color):
    return SurroundingRectangle(VGroup(*objects), color=color, buff=.025, stroke_width=3)


def grid(data, x, y, color, title, *, cols=(), rows=(), cells=(), heat=None,
         index=False, precision=None):
    """Each cell owns its fill and signed value. Decorations keep matrix order."""
    result = VGroup()
    matrix = []
    for i, row in enumerate(data):
        line = []
        for j, v in enumerate(row):
            fill = color
            alpha = .07
            if heat:
                alpha = min(1, abs(v)/heat)*.64
            tile = Rectangle(width=1.03, height=.54, stroke_color=RULE_LINE,
                             stroke_width=1.2, fill_color=fill, fill_opacity=alpha)
            value = f'{v:g}' if precision is None else f'{v:.{precision}f}'
            cell = VGroup(tile, math(value, 0, 0, size=22)).move_to(
                (x+(j-(len(row)-1)/2)*1.03, y+((len(data)-1)/2-i)*.54, 0))
            line.append(cell)
            result.add(cell)
        matrix.append(line)
    for j in cols:
        result.add(box([row[j] for row in matrix], RED))
    for i in rows:
        result.add(box(matrix[i], color))
    for i,j in cells:
        result.add(box([matrix[i][j]], color))
    if index:
        for j, cell in enumerate(matrix[0], 1):
            result.add(math(str(j),size=19).next_to(cell, UP, buff=.09))
        for i,row in enumerate(matrix,1):
            result.add(math(str(i),size=19).next_to(row[0],LEFT,buff=.1))
    result.add(math(title,color=color,size=27).next_to(result, UP, buff=.18))
    return result


def axis(zoom, points, shade, collapsed):
    origin = -0.60
    span = 64/127 if zoom else 64
    at = lambda v: (4.7*v/span, origin, 0)
    axis_group = VGroup(Line(at(-span), at(span), color=INK))
    for v in (-span, 0, span):
        x = at(v)[0]
        axis_group.add(Line((x,origin-.09,0),(x,origin+.09,0),color=INK))
        value = (r'\Delta' if zoom else '64') if v else '0'
        axis_group.add(math(('-' if v<0 else '')+value, x, origin-.28,size=23))
    if shade:
        axis_group.add(Rectangle(width=4.7,height=.3,fill_color=BLUE,fill_opacity=.15,
                                 stroke_color=BLUE).move_to(at(0)))
    if points:
        for v,c,height in [(1/8,BLUE,.42),(1/4,AMBER,.74)]:
            x = at(v)[0]
            target = at(0) if collapsed else at(v)
            axis_group.add(Arrow((x,origin+height,0),target,buff=0,color=c,stroke_width=2),
                           Dot(target,color=c,radius=.045), math(str(v),x,origin+height+.15,c,21))
    return axis_group


def strip(fraction, four=False):
    x,y=-4.8,-1.25
    g=VGroup(Rectangle(width=9.6,height=.27,stroke_color=BLUE,fill_color=BLUE,fill_opacity=.12)
             .move_to((0,y,0)))
    left=x+(4.8 if four else 0)
    g.add(Rectangle(width=9.6*fraction,height=.27,stroke_width=0,fill_color=RED,fill_opacity=1)
          .move_to((left+4.8*fraction,y,0)))
    if four:
        for pos in [-2.4,0,2.4]:
            g.add(Line((pos,y-.135,0),(pos,y+.135,0),color=BLUE))
    else:
        g.add(Arrow((-4,-1.95,0),(left,y-.14,0),buff=0,color=RED,stroke_width=2))
    return g


class ProjectionScene(AcademicScene):
    def construct(self):
        path=ROOT/'output/audio/narration_timings.json'
        if path.exists():
            scenes=json.loads(path.read_text(encoding='utf-8-sig'))['scenes']
            timing=next(s for s in scenes if s['scene_id']==self.scene_id)
            starts=[beat['start'] for beat in timing['beats']]
            end=timing['scene_duration']
        else:
            starts=list(range(0,40,5))
            end=40
        current={}
        for i,start in enumerate(starts):
            if self.time<start:
                self.wait_until(start)
            state=self.frame_objects(i)
            for obj in state.values():
                if obj.get_bottom()[1]<-2.65 or obj.get_top()[1]>3.05 or abs(obj.get_left()[0])>6.55 or abs(obj.get_right()[0])>6.55:
                    raise ValueError(f'Outside stage: {self.scene_id}, beat {i+1}')
            tag='论文' if (self.scene_id.startswith('scene_01') and i<3) or (self.scene_id.startswith('scene_05') and i>=6) else '示例'
            if i==0 or tag!=last_tag:
                if i:
                    self.remove(header)
                header=self.add_section_header('EP 29 / LLM.int8()',tag)
            last_tag=tag
            changes=[FadeOut(current[k]) for k in current.keys()-state.keys()]
            following={}
            for key,obj in state.items():
                if key in current:
                    changes.append(Transform(current[key],obj))
                    following[key]=current[key]
                else:
                    changes.append(FadeIn(obj))
                    following[key]=obj
            deadline=starts[i+1] if i+1<len(starts) else end
            self.play(*changes,run_time=min(.85,(deadline-start)*.6))
            current=following
        if self.time<end:
            self.wait_until(end)

