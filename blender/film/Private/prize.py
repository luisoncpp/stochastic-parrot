"""The medal as a thing of its own, once it leaves his neck: the ribbon his beak cuts, and the disc that falls and rolls."""

import math

import numpy as np
import stochastic
from mathutils import Matrix, Quaternion, Vector

from .build import Build
from .clock import lin, seg

RADIUS, THICK = 0.115 * stochastic.SCALE, 0.0032  # of the disc, as worn
HALF = 0.04 * stochastic.SCALE                    # half the ribbon's width
CUT = 0.7                                         # share of the ribbon's left half, from the nape, where the beak cuts it
NODES, SAMPLES = 150, 60
SLACK = 0.06                                      # seconds before the cut end lets go, so the disc is clear of it
G = 9.81
PROFILE = ((0.0004, -0.82), (0.5, -0.8), (0.66, -0.62), (0.7, -0.42), (0.86, -0.42), (0.9, -0.8), (0.97, -0.8), (1.0, -0.4))


def _relief(shape, side, material):
    """Beads round the rim, laurel round a 1."""
    for k in range(44):
        a = 2 * math.pi * k / 44
        shape.ball((0.78 * RADIUS * math.cos(a), side * 0.42 * THICK, 0.78 * RADIUS * math.sin(a)), (0.0011, 0.0011, 0.0011), material, sides=8)
    for k, half in ((k, half) for k in range(7) for half in (-1, 1)):
        a = -math.pi / 2 + half * (0.28 + 0.36 * k)
        leaf = Matrix.Rotation(-a - half * 1.1, 3, "Y")
        spot = Vector((0.47 * RADIUS * math.cos(a), side * 0.82 * THICK, 0.47 * RADIUS * math.sin(a)))
        tips = [spot + leaf @ Vector((x * RADIUS, side * d * THICK, z * RADIUS))
                for x, d, z in ((-0.11, 0, 0), (0, 0.3, 0.045), (0.11, 0, 0), (0, 0.3, -0.045), (0, 0.42, 0))]
        for i in range(4):
            shape.poly([tips[i], tips[(i + 1) % 4], tips[4]], material)
    one = [(x * RADIUS, side * 0.88 * THICK, z * RADIUS) for x, z in ((side * 0.08, 0.12), (0, 0.2), (0, -0.2))]
    shape.tube(one, 0.0016, material, sides=8)


def disc(material):
    """Faces -Y and +Y, with its ring folded flat. Centred on the origin."""
    shape = Build()
    rows = [[(r * RADIUS * math.cos(a), y * THICK, r * RADIUS * math.sin(a)) for a in (2 * math.pi * k / 72 for k in range(72))]
            for r, y in (*PROFILE, *((r, -y) for r, y in reversed(PROFILE)))]
    shape.grid(rows, (material, True))
    for side in (-1, 1):
        _relief(shape, side, material)
    loop = [(0.0042 * math.cos(a), -THICK - 0.0012, 0.83 * RADIUS + 0.0042 * math.sin(a)) for a in (2 * math.pi * k / 24 for k in range(25))]
    return shape.tube(loop, 0.0011, material, sides=8).obj("prize_medal")


