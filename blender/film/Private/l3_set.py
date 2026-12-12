"""The hall for L3 and L4: the arena and its cage, or stand-ins while they don't exist."""

import math

from . import kit, sets, throne
from .arena import plan
from .build import Build
from . import l3_plan


def _stand_in(s):
    sets.hall(s, "throne")
    shape, low = Build(), 0.0
    for radius, _, top in plan.RINGS:
        shape.arc((0, 360), ((0.001, radius), (low, top)), kit.wood("#3A2A24"))
        low = top
    shape.obj("dais")
    throne.Throne((0, 0, plan.HIGH), 0)


def hall(s):
    """Returns the Arena, or None."""
    try:
        from .arena import Arena
    except ImportError:
        _stand_in(s)
        return None
    return Arena(s)


def door():
    """A stand-in of the cage's front, seen from inside: bars, and the pane in its frame."""
    brass, (x, y, z), (_, radius, _, _) = kit.brass(), plan.CAGE[0], plan.CAGE
    for k in range(-5, 6):
        a = 0.13 * k
        if abs(k) < 3:
            continue
        spot = (x + radius * math.sin(a), y + radius * math.cos(a))
        Build().rod(((*spot, z), (*spot, 1.6)), 0.014, brass).obj("bar")
    face = l3_plan.FACE - 0.004
    for side in (-0.33, 0.33):
        Build().rod(((side, face, -1.6), (side, face, 0.62)), 0.012, brass).obj("door")
    Build().box((0, face, -0.5), (0.66, 0.007, 2.2), kit.mat("#DCE8EC", alpha=0.04, rough=0.04)).obj("pane")


def plate():
    """The brass plate he stands on: it lies on the rim and is hooked on the door's rail."""
    shape, low, high = Build(), l3_plan.FACE + 0.012, -1.703
    shape.box((-0.1, (low + high) / 2, l3_plan.PLATE - 0.005), (0.4, high - low, 0.01), kit.brass())
    for x in (-0.27, 0.07):
        shape.rod(((x, low + 0.006, l3_plan.PLATE - 0.006), (x, l3_plan.FACE - 0.004, l3_plan.PLATE - 0.02)), 0.005, kit.brass())
    shape.obj("bench_plate")
