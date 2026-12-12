"""The rig: a round truss hung from the ceiling's beams on rods, and sixteen lamps in yokes under it."""

import math

from mathutils import Matrix, Vector

from ... import kit
from ...build import Build
from .. import plan

CEILING, RODS = 13.62, 8
CAN = 0.17                       # radius of a lamp's body
WATTS = {"throne": 1000, "pit": 1800, "board": 1500, "rows": 2600}
CONE = {"throne": 38, "pit": 48, "board": 56, "rows": 46}
GOLD, COOL = "#FFD9A4", "#FFE9CC"
GLARE = 34.0                     # how bright a lens is when its lamp is full on


def _around(radius, degrees, z):
    (x, y, _), a = plan.TRUSS[0], math.radians(degrees)
    return (x + radius * math.cos(a), y + radius * math.sin(a), z)


def _truss():
    """Four chords and their web, all the way round, and the rods it hangs on."""
    (_, _, high), middle, side = plan.TRUSS
    steel, shape, half = kit.mat("#5A5E68", metal=0.9, rough=0.35), Build(), side / 2
    edge = [(middle + a * half, high + b * half) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for radius, z in edge:
        shape.tube([_around(radius, 360 * k / 96, z) for k in range(97)], 0.025, steel, sides=8)
    for k in range(64):
        here, there = 360 * k / 64, 360 * (k + 1) / 64
        for (a, b), flip in (((0, 3), 0), ((1, 2), 1), ((0, 1), 0), ((3, 2), 1)):
            first, second = (a, b) if (k + flip) % 2 else (b, a)
            shape.rod((_around(edge[first][0], here, edge[first][1]), _around(edge[second][0], there, edge[second][1])), 0.011, steel)
    for k in range(RODS):
        _rod(shape, steel, 360 * (k + 0.5) / RODS)
    return shape.obj("rig_truss")


def _rod(shape, steel, degrees):
    """From a plate on the ceiling to a bridle over the truss."""
    high, middle, half = plan.TRUSS[0][2], plan.TRUSS[1], plan.TRUSS[2] / 2
    knot = _around(middle, degrees, high + half + 0.4)
    shape.rod((knot, _around(middle, degrees, CEILING + 0.4)), 0.018, steel)
    shape.box(_around(middle, degrees, CEILING + 0.36), (0.3, 0.3, 0.04), steel)
    shape.box(_around(middle, degrees, high + half + 0.42), (0.08, 0.08, 0.1), steel)
    for side in (-half, half):
        shape.rod((knot, _around(middle + side, degrees, high + half)), 0.012, steel)


def _head():
    """A lamp's body on its own axes: it shines along -Z, its pivot is the origin."""
    black, steel, front = kit.mat("#15161B", rough=0.45, metal=0.3), kit.mat("#4A4E5C", rough=0.3, metal=0.9), -plan.THROAT
    shape = Build().tube([(0, 0, 0.24), (0, 0, 0.18), (0, 0, front + 0.02)], [0.09, CAN, CAN], black, sides=28)
    ring = [(math.cos(2 * math.pi * k / 32) * (plan.LENS + 0.012), math.sin(2 * math.pi * k / 32) * (plan.LENS + 0.012), front) for k in range(33)]
    shape.tube(ring, 0.014, steel, sides=8)
    for k in range(5):
        fin = [(math.cos(2 * math.pi * i / 24) * (CAN + 0.004), math.sin(2 * math.pi * i / 24) * (CAN + 0.004), 0.14 - 0.04 * k) for i in range(25)]
        shape.tube(fin, 0.007, black, sides=6)
    shape.rod(((-CAN - 0.05, 0, 0), (CAN + 0.05, 0, 0)), 0.02, steel)
    return shape.mesh("rig_head")


def _yoke():
    """The fork that holds a lamp and the clamp on the truss. The pivot is the origin."""
    steel, up, shape = kit.mat("#2E3038", rough=0.4, metal=0.7), plan.HANG - plan.TRUSS[2] / 2, Build()
    for side in (-1, 1):
        shape.box((side * (CAN + 0.045), 0, 0.12), (0.014, 0.05, 0.32), steel)
        shape.rod(((side * (CAN + 0.02), 0, 0), (side * (CAN + 0.08), 0, 0)), 0.035, steel)
    shape.box((0, 0, 0.28), (2 * CAN + 0.104, 0.05, 0.016), steel)
    shape.rod(((0, 0, 0.28), (0, 0, up - 0.02)), 0.022, steel)
    shape.box((0, 0, up - 0.03), (plan.TRUSS[2] + 0.1, 0.09, 0.03), steel)
    return shape.mesh("rig_yoke")


def _kind(k):
    return "throne" if k in (0, 1, 15, 3, 13) else "pit" if k in (2, 14) else "board" if k in (4, 12) else "rows"


class Lamp:
    def __init__(self, k, meshes):
        head, yoke, (pivot, aim) = *meshes, plan.SPOTS[k]
        way = Vector(aim) - Vector(pivot)
        yaw = math.atan2(way.y, way.x) - math.pi / 2
        self._lit = kit.mat("#FFEFD6", glow=0.02, key=f"rig_lens_{k}")
        self.way, self.middle = way.normalized(), Vector(plan.lens(k)[0])
        fork = kit.add(yoke, pivot)
        fork.rotation_euler = (0, 0, yaw)
        body = kit.add(head, pivot)
        turn = Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(math.atan2(math.hypot(way.x, way.y), -way.z), 4, "X")
        body.matrix_world = Matrix.Translation(pivot) @ turn
        glass = kit.add(Build().ball((0, 0, -plan.THROAT), (plan.LENS, plan.LENS, 0.02), self._lit, sides=32).mesh("rig_lens"))
        glass.matrix_world = body.matrix_world
        self._watts = WATTS[_kind(k)]
        self._light = kit.lamp("SPOT", (self.middle + self.way * 0.03, aim), (0, COOL if _kind(k) == "rows" else GOLD, CONE[_kind(k)]))
        self._light.data.shadow_soft_size = plan.LENS

    def show(self, level):
        self._light.data.energy = self._watts * level
        kit.glow_level(self._lit, 0.02 + GLARE * level)


class Rig:
    def __init__(self):
        _truss()
        meshes = (_head(), _yoke())
        self.lamps = [Lamp(k, meshes) for k in range(len(plan.SPOTS))]

    def show(self, levels):
        """16 levels, 0 dark to 1 full. More than 1 is allowed."""
        for lamp, level in zip(self.lamps, levels):
            lamp.show(level)

    def lens(self, k):
        return self.lamps[k].middle.copy(), self.lamps[k].way.copy(), plan.LENS
