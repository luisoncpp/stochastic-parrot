"""The hall's side door, made to open: its wall, two leaves, the corridor behind it and the corridor's light."""

import math

import bmesh
import bpy

from . import finish, kit
from .build import Build

WALL, MIDDLE, HALF, HIGH = -18.0, 2.0, 0.95, 2.9   # x of the wall's middle; y of the doorway's, half its width, its height
THICK, TALL, SPAN = 0.4, 14.0, (-0.6, 5.4)
GAP = 0.03                                         # under the leaves
FAR = -23.5                                        # x where the corridor ends
WIDE = math.radians(158)                           # how far a leaf swings before it hits the wall
COLD = "#FFE9C4"


def _cut():
    """Takes the wall with the painted-on door out of the hall's shell."""
    shell = bpy.data.objects["shell"]
    mesh = bmesh.new()
    mesh.from_mesh(shell.data)

    def mine(face):
        ys = [v.co.y for v in face.verts]
        return max(v.co.x for v in face.verts) < -17.5 and (max(ys) > 0.7 or max(abs(y - SPAN[0]) for y in ys) < 1e-3)
    bmesh.ops.delete(mesh, geom=[f for f in mesh.faces if mine(f)], context="FACES")
    mesh.to_mesh(shell.data)
    mesh.free()


def _wall(wall, oak, dark):
    plaster, shape = finish.plaster(wall), Build()
    low, high = MIDDLE - HALF, MIDDLE + HALF
    for a, b in ((SPAN[0], low), (high, SPAN[1])):
        shape.box((WALL, (a + b) / 2, TALL / 2), (THICK, b - a, TALL), plaster)
        shape.box((WALL + 0.22, (a + b) / 2, 0.4), (0.06, b - a - 0.14, 0.8), oak)
    shape.box((WALL, MIDDLE, (HIGH + TALL) / 2), (THICK, 2 * HALF, TALL - HIGH), plaster)
    for y in (low - 0.07, high + 0.07):
        shape.box((WALL + 0.02, y, HIGH / 2), (THICK + 0.06, 0.14, HIGH), dark)
    shape.box((WALL + 0.02, MIDDLE, HIGH + 0.08), (THICK + 0.06, 2 * HALF + 0.28, 0.16), dark)
    return shape.obj("door_wall")


def _leaf(side, oak, dark):
    """Built from its hinge toward the middle of the doorway. side: -1 or 1, the way its hinge lies from the middle."""
    wide, shape = HALF - 0.008, Build()
    inward = -side * wide / 2
    shape.box((0, inward, (HIGH + GAP) / 2), (0.05, wide, HIGH - GAP - 0.01), oak)
    for z, tall in ((0.6, 0.8), (1.95, 1.4)):
        for x in (-0.03, 0.03):
            shape.box((x, inward, z), (0.012, wide - 0.28, tall), dark)
    for x in (-0.055, 0.055):
        shape.tube([(x, -side * (wide - 0.1), 0.95), (x, -side * (wide - 0.1), 1.35)], 0.014, kit.brass())
        for z in (0.97, 1.33):
            shape.tube([(0, -side * (wide - 0.1), z), (x, -side * (wide - 0.1), z)], 0.01, kit.brass())
    return shape.obj("door_leaf", (WALL + 0.24, MIDDLE + side * HALF, 0))


def _corridor():
    cream, shape, long = finish.plaster("#B8A88C"), Build(), WALL - THICK / 2 - FAR
    middle = (FAR + WALL - THICK / 2) / 2
    for y in (MIDDLE - 1.3, MIDDLE + 1.3):
        shape.box((middle, y, 1.6), (long, 0.2, 3.2), cream)
        shape.box((middle, y + (0.11 if y < MIDDLE else -0.11), 0.5), (long, 0.04, 1.0), kit.wood("#6B4526"))
    shape.box((middle, MIDDLE, 3.25), (long, 2.8, 0.1), cream).box((FAR - 0.1, MIDDLE, 1.6), (0.2, 2.8, 3.2), cream)
    shape.box((middle, MIDDLE, -0.06), (long, 2.8, 0.1), finish.planks("#8D6645"))
    for y in (-0.5, 0.5):
        shape.box((FAR + 0.03, MIDDLE + y * 0.9, 1.1), (0.05, 0.84, 2.2), kit.wood("#5A3A22"))
    lit = kit.mat("#FFF2D8", glow=7.0, key="corridor")
    shape.box((FAR + 1.2, MIDDLE, 3.17), (1.6, 0.9, 0.04), lit).box((WALL - 1.4, MIDDLE, 3.17), (1.2, 0.9, 0.04), lit)
    return shape.obj("door_corridor")


class Entrance:
    def __init__(self, wall, wood):
        oak, dark = kit.wood(wood), kit.wood("#3E2818")
        _cut()
        _wall(wall, oak, dark)
        _corridor()
        self.leaves = [_leaf(side, oak, dark) for side in (-1, 1)]
        self._sill = kit.mat("#FFE6BC", glow=5.0, key="door_sill")
        Build().box((WALL - 1.55, MIDDLE, 0.02), (0.02, 2 * HALF + 0.4, 0.045), self._sill).obj("door_sill")
        self._lamps = [(kit.lamp("AREA", ((WALL - 1.4, MIDDLE, 3.1), (WALL - 1.4, MIDDLE, 0)), (0, COLD, 1.0)), 130),
                       (kit.lamp("AREA", ((FAR + 1.2, MIDDLE, 3.1), (FAR + 1.2, MIDDLE, 0)), (0, COLD, 1.2)), 130),
                       (kit.lamp("SPOT", ((WALL - 3.4, MIDDLE, 2.8), (0, 0.5, 0.2)), (0, COLD, 60)), 18000)]
        self.show(0.0)

    def show(self, share, power=1.0):
        """share: how far open the leaves are, above 1 they press the wall. Shut, no light gets past them but under them."""
        for leaf, side in zip(self.leaves, (-1, 1)):
            leaf.rotation_euler.z = -side * WIDE * share * (0.97 if side > 0 else 1.0)
        for lamp, watts in self._lamps:
            lamp.data.energy = watts * power
        self._lamps[2][0].data.energy *= min(share * 3, 1.0)
