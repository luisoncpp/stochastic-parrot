"""Torso: elliptical rings along a spine that bends with posture, and the contour feathers on it."""

from dataclasses import replace

import numpy as np

from . import vec
from .parts import Feather, Sweep

# (y, z) from the tail root to the base of the skull
HUNCHED = [(0.34, 0.40), (0.22, 0.50), (0.06, 0.63), (-0.08, 0.77), (-0.17, 0.89), (-0.22, 0.97)]
UPRIGHT = [(0.36, 0.34), (0.23, 0.43), (0.09, 0.68), (-0.03, 1.02), (-0.03, 1.30), (-0.05, 1.46)]
GIRTH = [(0.08, 0.07), (0.215, 0.2), (0.295, 0.28), (0.315, 0.29), (0.25, 0.235), (0.195, 0.195)]
# How far each spine point moves at full crouch
CROUCH = np.array([(0.0, -0.06), (0.02, -0.11), (0.03, -0.16), (-0.02, -0.2), (-0.1, -0.22), (-0.16, -0.23)])
# How far each spine point moves to sit
SIT = np.array([(0.0, -0.2), (0.0, -0.22), (0.0, -0.27), (0.02, -0.3), (0.06, -0.3), (0.08, -0.3)])
TILT = 0.15


class Body:
    def __init__(self, pose):
        spine = vec.mix(HUNCHED, UPRIGHT, pose.posture)
        girth = np.array(GIRTH) * [1, 1 + 0.035 * pose.breath]
        self._padded = vec.pad(np.hstack([spine + CROUCH * pose.crouch + SIT * pose.sit, girth]))
        self._stations = {}
        self._steps = [(u, *self.station(u)[:2]) for u in np.linspace(0, 1, 60)]
        self._shut = float(vec.ease(pose.fold))

    def station(self, u):
        """Centre, upward tangent and (side, front) radii."""
        if u not in self._stations:
            self._stations[u] = self._measure(u)
        return self._stations[u]

    def _measure(self, u):
        y, z, side, front = vec.catmull_padded(self._padded, u)
        a, b = vec.catmull_padded(self._padded, max(u - 0.01, 0)), vec.catmull_padded(self._padded, min(u + 0.01, 1))
        return np.array([0, y, z]), vec.unit([0, *(b - a)[:2]]), (side, front)

    def _surfaces(self, us, thetas):
        """surface() of many (u, theta) at once."""
        y, z, side, front = vec.catmull_padded(self._padded, us).T
        a = vec.catmull_padded(self._padded, np.maximum(us - 0.01, 0))
        b = vec.catmull_padded(self._padded, np.minimum(us + 0.01, 1))
        zero = np.zeros(len(us))
        tangents = vec.units(np.column_stack([zero, (b - a)[:, 0], (b - a)[:, 1]]))
        fronts = vec.crosses(np.broadcast_to(vec.X, tangents.shape), tangents)
        centres = np.column_stack([zero, y, z])
        return centres + (side * np.sin(thetas))[:, None] * vec.X + (front * np.cos(thetas))[:, None] * fronts

    def frames(self, us, thetas):
        """frame() of many (u, theta) at once: points, directions down the body, outward normals."""
        low, high = self._surfaces(np.maximum(us - 0.01, 0), thetas), self._surfaces(np.minimum(us + 0.01, 1), thetas)
        around = self._surfaces(us, thetas + 0.02) - self._surfaces(us, thetas - 0.02)
        downs = vec.units(low - high)
        return self._surfaces(us, thetas), downs, vec.units(vec.crosses(downs, around))

    def axes(self, u):
        """Columns: the bird's left, its front, and up the spine."""
        tangent = self.station(u)[1]
        return np.column_stack([vec.X, vec.cross(vec.X, tangent), tangent])

    def surface(self, u, theta):
        """Point on the torso. theta 0 is the breast, pi the back, pi/2 the bird's left."""
        centre, _, (side, front) = self.station(u)
        axes = self.axes(u)
        return centre + side * np.sin(theta) * axes[:, 0] + front * np.cos(theta) * axes[:, 1]

    def frame(self, u, theta):
        """Point, direction down the body, outward normal."""
        low, high = self.surface(max(u - 0.01, 0), theta), self.surface(min(u + 0.01, 1), theta)
        around = self.surface(u, theta + 0.02) - self.surface(u, theta - 0.02)
        down = vec.unit(low - high)
        return self.surface(u, theta), down, vec.unit(vec.cross(down, around))

    def nearest(self, point):
        """(u, theta, how far outside the torso) of a point."""
        u = min(self._steps, key=lambda step: abs((point - step[1]) @ step[2]))[0]
        centre, _, (side, front) = self.station(u)
        left, ahead = (point - centre) @ self.axes(u)[:, :2]
        theta = np.arctan2(left / side, ahead / front)
        reach = np.linalg.norm([side * np.sin(theta), front * np.cos(theta)])
        return u, theta, float(np.linalg.norm([left, ahead]) - reach)

    def _bends(self, spots, lengths, frame):
        """How far the torso turns along feathers that start at spots (us, thetas). frame: their (downs, outs)."""
        (us, thetas), (downs, outs) = spots, frame
        span = np.linalg.norm(self.station(1.0)[0] - self.station(0.0)[0])
        later = self.frames(np.maximum(us - lengths / span, 0.0), thetas)[1]
        return np.clip(np.arctan2((later * outs).sum(axis=1), (later * downs).sum(axis=1)), -0.8, 0.25)

    def solids(self):
        stations = [self.station(u) for u in np.linspace(0, 1, 40)]
        radii = np.array([s[2] for s in stations]) * 0.97
        return [Sweep("torso", "skin", np.array([s[0] for s in stations]), radii)]

    def _tone(self, theta, u):
        facing, u = np.cos(theta), u + vec.wobble((u, theta, 3), 0.035)
        if facing > 0.3:
            return "belly" if u < 0.42 else "breast" if u < 0.66 else "bib" if u < 0.86 else "ruff"
        return "head" if facing > -0.1 and u > 0.75 else "back"

    def _feathers(self, us, thetas):
        """The contour feathers rooted at many (u, theta), in order, and their frames (downs, outs)."""
        points, downs, outs = self.frames(us, thetas)
        lengths = np.interp(us, [0, 0.2, 0.4, 0.6, 1], [0.2, 0.24, 0.19, 0.17, 0.12])
        lengths = lengths * (1 + vec.wobble((us, thetas, 1), 0.09))
        sideways = vec.crosses(outs, downs) * vec.wobble((thetas, us, 2), 0.1)[:, None]
        alongs = vec.units(downs * np.cos(TILT) + outs * np.sin(TILT) + sideways)
        curls = self._bends((us, thetas), lengths, (downs, outs))
        made = [Feather("contour", self._tone(theta, u), point - out * 0.006, along, out, length, length * 0.52,
                        curl=float(curl), arch=0.2)
                for u, theta, point, along, out, length, curl in zip(us, thetas, points, alongs, outs, lengths, curls)]
        return made, (downs, outs)

    def _covers(self, us, degrees, looks):
        """Long feathers that lap over the shut wing. looks: (towards the wing, rise when shut, tone) of each."""
        thetas = np.radians(degrees)
        plains, (downs, outs) = self._feathers(us, thetas)
        sweeps, rises = (np.array([look[k] for look in looks])[:, None] for k in (0, 1))
        alongs = vec.units(downs + sweeps * vec.crosses(downs, outs) + (0.16 + 0.5 * rises * self._shut) * outs)
        lengths = 0.18 * (1 + vec.wobble((us, thetas, 4), 0.2))
        return [replace(plain, tone=look[2], along=along, root=plain.root + out * rise * self._shut, width=0.1,
                        length=length, curl=-0.55)
                for plain, look, along, out, rise, length in zip(plains, looks, alongs, outs, rises[:, 0], lengths)]

    def scapulars(self):
        """The left shoulder's cape over the wing root, and the feathers behind the wing that close its rear edge."""
        rear = [(u, degrees, (0.45, 0.05, "back")) for degrees in (134, 150) for u in np.linspace(0.46, 0.84, 8)]
        cape = [(u, degrees + 6 * (row % 2), (0.0, rise, "shoulder"))
                for row, (u, rise) in enumerate(((0.76, 0.055), (0.82, 0.055), (0.88, 0.045), (0.95, 0.02)))
                for degrees in range(62, 146, 11)]
        us, degrees, looks = zip(*rear, *cape)
        return self._covers(np.array(us, float), np.array(degrees, float), looks)

    def _collar(self):
        """Rooted under the skull, so no skin shows between the head's feathers and the body's."""
        thetas = np.concatenate([2 * np.pi * (np.arange(22) + row / 2) / 22 for row in (0, 1)])
        aboves = np.repeat((0.03, 0.075), 22)
        plains, (downs, outs) = self._feathers(np.full(len(thetas), 0.985), thetas)
        alongs = vec.units(downs + outs * 0.3)
        return [replace(plain, root=plain.root - down * above - out * 0.3 * above, along=along, length=0.15)
                for plain, down, out, above, along in zip(plains, downs, outs, aboves, alongs)]

    def feathers(self):
        us, thetas, u, row = [], [], 0.03, 0
        while u < 1.0:
            side = self.station(u)[2][0]
            count = max(int(2 * np.pi * side / 0.058), 8)
            ring = 2 * np.pi * (np.arange(count) + row % 2 / 2) / count
            us.append(u + 0.009 * np.sin(5 * ring + 2.3 * row))
            thetas.append(ring)
            u, row = u + 0.042, row + 1
        return self._collar() + self._feathers(np.concatenate(us), np.concatenate(thetas))[0]
