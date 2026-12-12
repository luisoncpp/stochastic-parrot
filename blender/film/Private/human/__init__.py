"""The stylised human, in pieces. Public interface: cached meshes of each piece, where they join, and the arm solver.

They face -Y, 1.75 m tall. Whatever the stance, the upper body is at standing height: DROP is how far the floor is above z = 0.
"""

import bpy
from mathutils import Vector

from ..build import Build
from .Private import face, legs, limbs, looks, torso

__all__ = ["DROP", "NECK", "aim", "body", "brow", "brow_spot", "eyes", "find", "fore", "gape", "glasses", "bare_head", "hand", "hang", "head", "lens_spot", "lips", "mouth_spot",
           "pupils", "shoulder", "solve", "upper", "statue", "LOOKS"]

DROP = legs.DROP
NECK = 1.44
LOOKS = looks.PANEL
find, shoulder, solve, hang, aim = looks.find, limbs.shoulder, limbs.solve, limbs.hang, limbs.aim
brow_spot, mouth_spot, lens_spot = face.brow_spot, face.mouth_spot, face.lens_spot


def _cached(name, draw):
    """draw(shape) runs once per file for each name."""
    mesh = bpy.data.meshes.get(name)
    if mesh is None:
        shape = Build()
        draw(shape)
        mesh = shape.mesh(name)
    return mesh


def _key(look):
    return f"{look.skin}{look.jacket}{look.style}"


def body(look, stance):
    def draw(shape):
        legs.add(shape, look, stance)
        torso.add(shape, look)
    return _cached(f"body_{stance}_{_key(look)}", draw)


def head(look):
    return _cached(f"head_{_key(look)}", lambda shape: face.add_head(shape, look))


def bare_head(look):
    return _cached(f"head_bare_{_key(look)}", lambda shape: face.add_head(shape, look, bare=True))


def glasses(look, glass=None):
    """The glasses of a bare head, in the head's space. glass: the lenses' material."""
    return _cached(f"glasses_{_key(look)}_{glass.name if glass else ''}", lambda shape: face.add_glasses(shape, look, glass))


def eyes(look):
    """Open eyes for a face with no glasses, in the head's space."""
    return _cached(f"eyes_{look.skin}", lambda shape: face.add_eyes(shape, look))


def pupils():
    return _cached("pupils", face.add_pupils)


def brow(look, side):
    return _cached(f"brow_{side}_{_key(look)}", lambda shape: face.add_brow(shape, look, side))


def lips(look):
    return _cached(f"lips_{_key(look)}", lambda shape: face.add_lips(shape, look))


def gape():
    return _cached("gape", face.add_gape)


def upper(look):
    return _cached(f"upper_{_key(look)}", lambda shape: limbs.add_upper(shape, look))


def fore(look):
    return _cached(f"fore_{_key(look)}", lambda shape: limbs.add_fore(shape, look))


def hand(look, side, name):
    """side: -1 its right, 1 its left. name: relaxed, flat, fist, point, grip, pinch, clap, hold, clutch, beak0 to beak24."""
    return _cached(f"hand_{side}_{name}_{_key(look)}", lambda shape: limbs.add_hand(shape, look, (side, name)))


def statue(look, stance, pose):
    """A whole body but the head in one mesh, for crowds. pose: {side: (elbow, wrist, fingers' way)}."""
    def draw(shape):
        legs.add(shape, look, stance)
        torso.add(shape, look)
        for side, (elbow, wrist, way) in pose.items():
            start = shoulder(look, side)
            shape.put((start, hang(elbow - start)), lambda s: limbs.add_upper(s, look))
            shape.put((elbow, hang(wrist - elbow)), lambda s: limbs.add_fore(s, look))
            palm = aim(way, Vector((0, 0, -1)) if abs(way.z) < 0.9 else Vector((0, 1, 0)))
            shape.put((wrist + way.normalized() * 0.02, palm), lambda s: limbs.add_hand(s, look, (side, "relaxed")))
    return _cached(f"crowd_body_{stance}_{_key(look)}", draw)
