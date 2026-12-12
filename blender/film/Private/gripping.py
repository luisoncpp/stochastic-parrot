"""A hand round a bar: K3's. Each finger bends at each knuckle until it lies on the bar, so no finger is ever inside it. The index can lift.

In the hand's own space (fingers along -Y, palm down, thumb toward +X) the bar runs along X. Sizes are the hand's, before its owner's height.
"""

import math

from mathutils import Vector

from . import finish, kit, people
from .build import Build

FINGERS = ((0.029, -0.083, 0.033), (0.0095, -0.088, 0.037), (-0.0105, -0.085, 0.034), (-0.029, -0.076, 0.026))   # x, y of the root, bone
RADII = (0.0122, 0.0114, 0.0104, 0.0088)        # of a finger at its knuckles
SHARES, SKIN = (1.0, 0.75, 0.6), 0.0004         # of the bone; between the skin and the bar
BAR_Y, PALM = -0.066, 0.0185                    # where the bar crosses the palm; how thick the palm is there
STEPS = 16                                      # the heights of the index there is a mesh for
LIFTED = (0.15, 0.42, 0.55)                     # share of each knuckle's bend that is left when it is all up


def axis(radius):
    """Where the bar's middle line crosses the hand: (0, y, z)."""
    return Vector((0.0, BAR_Y, -PALM - radius))


def _off(a, b, middle):
    """How far the segment a-b passes from the bar's middle line."""
    a, b, c = (Vector((p.y, p.z)) for p in (a, b, middle))
    way = b - a
    share = min(max((c - a).dot(way) / way.length_squared, 0.0), 1.0)
    return (a + way * share - c).length


def _along(spot, angle, look):
    (bone, lean) = look
    return spot + Vector((lean, -math.cos(angle), -math.sin(angle))).normalized() * bone


def _bends(finger, radius):
    """What each knuckle bends by when the finger closes on the bar."""
    x, y, bone = finger
    spot, angle, middle, found = Vector((x, y, 0.0)), 0.0, axis(radius), []
    for k, share in enumerate(SHARES):
        need, bend = radius + RADII[k + 1] + SKIN, 0.0
        while bend < 1.7 and _off(spot, _along(spot, angle + bend + 0.01, (bone * share, -x * 0.35)), middle) > need:
            bend += 0.01
        angle += bend
        found.append(bend)
        spot = _along(spot, angle, (bone * share, -x * 0.35))
    return found


def joints(k, radius, lift=0.0):
    """The knuckles and the tip of finger k (0: the index). lift: 0 on the bar, 1 up."""
    x, y, bone = FINGERS[k]
    spots, angle = [Vector((x, y, 0.0))], 0.0
    for bend, share, left in zip(_bends(FINGERS[k], radius), SHARES, LIFTED):
        angle += bend * (1 - lift * (1 - left))
        spots.append(_along(spots[-1], angle, (bone * share, -x * 0.35)))
    return spots


def _rounded(spots, radius):
    """(points, radii) of a finger with round knuckles, pushed out of the bar where rounding went in."""
    points, radii, middle = [spots[0]], [RADII[0]], axis(radius)
    for k in range(1, 4):
        for share in ((0.25, 0.5, 0.78, 1.0) if k == 3 else (0.25, 0.5, 0.78)):
            points.append(spots[k - 1].lerp(spots[k], share))
            radii.append(RADII[k - 1] + (RADII[k] - RADII[k - 1]) * share)
    for p, r in zip(points, radii):
        out = Vector((0, p.y - middle.y, p.z - middle.z))
        if out.length < radius + r + SKIN:
            p += out.normalized() * (radius + r + SKIN - out.length)
    return points, radii


def _thumb(radius):
    """Behind the bar: it lies along it, toward +X."""
    start, middle, tip, bar = Vector((0.02, -0.014, -0.004)), Vector((0.047, -0.037, -0.006)), Vector((0.079, -0.05, 0.0)), axis(radius)
    way = Vector((0, 0.45, 1.0)).normalized()
    tip.yz = (bar + way * (radius + 0.0105 + SKIN)).yz
    return [start, middle, tip], [0.0175, 0.0142, 0.0105]


def _palm(shape, flesh):
    rows = []
    for k in range(13):
        u = k / 12
        wide, tall = 0.026 + 0.017 * math.sin(math.pi / 2 * min(u * 1.5, 1)) - 0.004 * u, 0.02 - 0.005 * u + 0.0035 * math.sin(math.pi * u)
        if k in (0, 12):
            wide, tall = wide * 0.8, tall * 0.6
        ring = [(math.cos(a), math.sin(a)) for a in (2 * math.pi * i / 20 for i in range(20))]
        rows.append([(wide * math.copysign(abs(c) ** 0.8, c), 0.012 - 0.096 * u, tall * math.copysign(abs(n) ** 0.8, n)) for c, n in ring])
    shape.shut(rows, (flesh, True))


def _nail(shape, spots, look):
    """A plate on the back of the last bone."""
    lost, end = spots[-2], spots[-1]
    way = (end - lost).normalized()
    side = Vector((1, 0, 0))
    back = way.cross(side) if way.cross(side).dot(spots[-1] - axis(look[1])) > 0 else side.cross(way)
    middle = end + way * 0.001 + back * 0.0072
    rows = []
    for u in (-1.0, -0.5, 0.0, 0.5, 1.0):
        half = 0.0058 * (1 - 0.18 * u * u)
        rows.append([middle + way * 0.006 * u + side * half * v - back * (0.0024 * v * v + 0.0012 * u * u - 0.0006) for v in (-1, -0.5, 0, 0.5, 1)])
    shape.sheet(rows, (look[0], True))


def _draw(look, radius, lift):
    shape, flesh = Build(), finish.skin(look.skin)
    _palm(shape, flesh)
    for k in range(4):
        spots = joints(k, radius, lift if k == 0 else 0.0)
        points, radii = _rounded(spots, radius)
        shape.tube(points, radii, flesh, round=True, sides=20)
        shape.ball(spots[0] + Vector((0, 0.002, 0.001)), (0.0122, 0.015, 0.0135), flesh)
        _nail(shape, spots, (kit.mat("#EBC2AC", rough=0.3), radius))
    points, radii = _thumb(radius)
    shape.tube(points, radii, flesh, round=True, sides=20)
    return shape


class Grip:
    """A hand of a person round a bar. hold() puts it there; lift() raises the index."""

    def __init__(self, person, side, radius):
        """radius: of the bar, in the world."""
        self._person, self._side, self.radius = person, side, radius / person.style.height
        self._meshes = [self._mesh(k / (STEPS - 1)) for k in range(STEPS)]

    def _mesh(self, lift):
        mesh = _draw(self._person.style, self.radius, lift).mesh("hand_grip")
        if people.SIDES[self._side] > 0:
            for vertex in mesh.vertices:
                vertex.co.x *= -1
            mesh.flip_normals()
        return mesh

    def hold(self, spot, **how):
        """spot: on the bar's middle line. how: way, palm, pole, as Person.reach(). The bar must run along the hand's X."""
        self._person.bring(self._side, spot, axis(self.radius), **how, hand="grip")
        return self.lift(0.0)

    def lift(self, share):
        self._person.hands[self._side].data = self._meshes[round(min(max(share, 0.0), 1.0) * (STEPS - 1))]
        return self
