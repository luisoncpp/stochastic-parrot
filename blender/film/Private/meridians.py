"""K2's globe whose meridians become the cage's bars: one planar curve, turned round the pit's axis to every bar's azimuth.

z is the world's; `out` is the distance from the axis. Numbers first (no Blender needed), the object last.
"""

import math

import numpy as np

AXIS, DEEP = (0.0, -3.2), -1.8            # the pit's axis and floor
GLOBE, MIDDLE = 0.95, 0.0                 # the planet's radius, and how high its middle is
WIDE, TALL, SPRING = 1.2, 3.4, 0.7        # the cage (A3's shape): radius, height, where its dome starts
THIN, THICK = 0.0022, 0.024               # a meridian's radius on the planet, a bar's
COUNT, POINTS, SIDES = 24, 64, 12


def circle(radius, n=POINTS):
    """A meridian, pole to pole, from below: (out, z)."""
    a = np.linspace(-0.4999 * math.pi, 0.4999 * math.pi, n)
    return np.column_stack([radius * np.cos(a), MIDDLE + radius * np.sin(a)])


def bar(n=POINTS):
    """A bar of the cage, from its foot to the top of the dome: (out, z)."""
    a = np.linspace(0, 0.4999 * math.pi, 90)
    dome = np.column_stack([WIDE * np.cos(a), DEEP + TALL * (SPRING + (1 - SPRING) * np.sin(a))])
    whole = np.vstack([[(WIDE, DEEP)], dome])
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(whole, axis=0), axis=1))])
    want = np.linspace(0, along[-1], n)
    return np.column_stack([np.interp(want, along, whole[:, k]) for k in (0, 1)])


def curve(stand, straight):
    """The meridian's line. stand: 0 on the ground, 1 at the cage's radius. straight: 0 a circle, 1 the bar."""
    round_ = circle(GLOBE + (WIDE - GLOBE) * stand)
    return round_ + (bar() - round_) * straight


def thickness(stand):
    return THIN + (THICK - THIN) * stand


def azimuths(count=COUNT):
    """Degrees, none of them dead ahead of the lens at -90: two bars stand either side of it."""
    return -90 + 360 * (np.arange(count) + 0.5) / count


def tube(line, radius):
    """The points of a round tube along a line in the plane (out, z), ring by ring. Its frame can't twist: the line is flat."""
    way = np.gradient(line, axis=0)
    way /= np.linalg.norm(way, axis=1)[:, None]
    side = np.column_stack([way[:, 1], -way[:, 0]])
    a = np.arange(SIDES) * 2 * math.pi / SIDES
    flat = line[:, None, :] + radius * np.cos(a)[None, :, None] * side[:, None, :]
    deep = np.broadcast_to(radius * np.sin(a), flat.shape[:2])
    return np.stack([flat[:, :, 0], deep, flat[:, :, 1]], axis=2).reshape(-1, 3)


class Meridians:
    """Every meridian is the same mesh, turned: they can't disagree."""

    def __init__(self, material):
        from .build import Build  # Blender from here on
        from . import kit
        rows = tube(curve(0, 0), THIN).reshape(POINTS, SIDES, 3)
        self._mesh = Build().shut([[tuple(p) for p in row] for row in rows], (material, True)).mesh("meridian")
        self.things = []
        for degrees in azimuths():
            thing = kit.add(self._mesh, (*AXIS, 0))
            thing.rotation_euler = (0, 0, math.radians(degrees))
            self.things.append(thing)

    def show(self, stand, straight):
        points = tube(curve(stand, straight), thickness(stand))
        extra = len(self._mesh.vertices) - len(points)     # the two caps have their own points
        points = np.vstack([points, points[:SIDES], points[-SIDES:]][:3 if extra else 1])
        self._mesh.vertices.foreach_set("co", points.ravel())
        self._mesh.update()
