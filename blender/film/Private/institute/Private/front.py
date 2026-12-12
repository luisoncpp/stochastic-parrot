"""The wall: storeys of windows, two of them real openings into rooms, cornices, and the roof."""

import random

from ... import finish, kit
from ...build import Build

GROUND, STOREY, HALF, THICK = -45.0, 3.6, 12.2, 0.4
STOREYS = range(-12, 6)                     # 0 is the study's
ROOF = STOREY * 6
COLUMNS = tuple(round(-10.2 + 3.4 * k, 2) for k in range(7))
STUDY, MEETING = (-2.3, 0.7, 0.8, 2.75), (-3.2, 3.2, STOREY * 2 + 0.75, STOREY * 2 + 3.0)   # openings: x0, x1, low, high
WARM, COLD = ("#FFC27A", "#FFD39A", "#FFB562"), "#7F9CFF"


def _hole(storey):
    return {0: STUDY, 2: MEETING}.get(storey)


def _wall(stone, storey):
    low, high = storey * STOREY, (storey + 1) * STOREY
    shape, hole = Build(), _hole(storey)
    if hole is None:
        return shape.box((0, THICK / 2, (low + high) / 2), (2 * HALF, THICK, STOREY), stone).obj("front")
    x0, x1, z0, z1 = hole
    for a, b, c, d in ((-HALF, x0, low, high), (x1, HALF, low, high), (x0, x1, low, z0), (x0, x1, z1, high)):
        shape.box(((a + b) / 2, THICK / 2, (c + d) / 2), (b - a, THICK, d - c), stone)
    return shape.obj("front")


def _surround(shape, hole, trim):
    """Jambs, head and sill of a window, standing out of the wall."""
    x0, x1, z0, z1 = hole
    middle, wide = (x0 + x1) / 2, x1 - x0
    for x in (x0 - 0.09, x1 + 0.09):
        shape.box((x, -0.04, (z0 + z1) / 2), (0.18, 0.1, z1 - z0 + 0.1), trim)
    shape.box((middle, -0.05, z1 + 0.14), (wide + 0.5, 0.14, 0.24), trim).box((middle, -0.07, z0 - 0.06), (wide + 0.46, 0.24, 0.1), trim)


def _blind(dice, hole, lit):
    """A window that is not a real opening: a pane set in the wall, dark or lit, with a curtain or somebody's lamp behind."""
    x0, x1, z0, z1 = hole
    shape, middle = Build(), (x0 + x1) / 2
    tone = dice.choice(WARM) if dice.random() < 0.8 else COLD
    pane = kit.mat(tone, glow=round(dice.uniform(0.5, 1.1), 1)) if lit else kit.mat("#10142A", rough=0.12)
    shape.box((middle, -0.012, (z0 + z1) / 2), (x1 - x0, 0.03, z1 - z0), pane)
    if lit:
        low = dice.uniform(0.1, 0.6) * (z1 - z0)
        shape.box((middle, -0.03, z1 - low / 2), (x1 - x0, 0.008, low), kit.mat("#7A5236", glow=0.35))
        for side in (-1, 1):
            shape.box((middle + side * 0.42 * (x1 - x0), -0.029, (z0 + z1) / 2), (0.16 * (x1 - x0), 0.007, z1 - z0), kit.mat("#6A3A2C", glow=0.25))
    frame = kit.mat("#2A2028", rough=0.5)
    shape.box((middle, -0.04, (z0 + z1) / 2), (0.06, 0.04, z1 - z0), frame).box((middle, -0.04, z0 + 0.62 * (z1 - z0)), (x1 - x0, 0.04, 0.05), frame)
    return shape.obj("blind_window")


def glazing(hole, columns, rows):
    """Frames and clear glass in a real opening, at the wall's middle."""
    x0, x1, z0, z1 = hole
    frame, shape = kit.mat("#3A2A22", rough=0.5), Build()
    for k in range(columns + 1):
        x = x0 + 0.03 + (x1 - x0 - 0.06) * k / columns
        shape.box((x, 0.2, (z0 + z1) / 2), (0.05, 0.06, z1 - z0), frame)
    for z in (z0 + 0.03, *(z0 + (z1 - z0) * share for share in rows), z1 - 0.03):
        shape.box(((x0 + x1) / 2, 0.2, z), (x1 - x0, 0.055, 0.05), frame)
    shape.obj("window_frame")
    Build().box(((x0 + x1) / 2, 0.2, (z0 + z1) / 2), (x1 - x0, 0.006, z1 - z0), kit.mat("#9FB0D8", alpha=0.04, rough=0.05)).obj("window_glass")


def _roof(stone, trim, dark):
    shape = Build().box((0, 7.2, ROOF - 0.15), (2 * HALF, 14.0, 0.3), dark)
    shape.box((0, 0.0, ROOF + 0.15), (2 * HALF + 0.7, 0.9, 0.5), trim).box((0, 0.2, ROOF + 0.75), (2 * HALF, 0.36, 0.7), stone)
    for k in range(25):
        shape.box((-HALF + 0.2 + k * 0.99, -0.3, ROOF - 0.2), (0.3, 0.34, 0.24), trim)
    for x, y in ((-7.0, 8.0), (6.5, 9.5)):
        shape.box((x, y, ROOF + 1.1), (3.2, 2.6, 2.2), dark).box((x, y, ROOF + 2.3), (3.5, 2.9, 0.16), trim)
    for x in (-2.5, 1.5, 9.5):
        shape.box((x, 5.0, ROOF + 0.45), (1.6, 1.1, 0.9), trim).tube([(x, 5.0, ROOF + 0.9), (x, 5.0, ROOF + 1.2)], 0.4, dark)
    for k, x in enumerate((-4.8, 4.0)):
        shape.rod(((x, 8.5, ROOF), (x, 8.5, ROOF + 4.5)), 0.04, dark).rod(((x - 0.7, 8.5, ROOF + 3.6), (x + 0.7, 8.5, ROOF + 3.6)), 0.02, dark)
    shape.obj("roof")


def build():
    dice, stone, trim, dark = random.Random(21), finish.plaster("#6A5E6A"), finish.plaster("#857884"), finish.plaster("#262230")
    shape = Build()
    for storey in STOREYS:
        _wall(stone, storey)
        low = storey * STOREY
        shape.box((0, -0.32, low - 0.02), (2 * HALF + 0.2, 0.72, 0.2), trim).box((0, -0.16, low - 0.2), (2 * HALF + 0.2, 0.36, 0.18), trim)
        for x in COLUMNS:
            hole = (x - 0.75, x + 0.75, low + 0.8, low + 2.75)
            real = _hole(storey)
            if real and real[0] - 1.1 < x < real[1] + 1.1:
                continue
            _surround(shape, hole, trim)
            _blind(dice, hole, lit=dice.random() < 0.45 or x == 0)
    for hole in (STUDY, MEETING):
        _surround(shape, hole, trim)
    for x in (-HALF + 0.3, HALF - 0.3):
        shape.box((x, -0.08, (GROUND + ROOF) / 2), (0.9, 0.3, ROOF - GROUND), trim)
    shape.box((0, 14.4, (GROUND + ROOF) / 2), (2 * HALF, 0.4, ROOF - GROUND), stone)
    for side in (-1, 1):
        shape.box((side * (HALF - 0.2), 7.2, (GROUND + ROOF) / 2), (0.4, 14.0, ROOF - GROUND), stone)
    shape.obj("front_trim")
    _roof(stone, trim, dark)
    glazing(STUDY, 3, (0.7,))
    glazing(MEETING, 5, (0.72,))
