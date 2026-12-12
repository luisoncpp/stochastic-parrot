"""K1's two drones: each holds the crown's rim in a small claw at the end of its arm, and opens it once the crown is on his head."""

import math

import bpy
from mathutils import Vector

from . import kit, parked, rooftops
from .build import Build

SIZE, OUT, UP = 0.26, 0.2, 0.2       # a drone's width; how far from the rim its middle is
PIVOT, REACH = (-0.0016, 0.0, 0.014), 0.02
OPEN = 0.75


def rim(side, yaw):
    """A point on the top of the crown's rim, as it is now, on the side of his left (1) or right (-1) wing."""
    crown = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("crown") and "tip" not in o.name)
    bpy.context.view_layer.update()
    spots = [crown.matrix_world @ v.co for v in crown.data.vertices]
    middle = sum(spots, Vector()) / len(spots)
    left, ahead = Vector((math.cos(yaw), math.sin(yaw), 0)), Vector((math.sin(yaw), -math.cos(yaw), 0))
    return max(spots, key=lambda p: side * left.dot(p - middle) + 0.3 * p.z - 1.2 * abs(ahead.dot(p - middle)))


def _finger(side):
    """One of the two fingers of the claw: straight down past the rim, with a hook inwards."""
    steel = kit.mat("#B9BEC9", rough=0.25, metal=1.0)
    x = 0.0038 * side
    shape = Build().tube([(0, 0, 0.004), (x * 1.6, 0, -0.004), (x, 0, -0.013), (x, 0, -REACH)], 0.0014, steel, sides=8)
    return shape.obj("bearer_finger", PIVOT)


def _arm():
    steel = kit.mat("#4A4E5C", rough=0.25, metal=0.9)
    top, knee = (OUT, 0, UP - 0.02), (OUT * 0.55, 0, UP * 0.35)
    shape = Build().tube([top, knee], 0.006, steel, sides=12).tube([knee, (PIVOT[0], 0, PIVOT[2])], 0.004, steel, sides=12)
    shape.ball(knee, (0.009, 0.009, 0.009), steel, sides=12).ball(PIVOT, (0.0045, 0.0045, 0.0045), steel, sides=12)
    return shape.obj("bearer_arm")


class Bearer:
    """Its root is the place on the rim it holds. x of the root points away from the crown."""

    def __init__(self, side, eye):
        self.side, self.root = side, kit.add(None)
        self.fingers = [_finger(-1), _finger(1)]
        self.body = kit.add(rooftops._body(), (OUT, 0, UP))
        self.body.name, self.body.scale, self.body.rotation_euler = "bearer_body", [SIZE] * 3, (0, 0, -math.pi / 2)
        slit = Build().ball((0, 0, 0), (0.055, 0.014, 0.1), eye, sides=20).obj("bearer_eye", parked.EYE)
        self.rotors = [kit.add(rooftops._blades(), (dx, dy, 0.125)) for dx in (-0.34, 0.34) for dy in (-0.34, 0.34)]
        for part in (kit.add(parked._housing()), slit, *self.rotors):
            part.parent = self.body
        for part in (*self.fingers, _arm(), self.body):
            part.parent = self.root

    def place(self, spot, yaw, how):
        """spot: of the claw. yaw: his. how: (how far the claw is open, roll, seconds)."""
        opened, roll, t = how
        self.root.location = spot
        self.root.rotation_euler = (0, roll, yaw + (0 if self.side > 0 else math.pi))
        for sign, finger in zip((1, -1), self.fingers):
            finger.rotation_euler = (0, sign * OPEN * opened, 0)
        for k, rotor in enumerate(self.rotors):
            rotor.rotation_euler = (0, 0, 0.6 + 1.9 * k + 47.0 * t * (1 if k % 2 else -1))
