"""Bentwood chairs, overturned, each lying on the floor."""

import math

from mathutils import Euler, Vector

from ... import kit
from ...build import Build

# where, and how it lies: (x, y, turn about the vertical), (tipped forward or back, or over on a side)
LYING = (((-1.15, -2.75, 0.5), (math.radians(90), 0)), ((1.35, -2.1, 2.3), (0, math.radians(90))),
         ((-1.75, -1.15, 1.2), (0, -math.radians(90))), ((2.6, -0.95, -0.7), (math.radians(-90), 0)))


def _chair():
    oak, dark, shape = kit.wood("#5E3A20"), kit.wood("#3E2818"), Build()
    seat = [[(r * math.cos(a), r * math.sin(a), z) for a in (2 * math.pi * k / 32 for k in range(32))]
            for r, z in ((0.19, 0.435), (0.21, 0.44), (0.21, 0.46), (0.19, 0.465), (0.002, 0.458))]
    shape.shut(seat, (oak, True))
    for x, y in ((-0.16, -0.15), (0.16, -0.15)):
        shape.tube([(x, y, 0.44), (x * 1.12, y * 1.12, 0.2), (x * 1.25, y * 1.25, 0.0)], [0.016, 0.015, 0.012], dark)
    for x in (-0.15, 0.15):
        shape.tube([(x * 1.2, 0.26, 0.0), (x * 1.05, 0.19, 0.24), (x, 0.16, 0.46), (x * 1.05, 0.19, 0.7), (x * 0.95, 0.22, 0.82)],
                   [0.012, 0.015, 0.016, 0.015, 0.014], dark)
    arch = [(0.142 * math.cos(a), 0.22 + 0.01 * math.sin(a), 0.82 + 0.09 * math.sin(a)) for a in (math.pi * k / 14 for k in range(15))]
    shape.tube(arch, 0.014, dark)
    inner = [(0.09 * math.cos(a), 0.195 + 0.015 * math.sin(a), 0.62 + 0.2 * math.sin(a)) for a in (math.pi * k / 14 for k in range(15))]
    shape.tube([(0.09, 0.165, 0.46), *inner, (-0.09, 0.165, 0.46)], 0.01, dark)
    hoop = [(0.165 * math.cos(a), 0.02 + 0.175 * math.sin(a), 0.2) for a in (2 * math.pi * k / 40 for k in range(41))]
    return shape.tube(hoop, 0.009, dark).obj("chair")


def scatter():
    """Each is turned over and then set down until its lowest point touches the floor."""
    for (x, y, yaw), (tip, over) in LYING:
        chair = _chair()
        turn = Euler((0, 0, yaw)).to_matrix() @ Euler((tip, over, 0)).to_matrix()
        chair.rotation_euler = turn.to_euler()
        low = min((turn @ v.co).z for v in chair.data.vertices)
        chair.location = Vector((x, y, -low))
