"""L1's broadcast camera: a floor pedestal run down low, its lens on whatever it films, and the red tally lamp over the lens."""

import math

from mathutils import Vector

from . import kit
from .build import Build

TALLY = (0.0, -0.21, 0.185)   # of the lamp, from the head's pivot, the camera facing -Y
LAMP = (0.1, 0.02, 0.042)     # its size
DARK, LIT = 0.02, 26.0


def _pedestal(shape, high):
    """Three feet with wheels, a column, its ring handle and the head's pan."""
    grey, black = kit.mat("#4A4D55", rough=0.35, metal=0.8), kit.mat("#101014", rough=0.5)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        foot = (0.42 * math.cos(a), 0.42 * math.sin(a))
        shape.tube([(0, 0, 0.16), (*foot, 0.11)], 0.035, grey).ball((*foot, 0.055), (0.055, 0.055, 0.055), black, sides=16)
        shape.rod(((*foot, 0.05), (*foot, 0.11)), 0.02, grey)
    shape.rod(((0, 0, 0.1), (0, 0, high * 0.62)), 0.085, grey).rod(((0, 0, high * 0.6), (0, 0, high - 0.03)), 0.055, kit.mat("#B9BDC6", rough=0.2, metal=1.0))
    ring = [(0.19 * math.cos(a), 0.19 * math.sin(a), high * 0.72) for a in (2 * math.pi * k / 32 for k in range(33))]
    shape.tube(ring, 0.013, black)
    for k in range(3):
        a = math.radians(30 + 120 * k)
        shape.rod(((0, 0, high * 0.72), (0.19 * math.cos(a), 0.19 * math.sin(a), high * 0.72)), 0.009, black)
    return shape.rod(((0, 0, high - 0.05), (0, 0, high)), 0.09, black)


def _head():
    """The camera on its pan, facing -Y, its pivot the origin: body, box lens with a hood, viewfinder, two handles."""
    body, black, edge = kit.mat("#24262C", rough=0.45), kit.mat("#0B0B0E", rough=0.6), kit.mat("#5A5E68", rough=0.3, metal=0.8)
    shape = Build()
    shape.box((0, 0.0, 0.02), (0.12, 0.3, 0.04), black).box((0, 0.06, 0.15), (0.17, 0.42, 0.22), body)
    shape.box((0, -0.27, 0.14), (0.24, 0.26, 0.2), black).box((0, -0.41, 0.14), (0.26, 0.03, 0.22), edge).box((0, -0.43, 0.14), (0.21, 0.012, 0.17), black)
    shape.ball((0, -0.425, 0.14), (0.07, 0.02, 0.07), kit.mat("#1B2036", rough=0.04, metal=0.2))
    shape.box((0, 0.14, 0.31), (0.2, 0.14, 0.12), body).box((0, 0.216, 0.31), (0.17, 0.012, 0.1), kit.mat("#8FA4C8", glow=0.25))
    shape.box((0, 0.14, 0.255), (0.05, 0.06, 0.03), edge)
    for side in (-1, 1):
        shape.tube([(side * 0.06, 0.1, 0.02), (side * 0.2, 0.4, 0.0), (side * 0.2, 0.52, 0.03)], 0.012, black)
    shape.box((TALLY[0], TALLY[1] + 0.012 - 0.05, TALLY[2] + 0.07), (LAMP[0] + 0.02, 0.03, LAMP[2] + 0.02), black)
    return shape.obj("tally_camera")


class Camera:
    """foot: where it stands. high: of the head's pivot. target: what it films."""

    def __init__(self, foot, high, target):
        foot = Vector(foot)
        _pedestal(Build(), high).obj("tally_pedestal", foot)
        pivot, way = foot + Vector((0, 0, high)), Vector(target) - foot - Vector((0, 0, high))
        turn = way.to_track_quat("-Y", "Z")
        head = _head()
        head.rotation_mode, head.rotation_quaternion, head.location = "QUATERNION", turn, pivot
        self._red = kit.mat("#FF1E24", glow=DARK, key="tally")
        lamp = Build().box((0, 0, 0), LAMP, self._red).obj("tally_lamp", Vector(TALLY) + Vector((0, -0.056, 0.07)))
        lamp.parent = head
        self.spot = pivot + turn @ (Vector(TALLY) + Vector((0, -0.07, 0.07)))
        self._light = kit.lamp("POINT", (self.spot, target), (0, "#FF1E24", 0.05))
        self._light.data.diffuse_factor, self._light.data.use_shadow = 0.05, False   # a glint in the gold, not a flood; no shadow, no speckle

    def show(self, on):
        """on: the tally, 0 to 1."""
        kit.glow_level(self._red, DARK + (LIT - DARK) * on)
        self._light.data.energy = 9.0 * on
