"""The generals' console with the red switch, and the desks with screens along the room."""

import math

from ... import kit
from ...build import Build

TOP, TRAVEL = 1.0, 0.032
SWITCH = (0.2, 1.28, 1.085)   # the released cap's top


def add():
    steel, dark = kit.mat("#56616A", rough=0.4, metal=0.5), kit.mat("#23282E", rough=0.5)
    shape = Build().box((0.2, 1.24, TOP - 0.03), (3.2, 0.52, 0.06), steel).box((0.2, 1.28, (TOP - 0.06) / 2), (3.1, 0.4, TOP - 0.06), dark)
    x, y, _ = SWITCH
    shape.box((x, y, TOP + 0.006), (0.24, 0.24, 0.012), kit.mat("#E2B43A", rough=0.5))
    shape.rod(((x, y, TOP), (x, y, TOP + 0.03)), 0.062, dark)
    for k in range(10):
        shape.box((-0.95 + k * 0.055, 1.14, TOP + 0.008), (0.032, 0.032, 0.016), kit.mat(("#D8DCE0", "#70B090", "#D8A040")[k % 3], rough=0.5))
        shape.box((0.95 + k * 0.055, 1.14, TOP + 0.008), (0.032, 0.032, 0.016), kit.mat(("#D8DCE0", "#C05A4A", "#70B090")[k % 3], rough=0.5))
    shape.obj("console")


def cap():
    """The red mushroom. Its origin is its top."""
    red, steel = kit.mat("#D01E28", rough=0.22), kit.mat("#B8BEC4", rough=0.3, metal=1.0)
    rows = [[(r * math.cos(a), r * math.sin(a), z) for a in (k / 32 * 2 * math.pi for k in range(32))]
            for r, z in ((0.05, -0.034), (0.064, -0.03), (0.068, -0.018), (0.062, -0.006), (0.04, -0.001), (0.012, 0.0))]
    return Build().shut(rows, (red, True)).rod(((0, 0, -0.075), (0, 0, -0.03)), 0.034, steel).obj("switch", SWITCH)


def stations():
    """Desks with screens against both walls, a chair at each."""
    shape = Build()
    for side, x in ((1, -2.85), (-1, 3.25)):
        for k, y in enumerate((3.4, 5.4, 7.4)):
            _station(shape, (x, y), (side, k))
    shape.obj("stations")


def _station(shape, spot, which):
    """which: (the way its chair is along X, its place in the row)."""
    (x, y), (side, k) = spot, which
    desk, dark = kit.mat("#4E565C", rough=0.5), kit.mat("#1C2026", rough=0.5)
    shape.box((x, y, 0.72), (0.8, 1.6, 0.06), desk).box((x - side * 0.2, y, 0.36), (0.3, 1.4, 0.7), dark)
    for j in (-0.4, 0.4):
        glow = kit.mat(("#5FB8E0", "#70D0A0", "#E0A860")[(k + (j > 0)) % 3], glow=1.1)
        shape.box((x - side * 0.1, y + j, 1.1), (0.08, 0.68, 0.46), dark).box((x - side * 0.055, y + j, 1.1), (0.01, 0.6, 0.38), glow)
        shape.rod(((x - side * 0.1, y + j, 0.74), (x - side * 0.1, y + j, 0.9)), 0.03, dark)
    seat = x + side * 0.75
    shape.box((seat, y, 0.46), (0.46, 0.46, 0.08), dark).box((seat + side * 0.22, y, 0.8), (0.07, 0.44, 0.5), dark)
    shape.rod(((seat, y, 0.06), (seat, y, 0.44)), 0.035, dark).rod(((seat, y, 0.0), (seat, y, 0.06)), 0.24, dark)
