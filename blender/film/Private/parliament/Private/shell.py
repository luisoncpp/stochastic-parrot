"""The chamber's shell: floor, round wall with columns and lamps, coffered ceiling."""

import math

from ... import finish, kit
from ...build import Build
from ...stage import polar

ROUND, HIGH = 18.4, 12.0
BAYS = 20                 # of columns round the wall


def floor():
    Build().disc((0, 0, 0), ROUND, finish.cloth("#5C2430", 120.0)).obj("floor")


def wall():
    stone, trim = finish.plaster("#A08C74"), finish.plaster("#C4B292")
    shape = Build().arc((0, 360), ((ROUND, ROUND + 0.3), (0, HIGH)), stone)
    for low, high in ((4.4, 4.75), (HIGH - 0.9, HIGH - 0.4)):
        shape.arc((0, 360), ((ROUND - 0.35, ROUND), (low, high)), trim)
    shape.arc((0, 360), ((ROUND - 0.06, ROUND), (0, 4.4)), kit.wood("#5A3320"))
    return shape.obj("wall")


def columns():
    stone, shape = finish.plaster("#CDBB9C"), Build()
    for k in range(BAYS):
        x, y, _ = polar(ROUND - 0.6, 360 * (k + 0.5) / BAYS)
        shape.rod(((x, y, 4.75), (x, y, HIGH - 0.9)), 0.34, stone)
        for z in (4.85, HIGH - 1.0):
            shape.box((x, y, z), (0.9, 0.9, 0.22), stone, turn=math.atan2(y, x))
    return shape.obj("column")


def sconces():
    """Lamps between the columns."""
    glass, gold, shape = kit.mat("#FFC98A", glow=3.2), kit.brass(), Build()
    for k in range(BAYS):
        x, y, _ = polar(ROUND - 0.28, 360 * k / BAYS)
        shape.ball((x, y, 6.4), (0.17, 0.17, 0.26), glass).rod(((x, y, 5.9), (x, y, 6.15)), 0.06, gold)
    return shape.obj("sconce")


def _skylight(shape, rib):
    """The oculus: dusk behind leaded panes. One bright plain disc looked like a thing hanging behind him."""
    shape.disc((0, 0, 15.3), 3.0, kit.mat("#3A4270", glow=0.22))
    for k in range(8):
        shape.rod((polar(0.9, 45 * k, 15.22), polar(3.0, 45 * k, 15.22)), 0.07, rib)
    for r in (0.9, 2.0):
        shape.tube([polar(r, 5 * k, 15.22) for k in range(73)], 0.07, rib, sides=8)


def ceiling():
    """A shallow dome of coffers round an oculus."""
    panel, rib = finish.plaster("#6A4B3A"), kit.wood("#8A5C36")
    rings = [(ROUND, HIGH), (14.2, 13.3), (10.2, 14.3), (6.4, 14.9), (3.0, 15.2)]
    shape = Build()
    for (r0, z0), (r1, z1) in zip(rings, rings[1:]):
        shape.grid([[(r * math.cos(a), r * math.sin(a), z) for a in (2 * math.pi * k / 72 for k in range(72))] for r, z in ((r0, z0), (r1, z1))], (panel, False))
    for r, z in rings:
        shape.tube([(r * math.cos(a), r * math.sin(a), z - 0.1) for a in (2 * math.pi * k / 72 for k in range(73))], 0.16, rib, sides=8)
    for k in range(BAYS):
        shape.tube([(*polar(r, 360 * (k + 0.5) / BAYS)[:2], z - 0.1) for r, z in rings], 0.13, rib, sides=8)
    _skylight(shape, rib)
    return shape.obj("ceiling")


def build():
    for piece in (floor, wall, columns, sconces, ceiling):
        piece()
