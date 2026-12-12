"""One drone, instanced on a cloud of points."""

import math

import bpy
import numpy as np

from ... import kit
from ...build import Build


def drone_mesh(lit):
    """1 unit wide, nose to -Y: F4's drone, light enough for ten thousand. lit: with its lamps on."""
    name = "swarm_drone_lit" if lit else "swarm_drone"
    made = bpy.data.meshes.get(name)
    if made:
        return made
    dark, blade, shape = kit.mat("#12141D", rough=0.4), kit.mat("#1C1F2C", rough=0.6), Build()
    shape.ball((0, 0, 0.02), (0.16, 0.25, 0.09), dark, sides=8)
    for turn in (math.pi / 4, -math.pi / 4):
        shape.box((0, 0, 0.03), (0.98, 0.06, 0.05), dark, turn=turn)
    for x in (-0.34, 0.34):
        for y in (-0.34, 0.34):
            shape.poly([(x + 0.22 * math.cos(a), y + 0.22 * math.sin(a), 0.11) for a in (k * math.pi / 4 for k in range(8))], blade)
    if not lit:
        return shape.mesh(name)
    shape.ball((0, -0.2, 0.065), (0.05, 0.045, 0.045), kit.mat("#FF2A34", glow=4.0, key="swarm_red"), sides=6)
    shape.ball((0, -0.24, -0.07), (0.04, 0.04, 0.04), kit.mat("#FFB45A", glow=3.0, key="swarm_warm"), sides=6)
    return shape.mesh(name)


class Cloud:
    def __init__(self, name, count, size):
        """A name that ends in _dark gets drones without lamps."""
        self._mesh = bpy.data.meshes.new(name)
        self._mesh.vertices.add(count)
        self.thing = kit.add(self._mesh)
        self.thing.name = name
        self.thing.instance_type, self.thing.show_instancer_for_render = "VERTS", False
        self.model = kit.add(drone_mesh(lit=not name.endswith("_dark")))
        self.model.scale, self.model.parent = [size] * 3, self.thing

    def move(self, points, turn=(0, 0, 0)):
        """turn: the way all of them are tipped."""
        self._mesh.vertices.foreach_set("co", np.asarray(points, dtype=np.float32).ravel())
        self._mesh.update()
        self.model.rotation_euler = turn
