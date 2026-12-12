"""What hangs on the board wall: a clock and two portraits."""

import math

from ... import finish, kit
from ...build import Build
from .shell import WALL


def _clock(at):
    """A wall clock at twenty past four."""
    shape, dark, face = Build(), kit.wood("#3E2818"), kit.mat("#EFE6D2", rough=0.4)
    x, y, z = at
    ring = [(x + 0.42 * math.cos(a), y, z + 0.42 * math.sin(a)) for a in (2 * math.pi * k / 48 for k in range(49))]
    shape.tube(ring, 0.05, dark)
    shape.poly([(px, y + 0.01, pz) for px, _, pz in ring[:-1]], face)
    for k in range(12):
        a = math.pi * k / 6
        shape.tube([(x + r * math.cos(a), y - 0.004, z + r * math.sin(a)) for r in (0.31, 0.36)], 0.01, dark)
    for a, long, thick in ((math.radians(-32), 0.2, 0.013), (math.radians(-30), 0.3, 0.009)):
        shape.tube([(x, y - 0.012, z), (x + long * math.cos(a), y - 0.012, z + long * math.sin(a))], thick, dark, round=True)
    shape.ball((x, y - 0.016, z), (0.022, 0.012, 0.022), dark)
    return shape.obj("shell_clock")


def _portrait(at, look):
    """A framed painting of a professor. look: (skin, hair, jacket)."""
    x, y, z = at
    skin, hair, jacket = (kit.mat(code, rough=0.5) for code in look)
    gold, shape = kit.mat("#8A6A30", metal=0.7, rough=0.4), Build()
    shape.box((x, y - 0.01, z), (1.1, 0.03, 1.5), finish.plaster("#2E241C"))
    for dx, dz, wide, tall in ((0, 0.8, 1.34, 0.12), (0, -0.8, 1.34, 0.12), (0.61, 0, 0.12, 1.72), (-0.61, 0, 0.12, 1.72)):
        shape.box((x + dx, y - 0.02, z + dz), (wide, 0.09, tall), gold)
    shape.ball((x, y - 0.026, z - 0.5), (0.42, 0.012, 0.34), jacket).ball((x, y - 0.03, z + 0.08), (0.17, 0.012, 0.21), skin)
    shape.ball((x, y - 0.031, z + 0.24), (0.18, 0.012, 0.1), hair).ball((x, y - 0.034, z - 0.06), (0.09, 0.012, 0.05), hair)
    for side in (-1, 1):
        rim = [(x + side * 0.065 + 0.05 * math.cos(math.pi * k / 8), y - 0.046, z + 0.1 + 0.05 * math.sin(math.pi * k / 8)) for k in range(17)]
        shape.tube(rim, 0.006, kit.mat("#15100C"))
    return shape.obj("shell_portrait")


def add():
    _clock((0, WALL - 0.04, 5.35))
    _portrait((-5.7, WALL - 0.03, 2.9), ("#C89A78", "#9A9084", "#2A2420"))
    _portrait((5.7, WALL - 0.03, 2.9), ("#A87858", "#2A2018", "#2E3A34"))
