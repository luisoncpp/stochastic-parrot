"""H1: a drone parked on the desk in front of every seat of the hall, where the experts' clipboards used to be. Each has an eye that can open."""

import math

import bpy

from . import kit, room, rooftops
from .build import Build

SIZE, APART = 0.5, 0.95        # of a drone, metres; between neighbours
RANKS = 4                      # groups of rows that open their eyes together, the nearest to the stage first
EYE = (0.0, -0.27, -0.03)      # the middle of its eye, for a drone 1 metre wide


def places():
    """(row, spot on the desk, yaw) of each drone."""
    for row in range(room.ROWS):
        step = math.degrees(APART / abs(room.desk_spot(row, 270)[1]))
        count = int(150 / step)
        for k in range(count):
            degrees = 270 + (k - (count - 1) / 2) * step
            spot = room.desk_spot(row, degrees, 0.24)
            yield row, spot, room.facing(spot)


def _housing():
    dark, steel, (x, y, z) = kit.mat("#171922", rough=0.3), kit.mat("#4A4E5C", rough=0.25, metal=0.9), EYE
    shape = Build().tube([(x, y + 0.2, z + 0.02), (x, y + 0.02, z)], [0.07, 0.13], dark, sides=28)
    ring = [(x + 0.124 * math.cos(a), y, z + 0.124 * math.sin(a)) for a in (2 * math.pi * k / 32 for k in range(33))]
    return shape.tube(ring, 0.012, steel, sides=8).mesh("parked_housing")


class Parked:
    def __init__(self):
        for litter in [o for o in bpy.data.objects if o.name.startswith("desk_litter")]:
            bpy.data.objects.remove(litter)
        self.lights = [kit.mat("#FFB25E", glow=0.0, key=f"parked_eye_{k}") for k in range(RANKS)]
        self.red = kit.mat("#FF2A34", glow=4.0, key="parked_red")
        slits = [Build().ball((0, 0, 0), (0.075, 0.014, 0.115), light, sides=20).mesh("parked_slit") for light in self.lights]
        body, blades, housing, self.eyes = rooftops._body(), rooftops._blades(), _housing(), []
        lamp = Build().ball((0, -0.12, 0.1), (0.03, 0.03, 0.026), self.red, sides=10).mesh("parked_lamp")
        for row, (x, y, z), yaw in places():
            root = kit.add(body, (x, y, z + rooftops.LEGS * SIZE))
            root.name, root.rotation_euler, root.scale = "parked", (0, 0, yaw), [SIZE] * 3
            parts = [kit.add(housing), kit.add(lamp), *(kit.add(blades, (dx, dy, 0.125)) for dx in (-0.34, 0.34) for dy in (-0.34, 0.34))]
            eye = kit.add(slits[row * RANKS // room.ROWS], EYE)
            for part in (*parts, eye):
                part.parent = root
            self.eyes.append((row * RANKS // room.ROWS, eye))

    def show(self, opened, power):
        """opened: how far each rank's eyes are open. power: of all their lamps."""
        kit.glow_level(self.red, 4.0 * power)
        for light, wide in zip(self.lights, opened):
            kit.glow_level(light, 3.0 * wide * power)
        for rank, eye in self.eyes:
            eye.scale = (max(opened[rank], 0.02), 1, 1)
