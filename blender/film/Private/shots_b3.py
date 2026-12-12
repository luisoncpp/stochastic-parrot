"""Verse 1, 27.45-30.88: the rusted cipher, and the move played while the grandmaster is out of the room (move 37)."""

import math

import stochastic
from mathutils import Vector

from . import kit, room, steps, writing
from .clock import lin, mix, moves, path, pulse, seg
from .people import Person
from .registry import shot
from .table import HIGH, LOCK, Table

TABLE = (-5.2, 0.5, 0.0)
AT_LOCK = ((-4.845, -0.035, HIGH), math.pi + LOCK)  # where he stands on the table, and his yaw
AT_BOARD = ((-4.865, 0.6, HIGH), math.pi * 1.5)
BITE = 27.52                                      # the beak is shut
CLICK, TAKE, PLAY = 28.14, 28.98, 29.36           # the last wheel comes round, a stone leaves the bowl, it is played
HOP = (28.38, 28.7)                               # from the lock to the board
OPEN, SHUT = 0.58, 0.8                            # how far the claw is curled, around a thing and on it
LEFT, PACE = 26.9, 1.2                            # when the grandmaster got up and walked off, metres a second
DOOR = Vector((-17.6, 2.0, 0.0))                  # the hall's side door, where he is going


def _place(t):
    """(root, yaw, how far off the table he is, 0 to 1)."""
    over, air = seg(t, *HOP), math.sin(math.pi * lin(t, *HOP))
    (x, y, z), yaw = mix(AT_LOCK[0], AT_BOARD[0], over), mix(AT_LOCK[1], AT_BOARD[1], over)
    return (x, y, z + 0.15 * air), yaw, air


def _leave(master, legs, t):
    """He walks off toward the side door, his back to the table, not knowing what is being played."""
    start = Vector(TABLE) + Vector((-1.3, 0.62, 0))
    way = (DOOR - start).normalized()
    walked = PACE * max(t - LEFT, 0.0)
    swing = 0.2 * math.sin(walked / steps.STRIDE * math.pi)
    master.put(start + way * walked, math.atan2(way.x, -way.y), 0.03).look(0.0, 0.12)
    legs.walk(start, way, walked)
    master.arm(0, 0.15 - swing).arm(1, 0.15 + swing)


def _toward(target, place, pose):
    """The pose fields that bring the middle of the claw's tips to a world point. In the air he tucks the leg in."""
    (x, y, z), yaw, air = place
    tip = stochastic.pinch(stochastic.Pose(**pose | {"reach": (0.0, 0.0, 0.0), "grip": SHUT}))
    local = [v / stochastic.SCALE for v in (*writing.turned((target[0] - x, target[1] - y), -yaw), target[2] - z)]
    reach = (local[0] - tip[0], -(local[1] - tip[1]), local[2] - tip[2])
    return pose | {"reach": tuple(v * (1 - air) for v in reach)}


def _claw(t, table):
    """(world point of the claw's tips, how far it is curled)."""
    wheel, out = table.chest.wheel()
    grip = wheel + out * 0.007 + Vector((0, 0, 0.004 - 0.012 * seg(t, CLICK - 0.2, CLICK)))
    point = table.goban.point(table.goban.move) + Vector((0, 0, 0.005))
    away = wheel + out * 0.05 + Vector((0, 0, 0.06))
    keys = ((27.45, grip), (CLICK + 0.02, grip), (CLICK + 0.18, away), (TAKE - 0.22, table.bowl + Vector((-0.02, 0.02, 0.07))), (TAKE - 0.05, table.bowl + Vector((0, 0, 0.006))),
            (TAKE + 0.02, table.bowl + Vector((0, 0, 0.005))), (PLAY - 0.16, point + Vector((0.01, 0, 0.07))), (PLAY, point), (PLAY + 0.04, point), (PLAY + 0.14, point + Vector((0, 0, 0.03))),
            (PLAY + 0.45, point + Vector((0.06, -0.02, 0.09))), (30.88, point + Vector((0.07, -0.02, 0.09))))
    curl = OPEN + (SHUT - OPEN) * (seg(t, TAKE - 0.16, TAKE) * (1 - seg(t, PLAY + 0.03, PLAY + 0.2)))
    curl = mix(SHUT - 0.03, curl, seg(t, CLICK, CLICK + 0.15))
    return Vector(path(t, keys)), curl


