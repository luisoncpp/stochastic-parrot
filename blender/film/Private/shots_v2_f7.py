"""Verse 2, Thursday: he seals the treaty. The seal comes down on the lens, and the dark it makes hides the cut to the mark."""

import math
import os

import stochastic
from mathutils import Euler, Vector

from . import kit, parliament, pictures
from .build import Build
from .clock import darkness, lin, mix, moves, pulse, seg
from .parliament import NECK, TOP, WAX
from .registry import shot
from .tempo2 import at, cut

LINE = 6
PRESS, LIGHT, LIFT = at(LINE, 4), at(LINE, 4.8), at(LINE, 5)  # the face is on the lens, on "floor"; the cut out of the dark; the seal leaves the wax
HALF = at(LINE, 4.4)                                          # in the dark he turns the seal half round, so the crest is upright to us on both
HIM = (0.0, 0.24, TOP)                                        # his root. He faces -Y, the treaty is before him
SIZE, SHEET = (0.34, 0.48), (0.03, -0.055)                    # of the treaty, and where its middle is
PAPER = TOP + 0.0012
STAMP = Vector((0.052, 0.102, PAPER + WAX))                   # where the seal's face comes down
DOWN, GRIP = 1.05, 0.72                                       # the foot tip that faces the sole down; how far the claw is curled on the stem
CLIP, BOUNCE = 0.0004, 0.8


def _treaty():
    """The sheet, read from his side. Plain paper until Remotion has printed it."""
    there = os.path.exists(pictures.path_of("print", "treaty.png"))
    paper = pictures.printed("treaty", SIZE) if there else kit.mat("#F6F0E2", rough=0.85)
    corners = [(x * SIZE[0] / 2, y * SIZE[1] / 2, 0) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    thing = Build().poly(corners, paper).obj("treaty", (*SHEET, PAPER))
    thing.rotation_euler.z = math.pi
    return thing


def face(t):
    """(where the middle of the seal's face is, how far its foot is tipped)."""
    rise, fall = seg(t, at(LINE, 0.8), at(LINE, 2.8)), lin(t, at(LINE, 3.3), PRESS) ** 2.2
    away = seg(t, LIFT, at(LINE, 5.75))
    spot = (STAMP + Vector((0.0, -0.01, 0.07))).lerp(STAMP + Vector((0.005, 0.0, 0.118)), rise)
    spot = spot.lerp(STAMP, fall).lerp(STAMP + Vector((-0.004, 0.0, 0.085)), away)
    return spot, DOWN - mix(0.12 + 0.2 * rise, 0.22 * away, fall)


def hold(t):
    """(the point his claw's tips close on, the seal's turn)."""
    spot, tip = face(t)
    turn = Euler((tip - DOWN, 0, 0))
    return spot + turn.to_matrix() @ Vector((0, 0, NECK)), turn


def pose(t):
    """His pose, with the claw on the seal and his eyes on it, then on us."""
    grasp, tip = hold(t)[0], face(t)[1]
    up, us = seg(t, at(LINE, 1), at(LINE, 2.8)) * (1 - seg(t, at(LINE, 3.3), PRESS)), seg(t, at(LINE, 5.3), at(LINE, 5.85))
    fields = vars(stochastic.POSES["writing"]) | {
        "posture": 0.1 + 0.25 * up, "brow": 1.0, "eye": mix(0.62, 0.45, us), "crest": 0.35 + 0.5 * up + 0.3 * pulse(t, PRESS, 7),
        "dark": darkness(t), "grip": GRIP, "foot_tip": tip, "wear": (), "head_yaw": mix(0.3, 0.5, us), "head_pitch": mix(mix(0.62, 0.3, up), 0.12, us),
        "breath": 0.5 + 0.5 * math.sin(t * 1.9), "tail_lift": 0.12, "fold": 1 - 0.14 * up}
    middle = stochastic.pinch(stochastic.Pose(**fields | {"reach": (0.0, 0.0, 0.0)}))
    x, y, z = ((a - b) / stochastic.SCALE for a, b in zip(grasp, HIM))
    return fields | {"reach": (x - middle[0], middle[1] - y, z - middle[2])}


UNDER = (STAMP.x, STAMP.y, PAPER + 0.0022)
EYES = (((cut(LINE), (-0.06, -0.4, PAPER + 0.035)), (at(LINE, 1), (-0.05, -0.36, PAPER + 0.028)), (at(LINE, 2.9), (0.04, -0.06, PAPER + 0.012)),
         (at(LINE, 3.6), UNDER)), ((LIGHT, (0.275, -0.29, PAPER + 0.175)), (cut(LINE + 1), (0.25, -0.24, PAPER + 0.195))))
LOOKS = (((cut(LINE), (0.11, 0.22, TOP + 0.2)), (at(LINE, 1), (0.1, 0.22, TOP + 0.2)), (at(LINE, 2.9), (0.04, 0.14, TOP + 0.2)),
          (at(LINE, 3.6), (STAMP.x, STAMP.y + 0.045, TOP + 0.14)), (PRESS - 0.06, (STAMP.x, STAMP.y + 0.012, TOP + 0.14))),
         ((LIGHT, (0.06, 0.14, TOP + 0.188)), (cut(LINE + 1), (0.05, 0.15, TOP + 0.182))))


def _bounce():
    """The paper's light on the seal's face."""
    return kit.lamp("AREA", ((STAMP.x - 0.1, -0.2, PAPER + 0.03), (STAMP.x, STAMP.y, PAPER + 0.12)), (BOUNCE, "#FFE2C0", 0.25))


def _look(s, t):
    him = (0.0, 0.16, TOP + 0.25)
    focus = mix(him, tuple(face(t)[0]), seg(t, at(LINE, 2), at(LINE, 3.2)))
    if t >= LIGHT:
        focus = mix(tuple(STAMP), him, seg(t, at(LINE, 5.7), at(LINE, 6.2)))
    covered = PRESS - 0.02 <= t < LIGHT
    s.cam(moves(t, *EYES), moves(t, *LOOKS), 18, focus=focus, fstop=7.0, shake=0 if covered else 0.005 * pulse(t, PRESS, 2.2), t=t)
    s.camera.data.dof.use_dof = not covered  # at two millimetres the blur lets light in round the face
    s.camera.data.clip_start = CLIP


@shot("F7", cut(LINE), cut(LINE + 1))
def f7(s):
    chamber = parliament.Chamber(s)
    _treaty()
    seal, shade, mark = parliament.seal(), parliament.shade(), parliament.wax((STAMP.x, STAMP.y, PAPER))
    chamber.light_him(HIM, (0, -1))
    bounce = _bounce()

    def show(t):
        chamber.murmur(t)
        s.bird(t, at=HIM, **pose(t))
        spot, turn = hold(t)
        s.put(seal, spot, turn=(turn.x, 0, 0 if t < HALF else math.pi))
        s.put(shade, spot, turn=turn, shown=PRESS <= t < LIGHT)
        s.put(mark, shown=t >= LIGHT)
        mark.hide_viewport, shade.hide_viewport = t < LIGHT, not PRESS <= t < LIGHT
        bounce.data.energy = BOUNCE * (1 - seg(t, at(LINE, 3.7), PRESS))
        _look(s, t)
    show.blur = [(at(LINE, 3.3), PRESS, 16)]
    return show
