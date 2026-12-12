"""L4: "Bow down to the bird". He bows to the lens; the caged professor is in both his eyes. On the last hit only they stay. They shut."""

import bpy
from mathutils import Vector

from . import kit, l3_set, l4_eyes
from .clock import mix, seg, to_frame
from .registry import shot
from .tempo5 import BIRD, DOWN, END, L4, LAST_HIT

ROOT = (0.0, -1.35, 0.42)                     # on the dais: the ring he is on when the lens is over the pit
SHUT = (235.12, 235.26)


def _pose(t):
    bow, after = seg(t, DOWN, BIRD), seg(t, LAST_HIT + 0.45, LAST_HIT + 1.25)
    return {"base": "king", "posture": 0.8, "crest": 0.8, "crown_lift": 0.0, "dark": 1.0, "brow": 0.8, "head_pitch": 0.02 + 0.3 * bow, "lean": 0.16 * bow,
            "head_tilt": 0.22 * after, "eye": (0.8 - 0.22 * after) * (1 - seg(t, *SHUT)), "breath": 0.5}


class _Room:
    """Everything that isn't his eyes, so that all of it can go out at once."""

    def __init__(self, s, bird):
        """bird: he stays, unlit: his brows hide the same part of his eyes as before."""
        self._s = s
        self._lamps = [(o, o.data.energy) for o in bpy.data.objects if o.type == "LIGHT"]
        self._things = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and not o.name.startswith("l4_") and not o.hide_render and o.parent != bird]

    def show(self, lit):
        for lamp, power in self._lamps:
            lamp.data.energy = power if lit else 0.0
        for thing in self._things:
            thing.hide_render = not lit
        self._s.air("#2B2550", 0.1 if lit else 0.0)


def _lights():
    x, y, z = ROOT
    kit.lamp("AREA", ((-0.45, y - 0.75, z + 0.65), (x, y, z + 0.38)), (2.6, "#FFCE94", 0.3))
    kit.lamp("AREA", ((0.45, y - 0.75, z + 0.65), (x, y, z + 0.38)), (2.2, "#FFCE94", 0.3))
    kit.lamp("AREA", ((0.5, y + 0.5, z + 0.7), (x, y, z + 0.4)), (9, "#7F9CFF", 0.3))
    kit.lamp("SPOT", ((-0.3, -1.4, 7), (0, 0.1, 1.2)), (900, "#FFD9A8", 22))


@shot("L4", L4, END)
def l4(s):
    arena = l3_set.hall(s)
    if arena:
        for thing in arena.cage.root.children_recursive:
            thing.hide_render = True
    _lights()
    bird = s.bird(L4, at=ROOT, **_pose(L4))
    eyes, room = l4_eyes.Eyes(), _Room(s, bird)
    s.camera.data.clip_start = 0.02

    def show(t):
        lit = to_frame(t) < to_frame(LAST_HIT)
        s.bird(t, at=ROOT, **_pose(t))
        eyes.show(lit)
        room.show(lit)
        middle, near = eyes.middle(), seg(t, L4, BIRD + 0.1)
        lens = middle + Vector((0, -mix(0.95, 0.46, near) - 0.04 * (1 - seg(t, BIRD, END)), mix(0.03, -0.07, near)))
        s.cam(lens, middle + Vector((0, 0, mix(0.0, 0.004, near))), 85, focus=middle + Vector((0, -0.02, 0)), fstop=16)
    return show
