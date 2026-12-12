"""Turned pieces with felt under them, and how one falls over. A piece's own space has its base on z = 0."""

import math

from mathutils import Matrix, Vector

from ... import kit
from ...build import Build

TALL = {"p": 0.032, "r": 0.036, "n": 0.042, "b": 0.046, "q": 0.055, "k": 0.062}
BASE = {"p": 0.0095, "r": 0.011, "n": 0.011, "b": 0.011, "q": 0.0125, "k": 0.013}
FOOT = ((0.0, 1.0), (0.03, 1.0), (0.07, 0.97), (0.1, 0.86), (0.13, 0.84), (0.16, 0.72))   # height share, radius share
STEMS = {
    "p": ((0.3, 0.44), (0.5, 0.34), (0.58, 0.36), (0.6, 0.6), (0.64, 0.58), (0.66, 0.38), (0.7, 0.45), (0.8, 0.56), (0.9, 0.5), (0.97, 0.25), (1.0, 0.04)),
    "r": ((0.3, 0.6), (0.6, 0.54), (0.7, 0.56), (0.72, 0.74), (0.86, 0.74), (0.861, 0.5), (0.8, 0.46), (0.8, 0.02)),
    "n": ((0.24, 0.66), (0.27, 0.72), (0.3, 0.6), (0.3, 0.02)),
    "b": ((0.3, 0.44), (0.56, 0.28), (0.6, 0.3), (0.61, 0.56), (0.64, 0.54), (0.66, 0.32), (0.72, 0.44), (0.8, 0.42), (0.9, 0.24), (0.92, 0.1), (0.94, 0.14), (0.97, 0.15), (1.0, 0.03)),
    "q": ((0.3, 0.46), (0.6, 0.27), (0.68, 0.28), (0.69, 0.54), (0.72, 0.52), (0.74, 0.3), (0.84, 0.46), (0.92, 0.56), (0.925, 0.44), (0.92, 0.2), (0.95, 0.13), (0.98, 0.12), (1.0, 0.03)),
    "k": ((0.3, 0.48), (0.58, 0.29), (0.66, 0.3), (0.67, 0.56), (0.7, 0.54), (0.72, 0.32), (0.8, 0.48), (0.86, 0.56), (0.87, 0.5), (0.9, 0.2), (0.9, 0.02)),
}
HORSE = ((-0.52, 0.28), (-0.6, 0.5), (-0.56, 0.74), (-0.4, 0.9), (-0.22, 0.97), (-0.16, 1.0), (-0.02, 0.93), (0.22, 0.84), (0.5, 0.7), (0.62, 0.6),
         (0.6, 0.53), (0.48, 0.5), (0.3, 0.55), (0.12, 0.56), (0.2, 0.44), (0.42, 0.34), (0.46, 0.28))
FELL = 0.34   # seconds a piece takes to fall


def grip_height(kind):
    """How far above its base fingers or claws take a piece."""
    return TALL[kind] * 0.8


def _turned(shape, kind, material):
    tall, base = TALL[kind], BASE[kind]
    rows = [[(r * base * math.cos(a), r * base * math.sin(a), z * tall) for a in (2 * math.pi * k / 40 for k in range(40))] for z, r in (*FOOT, *STEMS[kind])]
    shape.shut(rows, (material, True))


def _horse(shape, material):
    """A knight's head: its outline, thinner toward both cheeks."""
    tall, wide = TALL["n"], BASE["n"]
    middle = (-0.02, 0.62)
    rows = []
    for depth, scale in ((-0.4, 0.55), (-0.34, 0.82), (-0.2, 0.96), (0, 1.0), (0.2, 0.96), (0.34, 0.82), (0.4, 0.55)):
        rows.append([(depth * wide, -(middle[0] + (x - middle[0]) * scale) * wide * 1.15, (middle[1] + (z - middle[1]) * scale) * tall) for x, z in HORSE])
    shape.shut(rows, (material, True))


def _crown(shape, kind, material):
    tall, base = TALL[kind], BASE[kind]
    if kind == "r":
        for k in range(6):
            a = 2 * math.pi * k / 6
            shape.box((0.62 * base * math.cos(a), 0.62 * base * math.sin(a), 0.9 * tall), (0.24 * base, 0.42 * base, 0.16 * tall), material, turn=a)
    if kind == "q":
        for k in range(9):
            a = 2 * math.pi * k / 9
            shape.ball((0.5 * base * math.cos(a), 0.5 * base * math.sin(a), 0.935 * tall), (0.095 * base,) * 3, material, sides=12)
    if kind == "k":
        shape.box((0, 0, 0.955 * tall), (0.15 * base, 0.13 * base, 0.13 * tall), material).box((0, 0, 0.965 * tall), (0.42 * base, 0.12 * base, 0.034 * tall), material)
    if kind == "n":
        _horse(shape, material)


def mesh(kind, material, name):
    """kind: a letter of TALL."""
    shape = Build()
    _turned(shape, kind, material)
    _crown(shape, kind, material)
    shape.disc((0, 0, 0.0004), BASE[kind] * 0.9, kit.mat("#2E4A38", rough=0.95))
    return shape.mesh(name)


def topple(thing, kind, how):
    """Tips a piece over its rim. how: (where its base stood, the way it falls, share 0 to 1, how far it has rolled on, how far it has dropped)."""
    stood, way, share, rolled, dropped = how
    ahead = Vector((*way, 0)).normalized()
    lean = math.atan2(BASE[kind] * 0.4, TALL[kind])
    turn = Matrix.Rotation(share * (math.pi / 2 + lean), 3, Vector((0, 0, 1)).cross(ahead))
    rim = Vector(stood) + ahead * BASE[kind]
    thing.location = rim - turn @ (ahead * BASE[kind]) + ahead * rolled - Vector((0, 0, dropped))
    thing.rotation_mode, thing.rotation_quaternion = "QUATERNION", turn.to_quaternion()
