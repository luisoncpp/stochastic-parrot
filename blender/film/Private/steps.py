"""Legs that walk: replaces a standing person's stiff legs by thighs, shins and shoes whose feet stay where they were put.

Pure: the feet depend only on how far he has walked.
"""

import math

import bmesh
from mathutils import Matrix, Vector

from . import finish, human, kit
from .build import Build
from .clock import seg
from .people import SIDES

THIGH, SHIN, HIP, ANKLE = 0.4, 0.385, 0.85, 0.085 # metres, for somebody 1.75 m tall
HEM = 0.78                                          # the jacket's
FIRST, STRIDE = 0.34, 0.56                          # where the first step lands, and how much farther each next one does


def _stripped(body):
    """The standing body without its legs: nothing that is left goes below the jacket's hem."""
    body.data = body.data.copy()
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    bmesh.ops.delete(mesh, geom=[f for f in mesh.faces if min(v.co.z for v in f.verts) < HEM - 0.005], context="FACES")
    mesh.to_mesh(body.data)
    mesh.free()


def _shoe():
    rows = []
    for u in (s / 10 for s in range(11)):
        wide, tall = 0.052 * min(1, 0.72 + u) * (1 - max(u - 0.75, 0) ** 2 * 9), 0.085 - 0.045 * min(u * 1.4, 1) ** 1.5
        angles = [2 * math.pi * k / 16 for k in range(16)]
        rows.append([(wide * math.cos(a), 0.065 - 0.27 * u, tall * (0.5 + 0.5 * math.sin(a)) - ANKLE) for a in angles])
    return Build().shut(rows, (kit.mat("#2A1C15", rough=0.3), True)).obj("leg_shoe")


def foot(side, walked):
    """(how far along the way a foot is, how high it is lifted, how much it rolls). Side 0 steps first, then they take turns."""
    here = 0.0
    for count in range(8):
        mark = FIRST + STRIDE * (2 * count + side)
        leaves = 0.0 if mark == FIRST else max(mark - 1.4 * STRIDE, 0.26)
        share = seg(walked, leaves, 0.2 if mark == FIRST else mark - 0.5 * STRIDE)
        if share < 1:
            up = math.sin(math.pi * share)
            return here + (mark - here) * share, 0.07 * up ** 2, 0.45 * up ** 2 * (1 - share)
        here = mark
    return here, 0.0, 0.0


def _part(thing, size):
    thing.rotation_mode, thing.scale = "QUATERNION", [size] * 3
    return thing


class Legs:
    def __init__(self, person):
        self._person, look = person, person.style
        _stripped(person.body)
        cloth, self._legs = finish.cloth(look.trousers), []
        for _ in SIDES:
            thigh = Build().tube([(0, 0, 0.0), (0, 0, -THIGH)], [0.1, 0.078], cloth, round=True, sides=24).obj("leg_thigh")
            shin = Build().tube([(0, 0, 0.0), (0, 0, -SHIN)], [0.078, 0.064], cloth, round=True, sides=24).obj("leg_shin")
            self._legs.append([_part(thing, look.height) for thing in (thigh, shin, _shoe())])
        Build().ball((0, 0.01, HIP), (0.17, 0.115, 0.1), cloth).obj("leg_hips").parent = person.root

    def walk(self, start, way, walked):
        """Puts the feet on the floor, and the body over them as low as they need. start: the floor under him before he walked."""
        size, turn = self._person.style.height, Matrix.Rotation(math.atan2(way.x, -way.y), 3, "Z")
        steps = [foot(side, walked) for side in (0, 1)]
        ankles = [start + way * ahead + turn @ Vector((out * 0.1, 0, ANKLE + lift)) * size for out, (ahead, lift, _) in zip(SIDES, steps)]
        hips = [start + way * walked + turn @ Vector((out * 0.09, 0, HIP)) * size for out in SIDES]
        sink = Vector((0, 0, max(_short(hip, ankle, size) for hip, ankle in zip(hips, ankles))))
        self._person.root.location = start + way * walked - sink
        for (thigh, shin, shoe), hip, ankle, (_, _, roll) in zip(self._legs, hips, ankles, steps):
            hip = hip - sink
            knee = _knee(hip, ankle, (way, size))
            thigh.location, thigh.rotation_quaternion = hip, human.hang(knee - hip)
            shin.location, shin.rotation_quaternion = knee, human.hang(ankle - knee)
            shoe.location, shoe.rotation_quaternion = ankle, (turn @ Matrix.Rotation(roll, 3, "X")).to_quaternion()


def _short(hip, ankle, size):
    """How much a hip must come down for its leg to reach."""
    flat = math.hypot(hip.x - ankle.x, hip.y - ankle.y)
    return max(hip.z - ankle.z - math.sqrt(max((0.99 * (THIGH + SHIN) * size) ** 2 - flat ** 2, 0.0)), 0.0)


def _knee(hip, ankle, how):
    """how: (the way he walks, his size)."""
    (way, size), reach = how, ankle - hip
    far = min(reach.length, 0.999 * (THIGH + SHIN) * size)
    along = ((THIGH * size) ** 2 - (SHIN * size) ** 2 + far ** 2) / (2 * far)
    ahead = reach.normalized()
    out = (way - ahead * way.dot(ahead)).normalized()
    return hip + ahead * along + out * math.sqrt(max((THIGH * size) ** 2 - along ** 2, 0.0))
