"""What J1 and J2 share: their set, and the gap between two bars through which the lens leaves the cage."""

import importlib
import math

from mathutils import Vector

from . import kit, room, throne
from .arena import plan
from .build import Build

CENTRE = Vector(plan.CAGE[0])
LEAVE = 305.0                                     # about where the lens goes out, degrees round the cage seen from above
BARS = 60                                         # of the stand-in


class _Cage:
    def bar(self, k):
        a, radius = 2 * math.pi * (k + 0.5) / BARS, plan.CAGE[1]
        foot = CENTRE + Vector((radius * math.cos(a), radius * math.sin(a), 0))
        return foot, foot + Vector((0, 0, plan.CAGE[2]))


class _Stand:
    """Until `arena` opens."""

    def __init__(self, s):
        room.hall(s, "throne")
        self.throne, self.cage = throne.Throne((0, 0, plan.LOW), 0), _Cage()
        shape = Build()
        for k in range(BARS):
            shape.tube(self.cage.bar(k), 0.009, kit.brass(), sides=8)
        shape.obj("cage_bars")
        next(o for o in kit.bpy.data.objects if o.name.startswith("floor")).hide_render = True
        disc = Build()
        disc.arc((0, 360), ((plan.PIT[1], 18), (-0.05, 0)), kit.wood("#6A4A3A"))
        disc.obj("floor_disc", plan.PIT[0][:2] + (0,))

    def rise(self, x):
        self.throne.root.location.z = plan.LOW + (plan.HIGH - plan.LOW) * x
        return self.throne.root.location.z


def stage(s, crowd):
    """The arena, or its stand-in."""
    try:
        return importlib.import_module("..arena", __name__).Arena(s, crowd=crowd, rise=0.0)
    except Exception as missing:
        print("J12: no arena yet:", repr(missing), flush=True)
        return _Stand(s)


def bars(cage):
    """(angle in degrees, foot, top) of every bar, by angle."""
    found, k = [], 0
    while k < 200:
        try:
            foot, top = cage.bar(k)
        except (IndexError, StopIteration, ValueError):
            break
        away = Vector(foot) - CENTRE
        found.append((math.degrees(math.atan2(away.y, away.x)) % 360, Vector(foot), Vector(top)))
        k += 1
        if k > 1 and (found[0][1] - found[-1][1]).length < 1e-4:
            found.pop()
            break
    return sorted(found, key=lambda bar: bar[0])


def way_out(cage):
    """The level direction, from the cage's axis, of the middle of the gap nearest to LEAVE."""
    angles = [bar[0] for bar in bars(cage)]
    middle = min(((a + b) / 2 for a, b in zip(angles, angles[1:])), key=lambda a: abs(a - LEAVE))
    return Vector((math.cos(math.radians(middle)), math.sin(math.radians(middle)), 0))


def along(out, share, high):
    """A lens on the way out: `share` metres from the cage's axis, at a height over the disc."""
    return Vector((CENTRE.x, CENTRE.y, high)) + out * share
