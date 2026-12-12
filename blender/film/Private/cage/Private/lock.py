"""The padlock on the door's top rail, its shackle, and the staple on the lintel which the shackle goes through."""

import math

from mathutils import Vector

from ... import kit
from ...build import Build
from . import plan

CROWN = plan.SOLE + plan.BODY[2] + 0.024   # z where the shut shackle's bow starts


def _steel():
    return kit.mat("#8E939C", metal=1.0, rough=0.3)


def _body():
    (x, y), (wide, deep, tall) = plan.LOCK, plan.BODY
    shape, gold, z = Build(), kit.mat("#B8862F", metal=1.0, rough=0.3), plan.SOLE + tall / 2
    rows = []
    for k in range(25):  # a shield: square shoulders, round below
        t = k / 24
        half = wide / 2 * min(1.0, math.sqrt(max(1 - (1 - t / 0.5) ** 2, 0.0)) if t < 0.5 else 1.0)
        rows.append([(x + sx * max(half, 0.012), y + sy * deep / 2, plan.SOLE + tall * t) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    shape.shut(rows, (gold, False))
    shape.ball((x, y - deep / 2, z), (0.017, 0.005, 0.017), gold)
    dark = kit.mat("#0C0A08", rough=0.9)
    shape.tube([(x, y - deep / 2 - 0.0045, z + 0.004), (x, y - deep / 2 - 0.0062, z + 0.004)], 0.0055, dark)
    shape.box((x, y - deep / 2 - 0.0052, z - 0.005), (0.005, 0.002, 0.016), dark)
    for side in (-1, 1):  # collars of the two holes
        shape.tube([(x + side * plan.LEG, y, plan.SOLE + tall + dz) for dz in (-0.004, 0.005)], 0.0115, gold)
    return shape.obj("cage_lock")


def _strap(shape):
    """Two straps from the door's top rail to the back of the lock: the door carries it."""
    (x, y), (_, deep, _) = plan.LOCK, plan.BODY
    for side in (-1, 1):
        across = x + side * 0.028
        shape.tube([(across - 0.011, 0, plan.TOP), (across + 0.011, 0, plan.TOP)], plan.STILE * 1.25, kit.brass())
        shape.box((across, (y + deep / 2) / 2 - 0.004, plan.TOP + 0.004), (0.02, abs(y + deep / 2) + 0.012, 0.02), kit.brass())


def _bow():
    """The shackle in its own space: the long leg's axis is x = y = 0, z = 0 where the bow starts. The short leg is at +x."""
    shape, wide = Build(), 2 * plan.LEG
    path = [(0, 0, -0.088), (0, 0, 0)] + [(wide / 2 * (1 - math.cos(a)), 0, 0.03 * math.sin(a)) for a in (math.pi * k / 16 for k in range(1, 16))]
    shape.tube([*path, (wide, 0, 0), (wide, 0, -0.044)], plan.BAIL, _steel(), round=True)
    shape.tube([(0, 0, -0.0895), (0, 0, -0.08)], plan.BAIL * 1.3, _steel())
    return shape.obj("cage_shackle")


def staple():
    """On the lintel: an arm out to the eye. In the cage's space."""
    x, y, z = plan.PIN[0] + plan.LOCK[0] + plan.LEG, plan.PIN[1] + plan.LOCK[1], plan.STAPLE
    shape, gold = Build(), kit.brass()
    shape.tube([(x + 0.0145 * math.cos(a), y + 0.0145 * math.sin(a), z) for a in (2 * math.pi * k / 24 for k in range(25))], 0.005, gold, sides=10)
    shape.tube([(x, y + 0.0145, z), (x, y + 0.05, z), (x, plan.POST[1], plan.LINTEL)], 0.0065, gold)
    shape.tube([(x - 0.016, plan.POST[1], plan.LINTEL), (x + 0.016, plan.POST[1], plan.LINTEL)], plan.RING * 1.15, gold)
    return shape.obj("cage_staple")


class Lock:
    def __init__(self, door):
        self.body, self.bow, straps = _body(), _bow(), Build()
        _strap(straps)
        for thing in (self.body, self.bow, straps.obj("cage_straps")):
            thing.parent = door
        self.shut(0.0)

    def shut(self, share):
        """0 open: lifted and swung out. Swings home first, then drops: the click is the last tenth."""
        turned, dropped = min(share / 0.7, 1.0), max((share - 0.7) / 0.3, 0.0)
        self.bow.location = (plan.LOCK[0] - plan.LEG, plan.LOCK[1], CROWN + plan.RISE * (1 - dropped))
        self.bow.rotation_euler = (0, 0, -plan.SWING * (1 - turned))

    def press(self):
        """Where a claw pushes: the bow's top over the short leg, in the door's space."""
        at = Vector((2 * plan.LEG * 0.75, 0, 0.026 + plan.BAIL))
        at.rotate(self.bow.rotation_euler)
        return Vector(self.bow.location) + at
