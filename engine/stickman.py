"""Characters share a hair curl and neckerchief; silhouettes and faces follow the action."""
from .strokes import BLUE, INK, AMBER, arc, bezier

# Arms run from the left hand through the shoulders to the right hand.
ARMS = {
    "thinking": [(-16,11),(-27,30),(-8,18),(0,5),(20,19),(9,-5)],
    "confused": [(-34,-16),(-40,3),(-13,18),(0,5),(20,27),(37,16)],
    "aha": [(-22,32),(-19,18),(0,5),(21,0),(33,-24)],
    "pointing": [(-17,35),(-22,21),(0,5),(23,12),(52,1)],
    "carrying": [(-34,2),(-24,24),(0,5),(17,28),(37,10)],
    "panicked": [(-39,-22),(-29,-1),(0,5),(28,-4),(35,-26)],
}


def actor(board, gid, x, y, scale, pose):
    """x,y is the neck joint; all features remain strokes in the board clock."""
    def draw(points, color=INK, width=3.8):
        board.path(gid, [(x+u*scale,y+v*scale) for u,v in points], color, width,
                   speed=1300)
    worried = pose in {"panicked","confused"}
    draw(arc(0,-24,22,24,48,408))
    draw(bezier((-11,-45),(-20,-56),(-2,-54),(-1,-44)))
    for ex in (-6, 9):
        draw([(ex,-26),(ex+.4,-23)],width=4)
    draw([(-11,-30),(-5,-33 if worried else -31)])
    draw([(6,-33 if worried else -31),(13,-29)])
    if worried:
        draw(bezier((-4,-12),(0,-19),(6,-19),(10,-15)))
    elif pose == "thinking":
        draw([(0,-13),(7,-15)])
    else:
        draw(bezier((-4,-16),(1,-10),(6,-11),(10,-17)))
    draw(bezier((0,0),(-4,11),(3,25),(1,42)))
    draw(ARMS[pose])
    draw([(1,42),(-9,57),(-15,72),(-23,73)])
    draw([(1,42),(11,53),(19,71),(27,70)])
    draw([(-5,2),(4,5),(11,15),(1,11),(-5,2)], BLUE,3)
    if pose == "aha":
        draw(arc(39,-41,7,8,70,470),AMBER,3)
        draw([(35,-33),(42,-33)],AMBER,3)
        draw([(39,-55),(39,-61)],AMBER,3)
    if pose == "carrying":
        board.box(gid,x-34*scale,y-18*scale,70*scale,27*scale,4,color=BLUE)
