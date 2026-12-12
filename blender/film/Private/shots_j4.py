"""Build-up: "...Go!" The rig's lamps come on one a beat, per half beat, and on the roll all the rest. The last one's disc is the whole frame on K1."""

import math

from mathutils import Vector

from . import j34_climb, j34_set, kit
from .arena import plan
from .clock import FPS, lin, mix, pulse, seg, to_frame
from .registry import shot
from .tempo5 import GO, J4, K1, ROLL, beat

FIRST = ((8, 318), (3, 319), (10, 320), (15, 320.5), (14, 321), (1, 321.5))  # (lamp, beat): the half beats are those the lens comes up to
REST = (6, 5, 11, 2, 13, 7, 9, 4, 12)                                        # under the roll, evenly
LAST = 0                                                                     # over the rows, shining on the throne
STAND = Vector((0.12, -0.5, plan.HIGH))                                      # where the quarter turn in the air brings him
HOP = (beat(318.35), beat(319))
ARRIVE = (to_frame(K1) - 1) / FPS                                              # J4's last frame: K1's first is white already
CLOSE = 0.12                                                                 # from the last lens to ours on K1


def starts():
    """{lamp: when it comes on}."""
    when = {lamp: beat(k) for lamp, k in FIRST}
    end = K1 - 3 / 24
    when |= {lamp: ROLL - 0.03 + (end - ROLL) * k / len(REST) for k, lamp in enumerate(REST)}
    return when | {LAST: end}


def levels(t):
    """Each lamp flares as it strikes and settles."""
    when = starts()
    return [seg(t, when[k] - 0.02, when[k] + 0.03) * (1 + 0.5 * pulse(t, when[k], 8)) if t > when[k] - 0.03 else 0.0 for k in range(16)]


def body(t):
    """His place and pose: from where J3 left him, a hop with a quarter turn, so that he faces the rows; then he looks up at the light."""
    air, start = lin(t, *HOP), Vector(j34_climb.place(J4))
    at = start.lerp(STAND, seg(air, 0.0, 1.0))
    at.z += 0.16 * 4 * air * (1 - air)
    up, open_ = seg(t, beat(320.6), beat(321.6)), seg(t, beat(320.9), beat(321.8))
    sunk = 0.8 * (seg(t, HOP[0] - 0.14, HOP[0] - 0.02) - seg(t, HOP[0], HOP[0] + 0.08)) + 0.6 * (seg(t, HOP[1] - 0.02, HOP[1] + 0.05) - seg(t, HOP[1] + 0.06, HOP[1] + 0.25))
    flap = math.sin(math.pi * air) ** 2
    held = 1.25 * (1 - seg(t, HOP[0] - 0.1, HOP[0] + 0.25))
    return {"at": at, "yaw": mix(-math.pi / 2, 0.0, seg(air, 0.1, 0.95)), "posture": 0.85 + 0.15 * up, "dark": j34_climb.INK, "crouch": sunk, "fold": 1 - 0.55 * flap - 0.75 * open_,
            "lean": 0.1 * flap, "head_yaw": held, "head_pitch": 0.14 * (1 - up) - 0.3 * up, "crest": 0.6 + 0.4 * up, "eye": 0.65, "brow": 1.0,
            "tail_lift": mix(j34_climb.drag(J4), 0.02, seg(air, 0.1, 0.9)) + 0.18 * flap, "breath": 0.5 + 0.4 * math.sin(2.1 * t)}


def lens(t):
    """The camera's way: past him, over the pit, and into the last lamp, faster and faster. Returns (eye, aim)."""
    disc, way, _ = plan.lens(LAST)
    disc, way = Vector(disc), Vector(way)
    u = lin(t, J4, ARRIVE) ** 3
    begin, bend, end = Vector((0.95, -0.02, 1.0)), Vector((0.75, -1.5, 2.6)), disc + way * CLOSE
    eye = begin * (1 - u) ** 2 + bend * 2 * u * (1 - u) + end * u * u
    share = seg(t, beat(320.1), ROLL + 0.03)
    return eye, Vector(mix((-0.35, -1.9, 1.35), tuple(disc - way * 0.5), share))


@shot("J4", J4, K1)
def j4(s):
    place = j34_set.build(s)
    gloom = j34_set.Gloom(s)
    kit.lamp("AREA", ((0.95, 0.15, 1.7), (0.4, -0.45, 1.05)), (9, "#FFC98A", 0.4))

    def show(t):
        place.spots.show(levels(t))
        gloom.show(1.0)
        s.bird(t, base="upright", **body(t))
        eye, aim = lens(t)
        s.cam(eye, aim, 24, shake=0.004 * sum(pulse(t, beat(k), 12) for _, k in FIRST) * (1 - lin(t, ROLL, K1 - 0.05)), t=t)
    show.blur = [(GO - 0.3, K1, 12)]
    return show


