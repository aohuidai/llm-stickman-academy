"""Editable centerlines. One clock owns every path, including lettering and pen lifts."""
import bisect
import math
import random
from dataclasses import dataclass
from itertools import accumulate

from .media import write_json

INK, BLUE, RED, GREEN, AMBER = "#1C1E21", "#2563EB", "#DC2626", "#059669", "#D97706"
PAPER = "#FDFDFC"


def arc(x, y, rx, ry, start=0, end=360):
    n = max(5, math.ceil(abs(end-start) / 10))
    angles = [math.radians(start + (end-start)*i/n) for i in range(n+1)]
    return [(x + rx*math.cos(a), y + ry*math.sin(a)) for a in angles]


def bezier(a, b, c, d, count=24):
    return [tuple((1-t)**3*p + 3*(1-t)**2*t*q + 3*(1-t)*t*t*r + t**3*s
                  for p, q, r, s in zip(a, b, c, d)) for t in (i/count for i in range(count+1))]


def hand_path(points, seed):
    rng = random.Random(seed)
    out = [points[0]]
    for a, b in zip(points, points[1:]):
        length = math.dist(a, b)
        steps = max(1, math.ceil(length / 10))
        for j in range(1, steps):
            u = j / steps
            wobble = math.sin(math.pi*u) * rng.uniform(-0.78, 0.78)
            dx, dy = b[0]-a[0], b[1]-a[1]
            out.append((a[0]+dx*u-wobble*dy/length, a[1]+dy*u+wobble*dx/length))
        if a != b:
            out.append(b)
    return out


@dataclass
class Stroke:
    scene: str
    gid: str
    id: int
    start: float
    end: float
    points: list
    distances: list
    color: str
    width: float

    def visible(self, t):
        if t < self.start:
            return []
        if t >= self.end:
            return self.points
        u = (t-self.start)/(self.end-self.start)
        length = self.distances[-1] * (u - 0.075*math.sin(2*math.pi*u))
        i = min(bisect.bisect_right(self.distances, length), len(self.points)-1)
        a, b = self.points[i-1:i+1]
        f = (length-self.distances[i-1])/(self.distances[i]-self.distances[i-1])
        return self.points[:i] + [(a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f)]


class Board:
    def __init__(self, seed=19):
        self.seed = seed
        self.clock = 0.0
        self.strokes = []
        self.cuts = []
        self.edits = []

    def hold_until(self, t):
        if not math.isfinite(t) or t < self.clock-1e-8:
            raise ValueError(f"Timeline overrun at {self.clock:.3f}, requested {t:.3f}")
        self.clock = t

    def canvas(self, name, t):
        self.hold_until(t)
        if any(n == name for _, n in self.cuts):
            raise ValueError("Canvas identifiers must be unique")
        self.cuts.append((t, name))

    def path(self, gid, points, color=INK, width=4, speed=920):
        pts = hand_path(points, self.seed + len(self.strokes))
        if len(pts) < 2 or not gid or width <= 0 or speed <= 0:
            raise ValueError("Invalid path")
        distances = [0., *accumulate(math.dist(a,b) for a,b in zip(pts, pts[1:]))]
        duration = max(.055, distances[-1]/speed)
        self.strokes.append(Stroke(self.cuts[-1][1], gid, len(self.strokes), self.clock,
                                   self.clock+duration, pts, distances, color, width))
        self.clock += duration + .022

    def box(self, gid, x, y, w, h, radius=11, **pen):
        r = min(radius, w/2, h/2)
        corners = [(x+w-r,y+r,-90), (x+w-r,y+h-r,0),
                   (x+r,y+h-r,90), (x+r,y+r,180)]
        pts = [(x+r,y)]
        for cx,cy,a in corners:
            pts.extend(arc(cx,cy,r,r,a,a+90))
        self.path(gid, pts, **pen)

    def arrow(self, gid, a, b, c, d, **pen):
        self.path(gid, bezier(a,b,c,d), **pen)
        angle = math.atan2(d[1]-c[1], d[0]-c[0])
        tips = [(d[0]-16*math.cos(angle+v), d[1]-16*math.sin(angle+v)) for v in (-.5,.5)]
        self.path(gid, [tips[0], d, tips[1]], **pen)

    def grid(self, gid, x, y, rows, cols, size, **pen):
        self.box(gid,x,y,cols*size,rows*size,3,**pen)
        for i in range(1,cols):
            self.path(gid, [(x+i*size,y),(x+i*size,y+rows*size)], **pen)
        for j in range(1,rows):
            self.path(gid, [(x,y+j*size),(x+cols*size,y+j*size)], **pen)

    def icon(self, gid, name, x, y, size, **pen):
        icons = {"book": [[(0,.12),(.46,.24),(.5,.92),(0,.76),(0,.12)],
                          [(.46,.24),(.94,0),(1,.69),(.5,.92)]],
                 "spark": [[(0,.65),(.27,.31)],[(.46,.43),(.55,.02)],[(.68,.53),(.98,.37)]]}
        for path in icons[name]:
            self.path(gid, [(x+a*size,y+b*size) for a,b in path], **pen)

    def label(self, gid, text, x, y, height, **pen):
        from .lettering import glyph
        for char in text:
            paths, advance = glyph(char)
            for pts in paths:
                self.path(gid, [(x+a*height/10,y+b*height/10) for a,b in pts], **pen)
            x += advance*height/10

    def equation(self, gid, text, x, y, height, **pen):
        self.label(gid,text,x,y,height,**pen)

    def export(self, path):
        write_json(path, {"cuts": self.cuts, "strokes": [
            {k:getattr(s,k) for k in ("scene","gid","id","start","end","points","color","width")}
            for s in self.strokes]})
