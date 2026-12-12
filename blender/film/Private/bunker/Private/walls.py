"""The room itself: floor, walls, ceiling with lamps, the map, the back door; and the thick window we look through."""

import math

from ... import finish, kit
from ...build import Build

BACK, HIGH = 9.0, 3.2
GLASS, SILL, HEAD, HALF = 0.6, 0.98, 1.97, 1.5    # y of the pane, its foot, its top, half its width
LANDS = (((-1.25, 0.35), (0.3, 0.2)), ((-0.95, 0.12), (0.2, 0.12)), ((-0.78, -0.25), (0.15, 0.28)), ((0.02, 0.33), (0.2, 0.13)),
         ((0.1, -0.1), (0.2, 0.3)), ((0.65, 0.33), (0.48, 0.21)), ((0.8, 0.06), (0.18, 0.14)), ((1.15, -0.34), (0.2, 0.13)))


def room():
    plaster, steel = finish.plaster("#6C7A72"), kit.mat("#4A545C", rough=0.45, metal=0.5)
    Build().box((0, 4.8, -0.05), (9, 8.6, 0.1), finish.plaster("#4A4E50")).obj("floor")
    shape = Build().box((0, BACK, 1.6), (9, 0.2, 3.4), plaster).box((0, 4.8, HIGH + 0.05), (9, 8.6, 0.1), plaster)
    for x in (-3.4, 3.8):
        shape.box((x, 4.8, 1.6), (0.2, 8.6, 3.4), plaster)
        for y in (2.2, 4.4, 6.6):
            shape.box((x * 0.965, y, 1.6), (0.2, 0.28, 3.4), steel)
    shape.box((0, BACK - 0.12, 0.5), (9, 0.06, 1.0), finish.plaster("#3E4A48")).obj("room")
    _ceiling()
    _map()
    _door(steel)


def _ceiling():
    tube, steel = kit.mat("#FFF0D8", glow=5.0), kit.mat("#3A4048", rough=0.4, metal=0.6)
    shape = Build()
    for x in (-1.6, 1.8):
        for y in (3.2, 5.2, 7.2):
            shape.box((x, y, HIGH - 0.14), (0.34, 1.3, 0.1), steel).box((x, y, HIGH - 0.2), (0.2, 1.16, 0.03), tube)
    shape.tube([(0.1, 1.2, HIGH - 0.2), (0.1, 8.8, HIGH - 0.2)], 0.09, steel).obj("ceiling_lamp")


def _map():
    shape, frame = Build(), kit.mat("#2B3036", rough=0.4, metal=0.6)
    at = BACK - 0.17
    shape.box((-0.95, at, 1.95), (3.3, 0.08, 1.5), frame).box((-0.95, at - 0.05, 1.95), (3.16, 0.02, 1.36), kit.mat("#123A58", glow=0.55))
    land, line, mark = kit.mat("#58B08A", glow=0.9), kit.mat("#3C7FA6", glow=0.8), kit.mat("#FF6A50", glow=3.0)
    for (x, z), (wide, tall) in LANDS:
        ring = [(k / 22 * 2 * math.pi, 1 + 0.16 * math.sin(3 * k + x * 9) + 0.1 * math.sin(5 * k + z * 7)) for k in range(22)]
        shape.poly([(-0.95 + x + wide * r * math.cos(a), at - 0.064, 1.95 + z + tall * r * math.sin(a)) for a, r in ring], land)
    for k in range(-3, 4):
        shape.box((-0.95 + k * 0.45, at - 0.066, 1.95), (0.008, 0.004, 1.34), line)
        shape.box((-0.95, at - 0.066, 1.95 + k * 0.19), (3.1, 0.004, 0.008), line)
    for x, z in ((-1.0, 0.1), (0.05, 0.36), (0.8, 0.3)):
        shape.ball((-0.95 + x, at - 0.07, 1.95 + z), (0.045, 0.01, 0.045), mark, sides=12)
    shape.obj("map")


def _door(steel):
    x, y, shape = 3.0, BACK - 0.14, Build()
    shape.box((x, y, 1.1), (1.2, 0.08, 2.3), kit.mat("#2B3036", rough=0.4, metal=0.5)).box((x, y - 0.06, 1.07), (1.0, 0.06, 2.12), steel)
    wheel = [(x + 0.17 * math.cos(a), y - 0.16, 1.15 + 0.17 * math.sin(a)) for a in (k / 24 * 2 * math.pi for k in range(25))]
    shape.tube(wheel, 0.02, kit.brass()).rod(((x - 0.17, y - 0.16, 1.15), (x + 0.17, y - 0.16, 1.15)), 0.014, kit.brass())
    shape.rod(((x, y - 0.18, 1.15), (x, y - 0.05, 1.15)), 0.03, steel)
    shape.box((x, y - 0.08, 2.42), (0.5, 0.06, 0.14), kit.mat("#FFB060", glow=2.5)).obj("door")


def window():
    steel, rubber = kit.mat("#8A949A", rough=0.4, metal=0.5), kit.mat("#16181C", rough=0.7)
    wall, shape = finish.plaster("#5A656C"), Build()
    shape.box((0, GLASS, SILL / 2), (9, 0.36, SILL), wall).box((0, GLASS, (HEAD + 3.6) / 2), (9, 0.36, 3.6 - HEAD), wall)
    for side in (-1, 1):
        shape.box((side * (HALF + 1.5), GLASS, 1.7), (3.0, 0.36, 3.6), wall)
        shape.box((side * HALF, GLASS - 0.02, (SILL + HEAD) / 2), (0.14, 0.44, HEAD - SILL + 0.14), steel)
        shape.box((side * (HALF - 0.085), GLASS, (SILL + HEAD) / 2), (0.04, 0.2, HEAD - SILL), rubber)
    for z in (SILL, HEAD):
        shape.box((0, GLASS - 0.02, z), (2 * HALF + 0.14, 0.44, 0.09), steel)
        for k in range(-9, 10):
            shape.ball((k * 0.22, GLASS - 0.245, z), (0.016, 0.01, 0.016), steel, sides=10)
    shape.obj("window")
    Build().box((0, GLASS, (SILL + HEAD) / 2), (2 * HALF - 0.1, 0.1, HEAD - SILL - 0.06), kit.mat("#8FC4B4", alpha=0.07, rough=0.04)).obj("glass")
    sheen, streaks = kit.mat("#CFE8E4", alpha=0.12, rough=0.3), Build()
    low, high = SILL + 0.06, HEAD - 0.06
    for x, wide in ((-1.45, 0.2), (-1.12, 0.06), (1.25, 0.3)):
        streaks.poly([(x, 0.54, low), (x + wide, 0.54, low), (x + wide + 0.5, 0.54, high), (x + 0.5, 0.54, high)], sheen)
    streaks.obj("glass_sheen")
