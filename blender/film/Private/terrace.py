"""H3's roof terrace: paved, a low wall in front that he stands on, a railing along the far edge, and lamps. z = 0 is its floor, the city is toward +Y."""

from . import finish, kit
from .build import Build

TOP, FAR, WIDE = 1.0, 6.4, 7.0      # of the low wall; y of the railing; half the terrace's width
DROP = 78.0                        # the streets are this far down


def _floor():
    pale, dark = finish.plaster("#5E5666"), finish.plaster("#4A4454")
    shape = Build()
    for i in range(-7, 7):
        for j in range(-2, 8):
            shape.box((i + 0.5, j * 0.85 - 0.3, -0.05), (0.985, 0.835, 0.1), pale if (i + j) % 2 else dark)
    shape.box((0, 2.0, -DROP / 2 - 0.1), (2 * WIDE, 10.0, DROP), finish.plaster("#2A2638"))
    shape.obj("terrace_floor")


def _railing():
    iron, shape = kit.mat("#15141E", rough=0.4, metal=0.6), Build()
    for z in (0.12, 0.55, 1.0):
        shape.box((0, FAR, z), (2 * WIDE, 0.05, 0.05), iron)
    for k in range(57):
        shape.box((-WIDE + 0.25 * k, FAR, 0.52), (0.02, 0.02, 0.96), iron)
    for x in (-WIDE, -3.5, 0.0, 3.5, WIDE):
        shape.box((x, FAR, 0.55), (0.08, 0.08, 1.1), iron)
    shape.obj("terrace_railing")


def build():
    _floor()
    _railing()
    stone = finish.plaster("#7C7482")
    Build().box((0, 0.0, TOP / 2 - 0.03), (2 * WIDE, 0.4, TOP - 0.06), finish.plaster("#57515F")).box((0, 0, TOP - 0.03), (2 * WIDE, 0.52, 0.06), stone).obj("terrace_wall")