class Ribbon:
    """A strip cut on his left breast. Its longer end pulls it round the neck; it falls off, and lies down on the floor."""

    def __init__(self, pose, root, when):
        """pose and root: his, until it is gone. when: (the snip, the floor under it, the way it leaves him)."""
        self._snip, self._floor, self._way = when
        halves = [stochastic.ribbon_spot(pose, k / (SAMPLES - 1)) for k in range(SAMPLES)]
        left = [(Vector(p), Vector(o)) for p, o in halves]
        right = [(Vector((-p.x, p.y, p.z)), Vector((-o.x, o.y, o.z))) for p, o in left]
        start, turn = round(CUT * (SAMPLES - 1)), root.to_3x3().normalized()
        run = left[start::-1] + right[1:] + left[SAMPLES - 2:start - 1:-1]
        self._points, self._outs = np.array([root @ p for p, _ in run]), np.array([turn @ o for _, o in run])
        self._along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self._points, axis=0), axis=1))])
        self.length, self._bottom = float(self._along[-1]), float(self._along[start + SAMPLES - 1])
        self._at = [float(s) for s in np.linspace(0, self.length, NODES)]
        self._low = self._path(self._points, self._bottom)

    def _path(self, values, q):
        return Vector([float(np.interp(q, self._along, axis)) for axis in values.T])

    def cut_spot(self):
        return Vector(self._points[0])

    def medal_spot(self):
        """Where the ring hangs, and the way the disc faces there."""
        return self._low, self._path(self._outs, self._bottom)

    def build(self, material):
        self.thing = Build().sheet([[(0, 0, 0)] * 2 for _ in range(NODES)], (material, True)).obj("prize_ribbon")
        return self

    def _hung(self, q, age):
        """A point of the strip past its lowest place: it hangs, and drifts clear of what he stands on."""
        below = q - self._bottom
        sway = 0.012 * math.sin(below * 22 + age * 9) * min(below * 6, 1)
        return self._low + self._way * (min(below, 0.3) * 0.5 * min(age / 0.2, 1)) + self._way.cross(Vector((0, 0, 1))) * sway + Vector((0, 0, -below))

    def _lying(self, s):
        """Where a point of the strip comes to rest, in loose folds."""
        x, across = s / self.length - 0.5, self._way.cross(Vector((0, 0, 1)))
        spot = self._low + self._way * (0.2 + 0.05 * math.sin(9 * x)) + across * (0.16 * x + 0.035 * math.sin(15 * x))
        return Vector((spot.x, spot.y, self._floor + 0.002 + 0.014 * max(math.sin(15 * x + 0.6), 0)))

    def _parting(self, s, age):
        """The two cut ends spring apart on the snip: one back up over the shoulder, the other out and down."""
        apart = seg(age, 0.0, 0.07)
        upper, lower = math.exp(-(s / 0.03) ** 2), math.exp(-((self.length - s) / 0.04) ** 2)
        side = self._way.cross(Vector((0, 0, 1)))
        return (Vector((0, 0, 0.022)) + self._way * 0.018 - side * 0.02) * upper * apart + (self._way * 0.035 + side * 0.012 - Vector((0, 0, 0.03))) * lower * apart

    def _node(self, s, when):
        """(place, the way it faces) of one point of the strip. when: (age since the snip, metres slid, how loose the tail is)."""
        age, gone, loose = when
        q = s + gone
        spot, out = (self._path(values, min(q, self.length)) for values in (self._points, self._outs))
        if q > self._bottom:
            spot = spot.lerp(self._hung(q, age), loose)
            out = out.lerp(self._way, loose)
        spot = spot + self._parting(s, age)
        rest = 1 - lin(spot.z, self._floor, self._floor + 0.22)
        if age > 0.3 and rest > 0:
            spot, out = spot.lerp(self._lying(s), rest * rest * (3 - 2 * rest)), out.lerp(Vector((0, 0, 1)), rest)
        return spot, out

    def show(self, t, beak=None):
        """beak: where its tip holds the cut edge, if it does."""
        age = max(t - self._snip, 0)
        when = (age, 3.0 * max(age - SLACK, 0) ** 2, seg(age, SLACK, SLACK + 0.3))
        nodes = [self._node(s, when) for s in self._at]
        if beak is not None:
            pull = Vector(beak) - self.cut_spot()
            nodes = [(spot + pull * math.exp(-(min(s, self.length - s) / 0.022) ** 2), out) for s, (spot, out) in zip(self._at, nodes)]
        self._lay(np.array([spot for spot, _ in nodes]), np.array([out for _, out in nodes]))

    def _lay(self, spots, outs):
        sides = np.cross(outs, np.gradient(spots, axis=0))
        sides /= np.maximum(np.linalg.norm(sides, axis=1, keepdims=True), 1e-9)
        corners = np.empty((NODES * 2, 3))
        corners[0::2], corners[1::2] = spots - sides * HALF, spots + sides * HALF
        self.thing.data.vertices.foreach_set("co", corners.ravel())
        self.thing.data.update()


class Roll:
    """The disc's way: it hangs, falls, rings on the floor, bounces twice, and rolls off along a curve."""

    def __init__(self, hung, when, way):
        """hung: (its centre, the way it faces). when: (the snip, the beat it hits on).

        way: floor points (where it hits, a corner, where it leaves to) and its speed.
        """
        (self._start, self._facing), (self._snip, self.hit) = hung, when
        self._curve, self._speed = way[:3], way[3]
        self._hops = ((self.hit, 0.3), (self.hit + 0.3, 0.12))
        self._rolling = self.hit + 0.42

    def _height(self, t):
        if t < self.hit:
            return self._start.z + (RADIUS - self._start.z) * lin(t, self._snip, self.hit) ** 2
        for begin, length in self._hops:
            if begin <= t < begin + length:
                return RADIUS + G / 2 * (t - begin) * (length - t + begin)
        return RADIUS

    def _ground(self, t):
        """Where it is along the floor, and how far it has rolled."""
        a, b, c = self._curve
        if t < self.hit:
            return Vector((*self._start.xy, 0)).lerp(a, 1 - (1 - lin(t, self._snip, self.hit)) ** 2), 0.0
        gone = self._speed * (0.35 * (min(t, self._rolling) - self.hit) + max(t - self._rolling, 0))
        u = gone / ((b - a).length + (c - b).length)
        return a * (1 - u) ** 2 + b * 2 * u * (1 - u) + c * u * u, gone

    def show(self, t, thing):
        spot, gone = self._ground(t)
        ahead = (self._ground(t + 0.02)[0] - spot if t > self.hit else self._curve[1] - self._curve[0]).normalized()
        turned = seg(t, self._snip + 0.05, self.hit - 0.05)
        yaw, goal = math.atan2(self._facing.x, -self._facing.y), math.atan2(ahead.y, ahead.x)
        yaw += ((goal - yaw + math.pi / 2) % math.pi - math.pi / 2) * turned  # either face will do
        lean = 0.3 * seg(t, self.hit, self.hit + 0.1) * (1 - 0.65 * seg(t, self.hit + 0.2, self._rolling + 0.3))
        tipped = math.asin(min(max(-self._facing.z, -1), 1)) * (1 - turned)
        spin = 2.2 * turned + gone / RADIUS * (1 if math.cos(goal - yaw) > 0 else -1)
        thing.rotation_mode = "QUATERNION"
        thing.rotation_quaternion = Quaternion((0, 0, 1), yaw) @ Quaternion((1, 0, 0), tipped + lean) @ Quaternion((0, 1, 0), spin)
        sunk = RADIUS - RADIUS * math.cos(lean) - THICK * 0.4 * math.sin(lean)
        thing.location = (spot.x, spot.y, self._height(t) - sunk)
