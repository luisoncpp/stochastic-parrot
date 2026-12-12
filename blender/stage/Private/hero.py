"""The hero drone's stand-in: a slim body, an X of arms with rotor discs, and a round lens behind two lids."""

import math

import bpy

from .scene import add, box_mesh, key_location

ARM_DROP = -0.035
REACH = 0.21
ROTORS = [(-1, -1), (1, -1), (-1, 1), (1, 1)]


def _disc(radius, depth, *, facing_y):
    turn = (math.pi / 2, 0, 0) if facing_y else (0, 0, 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=radius, depth=depth, rotation=turn)
    holder = bpy.context.object
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    data = holder.data
    bpy.data.objects.remove(holder)
    return data


def _parts():
    """(name, mesh, colour, offset, turn about z)"""
    parts = [
        ("core", box_mesh((0.13, 0.2, 0.11)), "drone", (0, 0, 0), 0.0),
        ("eye_ring", _disc(0.066, 0.02, facing_y=True), "drone_dark", (0, -0.108, 0), 0.0),
        ("eye", _disc(0.054, 0.02, facing_y=True), "lens", (0, -0.116, 0), 0.0),
        ("led", box_mesh((0.016, 0.016, 0.016)), "alarm", (0.045, -0.1, 0.062), 0.0),
    ]
    for name, turn in (("arm_a", math.pi / 4), ("arm_b", -math.pi / 4)):
        parts.append((name, box_mesh((REACH * 2.8, 0.018, 0.014)), "drone", (0, 0.06, ARM_DROP), turn))
    for i, (x, y) in enumerate(ROTORS):
        spot = (x * REACH, y * REACH + 0.06, ARM_DROP + 0.02)
        parts.append((f"rotor_{i}", _disc(0.1, 0.008, facing_y=False), "rotor", spot, 0.0))
    return parts


def add_hero(path, frames):
    for name, mesh, color, offset, turn in _parts():
        thing = add(f"hero_{name}", mesh, color)
        thing.rotation_euler = (0, 0, turn)
        key_location(thing, lambda frame, o=offset: path(frame) + o, frames)
