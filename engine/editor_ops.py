"""Owner translation and its temporary editing UI share one coordinate transform."""
from dataclasses import dataclass
from math import ceil, floor


@dataclass(frozen=True)
class Drag:
    scene: str
    gid: str
    reason: str
    bounds: tuple
    delta: tuple
    select: float
    motion: float
    land: float
    release: float
    end: float

    previous_offset: tuple = (0, 0)

    def offset(self, t):
        u = min(1, max(0, (t-self.motion)/(self.land-self.motion)))
        eased = u*u*(3-2*u)
        return tuple(base + round(v*eased) for base,v in zip(self.previous_offset,self.delta))

    def box(self, t):
        dx,dy = self.offset(t)
        l,top,r,b = self.bounds
        return l+dx, top+dy, r+dx, b+dy

    def ui(self, draw, t, scale):
        if not self.select <= t < self.release:
            return
        l,top,r,b = self.box(t)
        l,top,r,b = l-8,top-8,r+8,b+8
        color = "#697C96"
        def line(a,b,fill=color,width=1):
            draw.line([(round(x*scale),round(y*scale)) for x,y in (a,b)], fill, width*scale)
        for x in range(l,r,13):
            for y in (top,b):
                line((x,y),(min(x+7,r),y))
        for y in range(top,b,13):
            for x in (l,r):
                line((x,y),(x,min(y+7,b)))
        for x in (l,r):
            for y in (top,b):
                draw.rectangle(((x-3)*scale,(y-3)*scale,(x+3)*scale,(y+3)*scale),
                               fill="white",outline=color,width=scale)
        # A short destination edge guide only appears during the final approach.
        if t >= self.motion + .73*(self.land-self.motion):
            dx = self.box(self.land)[0]
            line((dx,top-22),(dx,top-7),"#059669",2)
            line((dx,b+7),(dx,b+22),"#059669",2)
        x,y = r-2,b-2
        poly = [(0,0),(3,22),(8,16),(15,24),(19,21),(12,13),(21,12),(0,0)]
        pts = [((x+a)*scale,(y+c)*scale) for a,c in poly]
        draw.polygon(pts,fill="#26344A")
        draw.line(pts,fill="white",width=scale)

    def evidence(self):
        mid = (self.motion+self.land)/2
        return dict(owner_id=self.gid,scene=self.scene,semantic_reason=self.reason,
                    select_interval_seconds=[self.select,self.motion],
                    motion_interval_seconds=[self.motion,self.land],
                    land_interval_seconds=[self.land,self.release],
                    release_interval_seconds=[self.release,self.end],
                    source_bounds_px=self.box(self.select),intermediate_bounds_px=self.box(mid),
                    destination_bounds_px=self.box(self.land),sample_times=[self.select,mid,self.land])


def schedule_drag(board, gid, delta, times, reason):
    scene = board.cuts[-1][1]
    paths = [s for s in board.strokes if s.scene == scene and s.gid == gid]
    if not paths or times[0] < board.clock or any(a>=b for a,b in zip(times,times[1:])):
        raise ValueError("Drag needs a completed owner and ordered future intervals")
    previous = next((e for e in reversed(board.edits) if e.scene == scene and e.gid == gid), None)
    origin = previous.offset(previous.end) if previous else (0, 0)
    bounds = []
    for axis in (0,1):
        bounds.append(floor(min(p[axis]-s.width/2 for s in paths for p in s.points)))
    for axis in (0,1):
        bounds.append(ceil(max(p[axis]+s.width/2 for s in paths for p in s.points)))
    edit = Drag(scene,gid,reason,tuple(bounds),delta,*times,previous_offset=origin)
    board.hold_until(edit.end)
    board.edits.append(edit)
    return edit
