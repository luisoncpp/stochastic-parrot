"""The floor round the disc, the disc with its hole, the pit's wall, the lift, and the brass that edges them."""

import math

from mathutils import Quaternion

from ... import finish, kit
from ...build import Build

RADIUS, OUT = 4.8, 18.2          # of the disc; of the hall's floor
AHEAD, PIT, DEEP = 3.2, 1.32, 1.8  # the pit's middle on the disc, its radius, how deep it goes
GAP = 0.012                      # between things that move past each other
SIDES = 96


def _ring(radius, z, middle=0.0):
    return [(radius * math.cos(a), middle + radius * math.sin(a), z) for a in (2 * math.pi * k / SIDES for k in range(SIDES))]


def _brass():
    return kit.mat("#8A6A30", metal=0.9, rough=0.35)


def surround(wood):
    """The hall's floor outside the disc, with the inside of its edge."""
    planks, dark = finish.planks(wood), kit.mat("#0C0A0C", rough=0.9)
    shape = Build().grid([_ring(RADIUS + GAP, 0), _ring(OUT, 0)], (planks, False))
    shape.grid([_ring(RADIUS + GAP, -0.3), _ring(RADIUS + GAP, 0)], (dark, False))
    shape.arc((0, 360), ((RADIUS + GAP, RADIUS + 0.05), (-0.02, 0.002)), _brass())
    return shape.obj("floor_surround")


def disc(wood):
    """Returns (the disc, the pit under its hole)."""
    planks, dark, brass = finish.planks(wood), kit.mat("#0C0A0C", rough=0.9), _brass()
    shape = Build().grid([_ring(PIT, 0, AHEAD), _ring(RADIUS, 0)], (planks, False))
    shape.grid([_ring(RADIUS, 0), _ring(RADIUS, -0.3)], (dark, False))
    shape.arc((0, 360), ((RADIUS - 0.04, RADIUS), (-0.02, 0.002)), brass)
    shape.put(((0, AHEAD, 0), Quaternion()), lambda s: s.arc((0, 360), ((PIT - 0.002, PIT + 0.05), (-0.02, 0.003)), brass))
    wall, pit = kit.wood("#3E2A20"), Build()
    pit.grid([_ring(PIT, -DEEP - 0.4, AHEAD), _ring(PIT, 0, AHEAD)], (wall, True))
    for z in (-0.1, -0.62, -1.2):
        pit.put(((0, AHEAD, 0), Quaternion()), lambda s, z=z: s.arc((0, 360), ((PIT - 0.012, PIT + 0.01), (z - 0.02, z + 0.02)), brass))
    return shape.obj("floor_disc"), pit.obj("floor_pit")


def lift(wood):
    planks, dark, radius = finish.planks(wood), kit.mat("#0C0A0C", rough=0.9), PIT - 0.012 - GAP
    shape = Build().disc((0, 0, 0), radius, planks)
    shape.grid([_ring(radius, 0), _ring(radius, -0.12)], (dark, False))
    shape.arc((0, 360), ((radius - 0.035, radius), (-0.02, 0.002)), _brass())
    return shape.obj("floor_lift", (0, AHEAD, 0))
