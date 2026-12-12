"""A drawn bird in Blender: one cloud of drones for each colour of lamp."""

import bpy
import numpy as np
from mathutils import Matrix

from ... import kit, swarm
from ...build import Build

# colour, how bright, how big its lamp is for a drone 1 metre wide
TONES = {"wing": ("#4F7DFF", 2.6, 0.17), "covert": ("#8A62FF", 2.0, 0.15), "body": ("#3F57D8", 1.2, 0.14), "head": ("#35B8F0", 2.2, 0.16), "crest": ("#4FD8FF", 3.0, 0.18),
         "gold": ("#FFC24A", 3.4, 0.19), "beak": ("#FFA63A", 3.4, 0.2), "low": ("#C06A1E", 2.2, 0.17), "eye": ("#FFF0C8", 8.0, 0.24)}


def _model(tone):
    """The swarm's drone with a lamp under it, seen from any side."""
    code, glow, size = TONES[tone]
    mesh = bpy.data.meshes.get(f"flock_{tone}")
    if mesh:
        return mesh, kit.mat(code, glow=glow, key=f"flock_{tone}")
    lamp = kit.mat(code, glow=glow, key=f"flock_{tone}")
    shape = Build().copy(swarm.drone_mesh(lit=False))
    shape.ball((0, 0, -0.06), (size, size, size), lamp, sides=6)
    return shape.mesh(f"flock_{tone}"), lamp


def cloud_of(name, count, look):
    """A cloud of drones. look: (tone, metres wide). Returns (cloud, its lamp's material)."""
    (tone, size), cloud = look, swarm.Cloud(name, count, 1.0)
    cloud.model.data, lamp = _model(tone)
    cloud.model.scale = [size] * 3
    cloud.model.visible_shadow = False      # one that passed a lamp put him in the dark for a frame
    return cloud, lamp


class Flock:
    def __init__(self, likeness, size):
        """size: of a drone, metres."""
        self._likeness, tones = likeness, np.array(likeness.tones)
        self._parts = [(tone, np.flatnonzero(tones == tone)) for tone in TONES if (tones == tone).any()]
        self._clouds = {tone: cloud_of(f"flock_{tone}_dark", len(rows), (tone, size)) for tone, rows in self._parts}

    def show(self, points, power=1.0):
        """points: where the drones are, in the world, in the likeness's order. power: of their lamps."""
        for tone, rows in self._parts:
            cloud, lamp = self._clouds[tone]
            cloud.move(points[rows])
            kit.glow_level(lamp, TONES[tone][1] * power)


def placed(points, feet, look):
    """From the model's metres to the world. look: (metres per model metre, yaw, roll)."""
    scale, yaw, roll = look
    turn = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(roll, 3, "Y")
    return np.asarray(points) * scale @ np.array(turn).T + np.array(feet)
