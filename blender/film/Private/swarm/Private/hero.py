"""The drone with the eye: F4's, with a camera under its nose whose shutter opens as a slit."""

import math

import numpy as np

from ... import kit, rooftops
from ...build import Build

EYE, RADIUS = (0.0, -0.335, -0.02), 0.07     # its lens, for a drone 1 metre wide
ROWS, COLUMNS = 25, 7


def _housing():
    dark, steel, (x, y, z) = kit.mat("#171922", rough=0.3), kit.mat("#4A4E5C", rough=0.25, metal=0.9), EYE
    shape = Build().tube([(x, y + 0.17, z + 0.02), (x, y + 0.05, z)], [0.05, 0.085], dark, sides=40)
    shape.tube([(x, y + 0.05, z), (x, y - 0.02, z)], 0.1, dark, sides=48)
    for radius, ahead in ((0.088, 0.024), (0.076, 0.03)):
        ring = [(x + radius * math.cos(a), y - ahead, z + radius * math.sin(a)) for a in (2 * math.pi * k / 48 for k in range(49))]
        shape.tube(ring, 0.009, steel, sides=12)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        shape.ball((x + 0.094 * math.cos(a), y - 0.021, z + 0.094 * math.sin(a)), (0.006, 0.004, 0.006), steel, sides=10)
    return shape.mesh("hero_housing")


def _bulge(x, z):
    return 0.034 * (1 - min((x * x + z * z) / RADIUS ** 2, 1.0))


class Hero:
    """show(): where it is and how far the eye is open."""

    def __init__(self, spot, size):
        """spot: the ground under its skids."""
        red = rooftops._lamp("hero_red")
        self.drone = rooftops.Drone((spot, size, 0.0), (rooftops._body(), rooftops._blades(), red))
        self.size, self.red = size, red.materials[0]
        self.body = self.drone.body
        kit.add(_housing()).parent = self.body
        self.light = kit.mat("#FFB25E", glow=3.0, key="hero_eye")
        x, y, z = EYE
        iris = Build().tube([(x, y - 0.012, z), (x, y - 0.016, z)], RADIUS, self.light, sides=48)
        iris.obj("hero_iris").parent = self.body
        self._lids = [self._lid(side) for side in (-1, 1)]
        self.open(0.0)

    def _lid(self, side):
        face = kit.mat("#23262F", rough=0.32, metal=0.7)
        thing = Build().sheet([[(0, 0, 0)] * COLUMNS] * ROWS, (face, True)).obj("hero_lid")
        thing.parent = self.body
        return thing, side

    def open(self, amount):
        """amount: 0 shut, 1 a wide open slit."""
        x, y, z = EYE
        for thing, side in self._lids:
            points = []
            for r in range(ROWS):
                up = RADIUS * (1 - 2 * r / (ROWS - 1)) * 0.999
                half = math.sqrt(RADIUS ** 2 - up ** 2)
                slit = amount * 0.62 * half * math.sqrt(max(1 - (up / RADIUS) ** 2, 0))
                for c in range(COLUMNS):
                    out = slit + (half - slit) * c / (COLUMNS - 1)
                    points.append((x + side * out, y - 0.018 - _bulge(out, up), z + up))
            thing.data.vertices.foreach_set("co", np.asarray(points, dtype=np.float32).ravel())
            thing.data.update()

    def place(self, spot, how):
        """spot: its middle. how: (pitch, roll, turns of the rotors in radians)."""
        pitch, roll, turned = how
        self.drone.wake(turned, 0.0)
        self.body.location, self.body.rotation_euler = spot, (pitch, roll, 0)

    def eye(self, spot):
        """Where its lens is when its middle is at `spot`."""
        return tuple(s + e * self.size for s, e in zip(spot, EYE))
