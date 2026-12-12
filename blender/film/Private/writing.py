"""How he writes on the board: which pose puts the chalk's tip on a point of the slate, standing on one foot on the bench."""

import math

from stochastic import POSES, SCALE, Pose, chalk_tip

from . import drawing, kit
from .build import Build

BENCH, DEEP = 1.0, 0.6                # height and depth of its top, which reaches over the chalk tray to the slate
FOOT = (drawing.STOP[0] + 0.6 * SCALE, drawing.FACE - 0.7 * SCALE)  # where the planted right foot stands once the writing is done
FACING = math.pi + 0.35               # his yaw while he writes
PLANTED = (-0.16 * SCALE, 0.0)        # of the bird, in its own space, as (x, y)
FOOT_TURN = 0.9
CHALK = 0.11                          # how much longer the chalk is, so his toes stay out of the slate
LOW, STRETCH = 0.36, 0.72             # the lowest he writes above his feet, and how much higher he can, in the model's metres
LECTERN = (0.0, 1.4, 0.0)


def bench():
    """A library step: a bench with a lower tread."""
    oak, dark, shape = kit.wood("#7A5230"), kit.wood("#4A2E1A"), Build()
    x, y = FOOT[0] - 0.3, drawing.FACE - 0.02 - DEEP / 2
    for top, middle, deep in ((BENCH, y, DEEP), (BENCH * 0.5, y - DEEP / 2 - 0.16, 0.34)):
        shape.box((x, middle, top - 0.025), (1.9, deep, 0.05), oak)
        shape.box((x, middle - deep / 2 + 0.02, top - 0.1), (1.8, 0.03, 0.1), dark)
        for side in (-0.9, 0.9):
            for leg in (0.035 - deep / 2, deep / 2 - (0.17 if top == BENCH else 0.035)):
                shape.box((x + side, middle + leg, top / 2 - 0.025), (0.06, 0.06, top - 0.05), dark)
    shape.box((x, y, BENCH * 0.3), (1.8, 0.04, 0.06), dark)
    return shape.obj("bench")


def lectern():
    """It stands at the middle of the floor."""
    oak, dark, shape = kit.wood("#7A4A24"), kit.wood("#4A2A16"), Build()
    shape.box((0, 0, 0.5), (1.1, 0.6, 1.0), oak).box((0, 0, 0.06), (1.22, 0.72, 0.12), dark).box((0, 0, 1.0), (1.3, 0.78, 0.06), dark)
    shape.box((0, 0, 1.04), (1.2, 0.7, 0.03), oak)
    for x in (-0.36, 0.0, 0.36):
        shape.box((x, -0.305, 0.53), (0.3, 0.02, 0.72), dark).box((x, -0.315, 0.53), (0.23, 0.02, 0.62), oak)
    for x in (-0.56, 0.56):
        shape.box((x, -0.3, 0.53), (0.07, 0.05, 0.82), dark)
    return shape.obj("lectern", LECTERN)


def turned(spot, yaw):
    """The x and y of a direction or point of the bird's own space, in the world."""
    c, s = math.cos(yaw), math.sin(yaw)
    return (spot[0] * c - spot[1] * s, spot[0] * s + spot[1] * c)


def standing(yaw):
    """Where his root goes so the planted foot stays where it is, whichever way he faces."""
    dx, dy = turned(PLANTED, yaw)
    return (FOOT[0] - dx, FOOT[1] - dy, BENCH)


def reaching(target, pose):
    """How to place and pose him so the chalk's tip is on a world point. Returns (root, yaw, fields).

    pose: fields on top of "writing". He stands to the right of the chalk and steps along the bench with it.
    """
    x, y, z = target
    rise = min(max(((z - BENCH) / SCALE - LOW) / STRETCH, 0.0), 1.0)
    root = standing(FACING)
    root = (root[0] + x - drawing.STOP[0], root[1], root[2])
    return root, FACING, touching(target, (root, FACING), {"posture": 0.6 * rise, "head_yaw": 0.65, "head_pitch": 0.1} | pose)


def touching(target, place, pose):
    """The pose fields that put the chalk's tip on a world point. place: (root, yaw). pose: fields on top of "writing"."""
    (x, y, z), (root, yaw) = target, place
    fields = vars(POSES["writing"]) | {"foot_turn": FOOT_TURN, "chalk": CHALK} | pose
    tip = chalk_tip(Pose(**fields | {"reach": (0.0, 0.0, 0.0)}))
    ahead = [v / SCALE for v in turned((x - root[0], y - root[1]), -yaw)]
    return fields | {"reach": (ahead[0] - tip[0], -(ahead[1] - tip[1]), (z - root[2]) / SCALE - tip[2])}


def seen(place, local):
    """A point of the bird's own space in the world. place: (root, yaw)."""
    root, yaw = place
    x, y = turned(local, yaw)
    return (root[0] + x * SCALE, root[1] + y * SCALE, root[2] + local[2] * SCALE)


def wash():
    """The warm light along the board."""
    return kit.lamp("AREA", ((-5.2, 3.9, 3.4), (-1.0, 5.0, 1.4)), (95, "#FFCF96", 0.6))


def target(t):
    """The world point the chalk's tip is on at song time t."""
    x, z, off = drawing.tip(t)
    return (x, drawing.FACE - 0.001 - off, z)
