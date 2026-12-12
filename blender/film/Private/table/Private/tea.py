"""The grandmaster's cup, its tea still turning, and the stool."""

import math

from mathutils import Vector

from ... import kit, pictures
from ...build import Build

TEA = 0.034  # radius of its surface


def _ring(radius, z, count=48):
    return [(radius * math.cos(a), radius * math.sin(a), z) for a in (2 * math.pi * k / count for k in range(count))]


class Cup:
    def __init__(self, spot):
        china, shape = kit.mat("#F2EDE2", rough=0.16), Build()
        shape.shut([_ring(r, z) for r, z in ((0.02, 0.0), (0.05, 0.004), (0.068, 0.012), (0.067, 0.014), (0.048, 0.008), (0.004, 0.007))], (china, True))
        cup = ((0.02, 0.008), (0.026, 0.01), (0.037, 0.03), (0.041, 0.06), (0.039, 0.06), (0.035, 0.032), (0.022, 0.014), (0.002, 0.013))
        shape.shut([_ring(r, z) for r, z in cup], (china, True))
        handle = [(0.036 + 0.02 * math.sin(a), 0, 0.036 - 0.015 * math.cos(a)) for a in (math.pi * k / 14 for k in range(15))]
        shape.tube(handle, 0.0036, china, round=True)
        shape.tube([(-0.05, -0.026, 0.0155), (-0.018, -0.05, 0.0165), (0.02, -0.056, 0.0155)], [0.0035, 0.002, 0.002], kit.mat("#C8CCD4", metal=1.0, rough=0.2), round=True)
        shape.obj("cup", spot)
        tea = pictures.printed("tea", (2 * TEA, 2 * TEA))
        self._tea = Build().poly([(x, y, 0.0) for x, y, _ in _ring(TEA + 0.0012, 0)], tea).obj("tea", Vector(spot) + Vector((0, 0, 0.0475)))
        kit.shader_of(tea).inputs["Roughness"].default_value = 0.05

    def show(self, t, since):
        """It was stirred a moment before `since` and is slowing down."""
        self._tea.rotation_euler = (0, 0, -9.0 * (1 - math.exp(-(t - since) * 0.55)) / 0.55)


def stool(spot):
    oak, dark, shape = kit.wood("#7A4A24"), kit.wood("#4E2E18"), Build()
    x, y, z = spot
    shape.shut([_ring(r, h) for r, h in ((0.17, 0.44), (0.19, 0.446), (0.19, 0.468), (0.175, 0.478), (0.02, 0.474))], (oak, True))
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        shape.tube([(0.12 * math.cos(a), 0.12 * math.sin(a), 0.446), (0.175 * math.cos(a), 0.175 * math.sin(a), 0.0)], [0.02, 0.016], dark)
    for k in range(4):
        a, b = math.pi / 4 + math.pi / 2 * k, math.pi / 4 + math.pi / 2 * (k + 1)
        shape.tube([(0.155 * math.cos(c), 0.155 * math.sin(c), 0.18) for c in (a, b)], 0.011, dark)
    return shape.obj("stool", (x, y, z))
