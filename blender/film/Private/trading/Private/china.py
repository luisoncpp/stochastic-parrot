"""A cup of coffee in its saucer, at rest on the desk."""

import math

from ... import kit
from ...build import Build

CUP = ((0.021, 0.004), (0.024, 0.006), (0.037, 0.03), (0.043, 0.062), (0.0445, 0.072), (0.0415, 0.072), (0.039, 0.06), (0.03, 0.02), (0.002, 0.014))
SAUCER = ((0.002, 0.004), (0.042, 0.004), (0.072, 0.014), (0.082, 0.02), (0.081, 0.017), (0.045, 0.0), (0.002, 0.0))


def _turned(shape, profile, material):
    rows = [[(r * math.cos(a), r * math.sin(a), z) for a in (2 * math.pi * k / 40 for k in range(40))] for r, z in profile]
    return shape.shut(rows, (material, True))


class Cup:
    def __init__(self, at):
        white, band = kit.mat("#F4EEE2", rough=0.18), kit.mat("#B8453A", rough=0.25)
        self.saucer = _turned(Build(), SAUCER, white).obj("saucer", at)
        shape = _turned(Build(), CUP, white).disc((0, 0, 0.056), 0.0375, kit.mat("#2A140A", rough=0.08))
        shape.tube([(0.0405, 0, 0.058), (0.062, 0, 0.056), (0.07, 0, 0.042), (0.06, 0, 0.026), (0.033, 0, 0.022)], 0.0048, white)
        ring = [[(r * math.cos(a), r * math.sin(a), z) for a in (2 * math.pi * k / 40 for k in range(40))] for r, z in ((0.0432, 0.056), (0.0446, 0.056), (0.0452, 0.063), (0.0436, 0.063))]
        shape.grid(ring, (band, True))
        self.cup = shape.obj("cup", at)
        self.cup.rotation_euler = (0, 0, -2.4)
