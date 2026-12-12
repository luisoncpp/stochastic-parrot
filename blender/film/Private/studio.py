"""F4's room in the blackout: the wall with its window, the desk, the candle, the laptop and webcam of the backup stream.

The pundit's chair is at SEAT, facing -Y. The window is behind him, to his left (+X).
"""

import math

from . import finish, kit
from .build import Build

SEAT, DESK, WALL = (-0.42, 0.5, 0.0), 0.77, 1.75   # the floor under him, the desk's top, the wall's inner face
WICK = (-0.02, -0.12, DESK + 0.335)
HOLE = ((-0.02, 2.3), (0.86, 2.25))   # the window: across, up


def _wall(plaster, trim):
    (left, right), (low, high) = HOLE
    shape, y = Build(), WALL + 0.11
    for (x0, x1), (z0, z1) in (((-4, left), (0, 3)), ((right, 4), (0, 3)), ((left, right), (0, low)), ((left, right), (high, 3))):
        shape.box(((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, 0.22, z1 - z0), plaster)
    shape.box((-4, -1, 1.5), (0.2, 6, 3), plaster).box((4, -1, 1.5), (0.2, 6, 3), plaster).box((0, -1, 3.05), (8.2, 6, 0.1), plaster)
    shape.obj("wall")
    Build().box((0, WALL - 0.012, 0.06), (8, 0.024, 0.12), trim).obj("skirting")
    Build().box((0, -1, -0.05), (8.2, 6, 0.1), finish.planks("#5A3E2C")).obj("floor")


def _window(trim):
    (left, right), (low, high) = HOLE
    shape, y = Build(), WALL + 0.08
    wide, tall, across, up = right - left, high - low, (left + right) / 2, (low + high) / 2
    for x in (left + 0.03, right - 0.03):
        shape.box((x, y, up), (0.06, 0.07, tall), trim)
    for z in (low + 0.03, high - 0.03):
        shape.box((across, y, z), (wide - 0.12, 0.066, 0.06), trim)
    shape.box((1.36, y, up), (0.05, 0.05, tall - 0.12), trim)
    shape.box((across, WALL - 0.04, low - 0.02), (wide + 0.16, 0.22, 0.035), trim)
    shape.obj("frame")
    pane = kit.mat("#B8C8E8", alpha=0.05, rough=0.05)
    Build().box((across, y, up), (wide - 0.12, 0.006, tall - 0.12), pane).obj("pane")


def _curtain(across, cloth):
    """Hangs from the rod in folds. across: (x0, x1)."""
    (x0, x1), rows = across, []
    for k in range(25):
        z = 2.4 - 2.3 * k / 24
        rows.append([(x0 + (x1 - x0) * i / 72 + 0.015 * math.sin(k * 0.4 + i * 0.2),
                      WALL - 0.14 + 0.035 * math.sin(i / 72 * 34) * (0.6 + 0.4 * k / 24), z) for i in range(73)])
    Build().sheet(rows, (cloth, True)).obj("curtain")


def _desk(top, dark):
    shape = Build().box((0, -0.15, DESK - 0.02), (2.5, 0.8, 0.04), top)
    shape.box((0, -0.15, DESK - 0.085), (2.3, 0.64, 0.09), dark)
    for x in (-1.13, 1.13):
        for y in (-0.46, 0.16):
            shape.box((x, y, (DESK - 0.04) / 2), (0.065, 0.065, DESK - 0.04), dark)
    shape.obj("desk")


def _chair(dark):
    (x, y, z), shape, seat = SEAT, Build(), 0.44
    shape.box((x, y, seat), (0.46, 0.44, 0.04), dark).box((x, y + 0.26, 0.78), (0.44, 0.03, 0.3), dark)
    for side in (-0.19, 0.19):
        shape.rod(((x + side, y + 0.21, seat), (x + side, y + 0.27, 0.9)), 0.018, dark)
        for back in (-0.18, 0.19):
            shape.rod(((x + side, y + back, seat), (x + side * 1.1, y + back * 1.1, z)), 0.018, dark)
    shape.obj("chair")


def _turned(profile, centre):
    (x, y, z) = centre
    return [[(x + r * math.cos(a), y + r * math.sin(a), z + h) for a in (2 * math.pi * k / 24 for k in range(24))] for r, h in profile]


class Candle:
    def __init__(self):
        x, y, _ = WICK
        wax = kit.mat("#F0DFBE", rough=0.55, key="wax")
        kit.shader_of(wax).inputs["Subsurface Weight"].default_value = 0.5
        stem = ((0.075, 0.0), (0.08, 0.012), (0.03, 0.02), (0.014, 0.05), (0.02, 0.09), (0.014, 0.13), (0.04, 0.15), (0.042, 0.158))
        shape = Build().shut(_turned(stem, (x, y, DESK)), (kit.brass(), True))
        shape.shut(_turned(((0.019, 0.155), (0.019, 0.3), (0.0205, 0.316), (0.014, 0.318), (0.006, 0.31)), (x, y, DESK)), (wax, True))
        for turn, low in ((0.4, 0.2), (2.3, 0.25), (4.4, 0.17)):
            dx, dy = x + 0.019 * math.cos(turn), y + 0.019 * math.sin(turn)
            shape.tube([(dx, dy, DESK + h) for h in (0.312, (low + 0.31) / 2, low)], [0.003, 0.0035, 0.005], wax, round=True)
        shape.tube([(x, y, DESK + 0.308), (x + 0.002, y, DESK + 0.332)], 0.0016, kit.mat("#14100C"))
        shape.obj("candle")
        drop = ((0.001, 0.0), (0.006, 0.006), (0.0085, 0.016), (0.006, 0.03), (0.0025, 0.044), (0.0005, 0.054))
        self._flame = Build().shut(_turned(drop, (0, 0, 0)), (kit.mat("#FFB25E", glow=9), True)).obj("flame", (x, y, WICK[2] - 0.008))
        self._light = kit.lamp("POINT", ((x - 0.03, y - 0.12, WICK[2] + 0.05), (0, 0, 0)), (15, "#FFA458", 0.05))
        self._key = kit.lamp("AREA", ((0.15, -0.85, 1.42), (-0.42, 0.4, 1.2)), (10, "#FFB070", 0.5))

    def show(self, t):
        flick = 1 + 0.07 * math.sin(t * 23) * math.sin(t * 9) + 0.03 * math.sin(t * 5.1)
        self._light.data.energy, self._key.data.energy = 15 * flick, 10 * flick
        self._flame.scale = (1, 1, flick)
        self._flame.rotation_euler = (0.05 * math.sin(t * 7), 0.08 * math.sin(t * 5.3), 0)


def _laptop(dark):
    """Seen from behind, its screen on his face, a webcam clipped on it: this is the stream."""
    (x, y, z), turn = (0.46, -0.2, DESK), 0.75
    shape = Build().box((x, y, z + 0.009), (0.33, 0.23, 0.018), dark, turn=turn)
    wide, up, back = 0.165, 0.22, 0.068
    ax, ay = math.cos(turn), math.sin(turn)
    foot = (x + 0.11 * ay, y - 0.11 * ax)
    lid = [(foot[0] + s * wide * ax + k * back * ay, foot[1] + s * wide * ay - k * back * ax, z + 0.018 + k * up)
           for s, k in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
    shape.poly(lid, dark)
    shape.poly([(px - 0.004 * ay, py + 0.004 * ax, pz) for px, py, pz in lid], kit.mat("#A8C0E8", glow=1.2))
    mx, my, mz = [(a + b) / 2 for a, b in zip(lid[2], lid[3])]
    shape.ball((mx, my, mz + 0.025), (0.03, 0.022, 0.022), dark).box((mx, my, mz + 0.004), (0.02, 0.03, 0.03), dark)
    shape.obj("laptop")
    kit.lamp("AREA", ((x + 0.02, y - 0.05, z + 0.2), (SEAT[0], SEAT[1] - 0.1, 1.2)), (2.5, "#A8C4FF", 0.25))


def build():
    trim, plaster, cloth = kit.wood("#4A3226"), finish.plaster("#7A6656"), finish.cloth("#6E2F35")
    _wall(plaster, trim)
    _window(trim)
    Build().rod(((-0.35, WALL - 0.14, 2.42), (2.7, WALL - 0.14, 2.42)), 0.014, kit.brass()).obj("curtain_rod")
    _curtain((-0.34, 0.02), cloth)
    _curtain((1.95, 2.6), cloth)
    _desk(kit.wood("#4A3226"), kit.wood("#4A3226"))
    _chair(trim)
    _laptop(kit.mat("#22242C", rough=0.35, metal=0.5))
    kit.lamp("AREA", ((1.2, 1.5, 2.2), (-0.4, 0.6, 1.1)), (7, "#7F94E0", 0.8))
    kit.lamp("AREA", ((-1.5, 0.1, 2.7), (-1.5, WALL, 1.3)), (9, "#FFB070", 0.8))
    return Candle()
