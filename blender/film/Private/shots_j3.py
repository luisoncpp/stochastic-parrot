"""Build-up: "Who's the mimic now...". He goes up the dais, a ring a beat, and looks round at the professor from the top."""

import math

from mathutils import Vector

from . import j34_climb, j34_set, kit
from .clock import mix, path
from .registry import shot
from .tempo5 import J3, J4, beat

AHEAD = -math.pi / 2                      # he climbs along -X: the cage and the rows on his left, the throne on his right
# the lens, from where the middle of his feet would be had he gone up without hopping
BEHIND = ((J3, (1.05, 0.2, 0.1)), (beat(317), (0.98, 0.04, 0.1)), (J4, (0.86, -0.14, 0.14)))


def glide(t):
    """Where his feet would be on a ramp: what the lens follows, so that it doesn't hop."""
    first, last = j34_climb.tread(j34_climb.FIRST), j34_climb.tread(j34_climb.FIRST + 3)
    u = path(t, ((beat(314), (0.0,)), (beat(314.7), (0.25,)), (beat(316.6), (0.9,)), (beat(317.2), (1.0,)), (J4, (1.0,))))[0]
    return Vector(mix(tuple(first), tuple(last), u))


def light():
    """A warm light from the throne's side, and a cold one that finds the edges of the treads."""
    kit.lamp("SPOT", ((-1.2, 1.9, 4.6), (0.9, -0.45, 0.6)), (420, "#FFD08A", 40))
    kit.lamp("AREA", ((0.2, 0.5, 2.3), (0.9, -0.45, 0.7)), (30, "#FFC98A", 0.5))
    kit.lamp("SPOT", ((1.5, -2.5, 7.5), (-8.0, -3.4, 2.6)), (2600, "#8F9CFF", 75))
    kit.lamp("AREA", ((2.6, -1.9, 1.7), (0.9, -0.45, 0.6)), (40, "#8F9CFF", 0.9))


@shot("J3", J3, J4)
def j3(s):
    place = j34_set.build(s)
    gloom = j34_set.Gloom(s)
    light()

    if hasattr(place, "cams"):
        place.cams.show(0.6)

    def show(t):
        gloom.show(1.6)
        at = Vector(j34_climb.place(t))
        s.bird(t, base="upright", at=at, yaw=AHEAD, **j34_climb.pose(t))
        base = glide(t)
        eye = base + Vector(path(t, BEHIND))
        s.cam(eye, base + Vector((0, -0.04, 0.2)), 28, focus=at + Vector((0, 0, 0.2)), fstop=4.0, t=t)
    return show