def _stone(table, t):
    """The stone: in the bowl, in the claw, on the board."""
    if t < TAKE:
        return table.bowl
    if t < PLAY:
        return _claw(t, table)[0] - Vector((0, 0, 0.005))
    return table.goban.point(table.goban.move)


ON_HIM, ON_BOARD, ON_STOOL = (-5.22, -0.32, 1.04, -4.94, 0.0, 1.02, 46), (-5.53, 0.21, 1.09, -4.92, 0.58, 0.93, 28), (-5.12, 0.42, 1.0, -6.6, 0.8, 0.66, 22)
EYES = (((27.58, ON_HIM), (27.88, (-4.88, -0.31, 0.95, -5.0, 0.03, 0.82, 44)), (28.38, (-4.9, -0.4, 1.02, -4.99, 0.05, 0.84, 38)),
         (28.66, (-5.3, -0.28, 1.27, -4.95, 0.4, 0.9, 32)), (29.0, ON_BOARD)), ((29.78, ON_BOARD), (30.3, ON_STOOL)))


@shot("B5", 27.45, 30.88)
def b5(s):
    room.hall(s, "day", written=("scribble",))
    writing.bench()
    writing.lectern()
    table, master = Table(TABLE), Person("master")
    legs = steps.Legs(master)
    kit.lamp("SPOT", ((-11.6, 9.4, 6.6), (-5.9, 0.5, 0.4)), (6500, "#FFD6A0", 13))  # the sun, through the left window
    kit.lamp("AREA", ((-6.6, -1.6, 2.6), (-4.8, 0.6, 0.9)), (55, "#FFE3BE", 1.2))

    def show(t):
        spot, curl = _claw(t, table)
        place, look = _place(t), seg(t, 27.58, 27.85) * (1 - seg(t, 28.3, 28.5))
        away = seg(t, 28.55, 28.95)  # he plays with his head turned from the board and his eyes shut
        pose = vars(stochastic.POSES["writing"]) | {
            "posture": 0.3, "crest": 0.35 + 0.25 * away, "breath": 0.5 + 0.5 * math.sin(t * 1.8), "tail_lift": 0.2 * place[2], "grip": curl, "eye": 1 - seg(t, 28.5, 28.8),
            "foot_tip": 0.75 * seg(t, CLICK + 0.05, TAKE - 0.15), "jaw": 0.42 * (1 - seg(t, 27.45, BITE)), "fold": 1 - 0.4 * place[2], "crouch": 0.35 * math.sin(math.pi * lin(t, HOP[0] - 0.16, HOP[0] + 0.06)),
            "head_yaw": -0.05 + 0.25 * look + 1.38 * away, "head_pitch": 0.08 + 0.3 * look - 0.2 * away + 0.05 * pulse(t, PLAY, 5), "wear": ("medal",)}
        s.bird(t, at=place[0], yaw=place[1], **_toward(spot, place, pose))
        table.chest.show(t, CLICK)
        table.cup.show(t, 27.0)
        _leave(master, legs, t)
        s.put(table.goban.stone, _stone(table, t))
        *eye, x, y, z, lens = moves(t, *EYES)
        near = mix((-4.92, -0.08, 1.02), (-5.02, 0.02, 0.8), seg(t, 27.65, 27.9))
        near = mix(mix(near, (-4.95, 0.56, 0.92), seg(t, 28.5, 28.9)), (-5.57, 0.42, 0.77), seg(t, 29.9, 30.3))
        s.cam(eye, (x, y, z), lens, focus=near, fstop=9.0, shake=0.0008 * pulse(t, CLICK, 9) + 0.0008 * pulse(t, PLAY, 9), t=t)
    show.blur = [(27.44, 27.54, 8), (27.58, 27.95, 28), (28.1, 28.35, 20), (28.35, 29.0, 24), (29.0, 29.45, 12), (29.75, 29.85, 12), (29.85, 30.2, 32), (30.2, 30.45, 16)]
    return show
