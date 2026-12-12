"""The study's balcony: a slab on brackets and a stone parapet a drone can stand on."""

from ... import finish
from ...build import Build

TOP = (0.22, -1.05, 1.0)
WIDE, DEEP = (-2.9, 1.3), 1.2


def build():
    stone, trim, shape = finish.plaster("#6A5E6A"), finish.plaster("#857884"), Build()
    (x0, x1), y = WIDE, TOP[1]
    middle, wide = (x0 + x1) / 2, x1 - x0
    shape.box((middle, -DEEP / 2, -0.08), (wide, DEEP, 0.16), trim)
    shape.box((middle, y, 0.93), (wide, 0.42, 0.14), trim).box((middle, y, 0.06), (wide, 0.22, 0.12), trim)
    for side in (x0 + 0.12, x1 - 0.12):
        shape.box((side, -0.55, 0.93), (0.24, 1.1, 0.14), trim).box((side, y, 0.46), (0.24, 0.24, 0.84), trim)
    count = 15
    for k in range(1, count):
        x = x0 + 0.2 + (wide - 0.4) * k / count
        shape.tube([(x, y, z) for z in (0.1, 0.2, 0.34, 0.5, 0.64, 0.76, 0.87)], [0.06, 0.05, 0.085, 0.06, 0.04, 0.05, 0.065], stone, sides=14)
    for x in (x0 + 0.5, middle, x1 - 0.5):
        shape.box((x, -0.35, -0.3), (0.2, 0.7, 0.3), trim).box((x, -0.18, -0.55), (0.2, 0.36, 0.3), trim)
    shape.obj("balcony")
