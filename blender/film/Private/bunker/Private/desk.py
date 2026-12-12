"""Our side: the desk under the window, the switch's cable over it, cut and frayed, and what he left beside it."""

import math

from mathutils import Vector

from ... import finish, kit
from ...build import Build

HIGH, THICK = 0.9, 0.024
CUT = (-0.14, -0.62, HIGH + THICK)
GAP = 0.075
FEATHERS = (((0.16, -0.86), 0.55, 0.34), ((0.33, -0.55), 1.9, 0.28), ((-0.46, -0.82), -0.55, 0.3))   # x and y, turn, length


def add():
    top, steel = _dull(kit.wood("#6E4A31")), kit.mat("#3A4048", rough=0.4, metal=0.5)
    shape = Build().box((0, -0.42, HIGH - 0.03), (4.4, 1.66, 0.06), top)
    shape.box((0, -0.42, HIGH - 0.1), (4.2, 1.5, 0.08), kit.mat("#3A3028", rough=0.6))
    for x in (-2.0, 2.0):
        for y in (-1.15, 0.3):
            shape.box((x, y, 0.4), (0.09, 0.09, 0.82), steel)
    shape.obj("desk")
    Build().box((0, -1.2, -0.05), (9, 3.5, 0.1), finish.plaster("#3A3E44")).obj("floor_near")
    plate, red = kit.mat("#8A949C", rough=0.35, metal=0.8), kit.mat("#C8202C", rough=0.3)
    box = Build().box((-1.18, -0.2, HIGH + 0.07), (0.34, 0.26, 0.14), plate)
    box.rod(((-1.18, -0.2, HIGH + 0.14), (-1.18, -0.2, HIGH + 0.155)), 0.05, red)
    box.rod(((0.72, 0.4, 0.955), (0.72, 0.33, 0.955)), 0.05, plate).obj("junction")


def _dull(wood):
    """Its varnish off: the ceiling mirrored in it is what came out as grain."""
    links = wood.node_tree.links
    shader = kit.shader_of(wood)
    for link in list(shader.inputs["Roughness"].links):
        links.remove(link)
    shader.inputs["Roughness"].default_value = 0.85
    shader.inputs["Specular IOR Level"].default_value = 0.1
    return wood


def cable():
    """It comes through the sill at the right and went on to the box at the left."""
    black, (x, y, z) = kit.mat("#24262B", rough=0.42), CUT
    right = [(0.72, 0.4, 0.955), (0.72, 0.2, 0.945), (0.66, -0.05, z), (0.46, -0.3, z), (0.2, -0.5, z), (x + GAP, y + 0.02, z)]
    left = [(-1.02, -0.22, 0.95), (-0.86, -0.3, z), (-0.62, -0.5, z), (-0.38, -0.6, z), (x - GAP, y, z)]
    Build().tube(_smooth(right), THICK, black, sides=24).tube(_smooth(left), THICK, black, sides=24).obj("cable")
    frayed = Build()
    for end, way in ((x + GAP, -1), (x - GAP, 1)):
        _strands(frayed, Vector((end, y + (0.02 if way < 0 else 0), z)), way)
    frayed.obj("strands")


def _smooth(knots, count=10):
    spots = [Vector(k) for k in knots]
    spots = [2 * spots[0] - spots[1], *spots, 2 * spots[-1] - spots[-2]]
    made = []
    for a, b, c, d in zip(spots, spots[1:], spots[2:], spots[3:]):
        for k in range(count):
            u = k / count
            made.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return [*made, spots[-2]]


def _strands(shape, end, way):
    """A cuff of paler insulation, then strands of copper that splay out of it. way: -1 or 1 along X."""
    copper, pale = kit.mat("#E8924A", metal=0.75, rough=0.24), kit.mat("#E6DCC8", rough=0.6)
    shape.rod((end, end + Vector((way * 0.014, 0, 0))), THICK * 0.74, pale)
    for k in range(13):
        a, r = k * 2.399963, THICK * 0.62 * math.sqrt((k + 0.5) / 13)
        out, long = Vector((0, math.cos(a), math.sin(a))), 0.045 + 0.02 * math.sin(k * 5.1)
        base = end + out * r + Vector((way * 0.012, 0, 0))
        tip = base + Vector((way * long, 0, 0)) + out * (0.012 + 0.95 * r)
        tip.z = max(tip.z, HIGH + 0.004)
        shape.tube([base, (base + tip) / 2 + out * 0.001, tip], [0.0034, 0.0034, 0.0024], copper, sides=8)


def feathers():
    for k, ((x, y), turn, long) in enumerate(FEATHERS):
        thing = _feather(long).obj("feather", (x, y, HIGH + 0.005 + 0.002 * k))
        thing.rotation_euler = (0, 0, turn)


def _vane(long, v, side):
    """A point of a feather that lies along +Y, curled up at its tip and edges. v: along it, 0 to 1. side: across, -1 to 1."""
    body = max(v - 0.16, 0.0) / 0.84
    wide = 0.17 * long * max(math.sin(math.pi * min(body, 1.0) ** 0.62), 0.0) ** 0.75
    notch = 1 - 0.12 * max(0.0, math.sin(v * 41)) ** 6
    lift = 0.06 * long * v ** 3 + 0.18 * wide * side * side + 0.0015
    return (side * wide * notch + 0.05 * long * v * v, long * v, lift)


def _feather(long):
    shape, teal, dark = Build(), kit.mat("#12A79C", rough=0.45), kit.mat("#0B6F86", rough=0.45)
    for sides, look in (((-1, -0.75, -0.5, -0.25, 0), teal), ((0, 0.25, 0.5, 0.75, 1), dark)):
        shape.sheet([[_vane(long, j / 48, s) for s in sides] for j in range(49)], (look, True))
    shaft = [Vector(_vane(long, j / 14, 0)) + Vector((0, 0, 0.0015)) for j in range(14)]
    return shape.tube(shaft, [0.0042 * (1 - j / 15) + 0.0006 for j in range(14)], kit.mat("#E9E0C8", rough=0.5), sides=8)
