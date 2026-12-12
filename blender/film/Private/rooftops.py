"""What F4's window looks at: moonlit roofs, and drones parked on their edges. Seen from a high floor: z = 0 is the room's floor."""

import math
import random

from . import kit
from .build import Build

SKY, FAR, NEAR = "#39476F", (57, 71, 111), (20, 24, 40)
HERO = 0
LEGS = 0.17     # from a drone's middle to the ground under it, for one a metre wide

# roofs: centre x, front face y, wide, deep, top
ROOFS = ((1.1, 3.3, 2.3, 3.4, 0.98), (4.2, 7.5, 2.8, 4.0, 1.2), (-1.4, 10.0, 4.4, 4.0, 1.0), (2.5, 12.0, 4.0, 4.0, 0.8),
         (7.2, 13.0, 4.0, 5.0, 2.5), (5.1, 19.0, 4.2, 5.0, 1.7), (0.2, 18.0, 3.4, 5.0, 2.3), (9.6, 24.0, 6.0, 6.0, 1.4), (3.2, 28.0, 4.0, 6.0, 3.2),
         (8.2, 34.0, 5.0, 6.0, 4.0), (-2.0, 32.0, 5.0, 6.0, 2.4), (13.0, 38.0, 7.0, 6.0, 2.8), (2.0, 44.0, 9.0, 6.0, 2.6))
# parked: roof, how far along its front edge, size, yaw. The first one wakes.
# The far ones keep clear of the woken one's columns, of the window's bar and of the picture's edge.
PARKED = ((0, -0.36, 0.7, 0.3), (0, 0.42, 0.56, -0.5), (2, 1.8, 0.55, 0.2), (3, -0.9, 0.7, 0.3), (3, 0.35, 0.7, -0.4), (5, 1.1, 0.55, 0.1),
          (5, -1.0, 0.8, 0.5), (5, -0.1, 0.8, -0.2), (6, 0.6, 0.8, 0.2), (9, -0.8, 1.0, 0.1), (9, 1.4, 1.0, 0.4), (7, -0.6, 0.7, 0.2), (2, 1.2, 0.7, 0.1))


def _hazed(depth):
    """A roof's colour fades into the sky with distance."""
    share = min(max(depth, 0.3) / 46, 0.85)
    face = kit.mat("#%02X%02X%02X" % tuple(round(a + (b - a) * share) for a, b in zip(NEAR, FAR)), rough=0.9, key=depth)
    inputs = kit.shader_of(face).inputs
    inputs["Emission Color"].default_value = (*kit.rgb(SKY), 1)
    inputs["Emission Strength"].default_value = 0.12 + 0.85 * share
    return face


def _roof(spec, dice):
    x, y, wide, deep, top = spec
    face, shape = _hazed(y - 4), Build()
    shape.box((x, y + deep / 2, top - 12), (wide, deep, 24), face)
    shape.box((x, y + 0.11, top - 0.04), (wide + 0.14, 0.3, 0.08), face)
    if dice.random() < 0.6:
        shape.box((x + wide * 0.2, y + deep * 0.7, top + 0.5), (0.7, 0.8, 1.0), face)
    for _ in range(2):
        mast = x + dice.uniform(-0.4, 0.4) * wide
        shape.rod(((mast, y + deep * 0.8, top), (mast, y + deep * 0.8, top + dice.uniform(0.5, 1.1))), 0.01, face)
    shape.obj("roof")
    pane, rows = kit.mat("#0E1226", rough=0.15), Build()
    for k in range(int(wide / 0.75)):
        for floor in range(4):
            rows.box((x - wide / 2 + 0.4 + k * 0.75, y - 0.003, top - 0.75 - floor), (0.34, 0.01, 0.52), pane)
    rows.obj("dark_windows")


def _body():
    """1 unit wide, nose to -Y, on two skids."""
    dark, low = kit.mat("#14161F", rough=0.35), -LEGS + 0.015
    shape = Build().ball((0, 0, 0.02), (0.16, 0.25, 0.09), dark).box((0, -0.16, -0.06), (0.11, 0.1, 0.09), dark)
    for turn in (math.pi / 4, -math.pi / 4):
        shape.box((0, 0, 0.03), (0.98, 0.055, 0.045), dark, turn=turn)
    for x in (-1, 1):
        for y in (-1, 1):
            shape.rod(((x * 0.34, y * 0.34, 0.0), (x * 0.34, y * 0.34, 0.11)), 0.045, dark)
            shape.rod(((x * 0.1, y * 0.13, -0.02), (x * 0.2, y * 0.16, low)), 0.014, dark)
        shape.rod(((x * 0.2, -0.28, low), (x * 0.2, 0.28, low)), 0.015, dark)
    return shape.mesh("drone")


def _blades():
    dark = kit.mat("#1E202C", rough=0.85)
    return Build().box((0, 0, 0), (0.46, 0.036, 0.008), dark, tip=0.25).rod(((0, 0, -0.01), (0, 0, 0.02)), 0.02, dark).mesh("rotor")


def _lamp(name):
    return Build().ball((0, 0, 0), (0.042, 0.036, 0.036), kit.mat("#FF2A34", glow=5.0, key=name), sides=12).mesh("red_light")


class Drone:
    def __init__(self, spec, meshes):
        """spec: (the ground under its skids, size, yaw). meshes: body, blades, lamp."""
        (x, y, z), self.size, yaw = spec
        self.ground = (x, y, z)
        self.body = kit.add(meshes[0], (x, y, z + LEGS * self.size))
        self.body.rotation_euler, self.body.scale = (0, 0, yaw), [self.size] * 3
        self.lamp = kit.add(meshes[2], (0, -0.2, 0.065))
        self.lamp.parent = self.body
        self.rotors = []
        for dx, dy in ((-0.34, -0.34), (0.34, -0.34), (0.34, 0.34), (-0.34, 0.34)):
            rotor = kit.add(meshes[1], (dx, dy, 0.125))
            rotor.parent = self.body
            self.rotors.append(rotor)
        self.wake(0, 0)

    def wake(self, turned, height):
        """turned: radians its rotors have gone round. height: metres off its ledge."""
        x, y, z = self.ground
        self.body.location = (x, y, z + LEGS * self.size + height)
        for k, rotor in enumerate(self.rotors):
            rotor.rotation_euler = (0, 0, 0.6 + k * 1.9 + turned * (1 if k % 2 else -1))


def build(s):
    """Returns the drones. HERO's red light has a material of its own."""
    s.air(SKY, 1.15)
    dice = random.Random(5)
    for spec in ROOFS:
        _roof(spec, dice)
    body, blades, red, own, drones = _body(), _blades(), _lamp("red"), _lamp("hero_red"), []
    for k, (roof, along, size, yaw) in enumerate(PARKED):
        x, y, _, _, top = ROOFS[roof]
        drones.append(Drone(((x + along, y + 0.1 + 0.28 * size, top), size, yaw), (body, blades, own if k == HERO else red)))
    kit.lamp("SUN", ((6, 30, 18), (0, 10, 0)), (1.1, "#AFC0F0", 1))
    return drones
