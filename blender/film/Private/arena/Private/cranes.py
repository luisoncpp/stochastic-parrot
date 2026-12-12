"""Six broadcast cameras, each hung at the tip of a crane that stands on the floor between the stage and the rows, balanced by weights."""

import math

from mathutils import Matrix, Vector

from ... import kit
from ...build import Build
from .. import plan

TAIL, DROP = 0.8, 0.24           # the arm beyond its fulcrum; how far the camera hangs under the tip


def _looks():
    return kit.mat("#16171C", rough=0.45, metal=0.3), kit.mat("#5A5E68", rough=0.3, metal=0.9)


def _stand(foot, high):
    """A dolly on wheels, and the column up to the fulcrum."""
    (x, y, z), (dark, steel), shape = foot, _looks(), Build()
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        end = (x + 0.5 * math.cos(a), y + 0.5 * math.sin(a), z + 0.09)
        shape.rod(((x, y, z + 0.2), end), 0.028, dark)
        across = Vector((-math.sin(a), math.cos(a), 0)) * 0.022
        shape.rod((Vector(end) - across - Vector((0, 0, 0.025)), Vector(end) + across - Vector((0, 0, 0.025))), 0.065, steel)
    shape.tube([(x, y, z + 0.14), (x, y, z + 0.32), (x, y, z + 0.34), (x, y, z + high - 0.1)], [0.09, 0.09, 0.05, 0.05], dark)
    shape.box((x, y, z + high - 0.04), (0.16, 0.16, 0.12), steel)
    return shape


def _arm(shape, fulcrum, tip):
    """A braced box arm, its weights on the tail, and the drop to the camera's head."""
    (dark, steel), way = _looks(), (tip - fulcrum).normalized()
    tail, up = fulcrum - way * TAIL, Vector((0, 0, 0.05))
    side = way.cross(Vector((0, 0, 1))).normalized() * 0.055
    for offset in (side + up, side - up, -side + up, -side - up):
        shape.rod((tail + offset, tip + offset * 0.5), 0.011, dark)
    for k in range(13):
        at = tail.lerp(tip, k / 13)
        shape.rod((at + side - up, at.lerp(tip, 0.07) + side + up), 0.006, dark).rod((at - side - up, at.lerp(tip, 0.07) - side + up), 0.006, dark)
    for k in range(4):
        shape.tube([tail + way * (0.05 * k - 0.02), tail + way * (0.05 * k + 0.022)], 0.17, steel, sides=24)
    shape.rod((fulcrum - side * 1.8, fulcrum + side * 1.8), 0.03, steel)
    shape.rod((tip, tip - Vector((0, 0, DROP - 0.12))), 0.02, steel)
    shape.ball(tip, (0.06, 0.06, 0.06), steel, sides=16)
    return shape


def _body(tally):
    """A broadcast camera that films along -Y, the tally light on its front, hung by its top."""
    dark, steel = _looks()
    shape = Build().box((0, 0.1, 0), (0.15, 0.42, 0.2), dark).box((0, -0.15, 0.0), (0.17, 0.1, 0.17), dark)
    shape.tube([(0, -0.18, 0), (0, -0.34, 0), (0, -0.36, 0)], [0.062, 0.07, 0.075], dark, sides=28)
    shape.tube([(0, -0.355, 0), (0, -0.362, 0)], 0.06, kit.mat("#0A1020", rough=0.05), sides=28)
    for side in (-1, 1):
        shape.box((side * 0.095, 0.05, 0.03), (0.014, 0.07, 0.18), steel)
    shape.box((0, 0.05, 0.122), (0.21, 0.07, 0.016), steel)
    shape.box((0, -0.12, 0.112), (0.075, 0.05, 0.03), dark)
    return shape.ball((0, -0.152, 0.116), (0.03, 0.02, 0.018), tally, sides=16).mesh("crane_camera")


class Crane:
    def __init__(self, k):
        foot, high, spot, aim = plan.CAMS[k]
        self._tally = kit.mat("#FF2A30", glow=0.02, key=f"tally_{k}")
        fulcrum, tip = Vector(foot) + Vector((0, 0, high)), Vector(spot) + Vector((0, 0, DROP))
        _arm(_stand(foot, high), fulcrum, tip).obj("crane")
        way = Vector(aim) - Vector(spot)
        self.camera = kit.add(_body(self._tally))
        turn = Matrix.Rotation(math.atan2(way.y, way.x) + math.pi / 2, 4, "Z") @ Matrix.Rotation(math.atan2(-way.z, math.hypot(way.x, way.y)), 4, "X")
        self.camera.matrix_world = Matrix.Translation(spot) @ turn
        self.tally_at = self.camera.matrix_world @ Vector((0, -0.17, 0.116))
        self._light = kit.lamp("POINT", (self.camera.matrix_world @ Vector((0, -0.3, 0.16)), aim), (0, "#FF3036", 0.03))

    def show(self, power):
        kit.glow_level(self._tally, 0.02 + 9.0 * power)
        self._light.data.energy = 2.0 * power


class Cranes:
    def __init__(self):
        self.all = [Crane(k) for k in range(len(plan.CAMS))]

    def show(self, power):
        """power: of all the tally lights, or a list of six."""
        levels = power if isinstance(power, (list, tuple)) else [power] * len(self.all)
        for crane, level in zip(self.all, levels):
            crane.show(level)
