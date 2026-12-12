"""Intro, 0.00-8.59: the chalk, and the room that has gone dead. A1 and A2 are one unbroken camera."""

import math
import random

from mathutils import Vector

from . import casting, drawing, kit, room, writing
from .build import Build
from .clock import FPS, lin, mix, path, pulse, seg
from .registry import shot

CHALK = "#F6F2E6"
KEYS = ((0.0, (0.33, 0.28)), (0.5, (0.53, 0.36)), (1.15, (0.85, 0.72)), (1.6, (0.45, 0.64)), (2.05, (0.65, 0.5)),
        (2.6, (0.93, 0.27)), (3.45, (1.05, 0.22)))  # what the camera follows, in the chart's units
UNIT = drawing.SCALE


def _close(t):
    """The close-up camera: (eye, target, lens). It looks along the board from his left, so the claw comes in from the right."""
    x, z = drawing.spot(*path(t, KEYS))
    return (x - 1.12 * UNIT, drawing.FACE - 1.09 * UNIT, z + 0.17 * UNIT), (x + 0.035 * UNIT, drawing.FACE, z + 0.005 * UNIT), 82


class Dust:
    """Chalk that falls from the tip while it writes. Every grain is a function of song time."""

    def __init__(self, count=70):
        dice, chalk = random.Random(5), kit.mat(CHALK, rough=1.0)
        spans = ((drawing.START, drawing.RISE_END), (drawing.SAG_START, drawing.SAG_END))
        self._grains = []
        for k in range(count):
            low, high = spans[k % 2]
            grain = Build().ball((0, 0, 0), (0.0003 + 0.0004 * dice.random() ** 2,) * 3, chalk, sides=8).obj("dust")
            self._grains.append((grain, low + (high - low) * dice.random(), dice.uniform(-0.09, 0.09), dice.uniform(0.02, 0.1)))

    def show(self, s, t):
        for grain, born, drift, out in self._grains:
            age = t - born
            x, y, z = writing.target(born)
            s.put(grain, Vector((x, y, z)) + UNIT * Vector((drift * age, -0.01 - out * age, -(0.06 + 2.5 * out) * age - (0.6 + 9 * abs(drift)) * age * age)), shown=0 <= age < 0.7)


def _set(s):
    _, slate = room.hall(s, "day", written=True)
    writing.bench()
    writing.lectern()
    writing.wash()
    rake = kit.lamp("AREA", ((-3.1, 3.3, 2.5), (-1.0, 5.0, 1.4)), (16, "#FFE0B8", 0.5))
    kit.lamp("SPOT", ((-2.2, 1.0, 5.6), (-0.75, 4.85, 1.2)), (420, "#FFE3BE", 9))  # on him, so he reads from the back rows
    return slate, rake


@shot("A1", 0.0, 3.45)
def a1(s):
    (slate, rake), dust = _set(s), Dust()

    def show(t):
        slate.chart(t * FPS)
        root, yaw, pose = writing.reaching(writing.target(t), {})
        s.bird(t, at=root, yaw=yaw, **pose)
        dust.show(s, t)
        rake.data.energy = 16 * seg(t, 0, 0.4)
        eye, target, lens = _close(t)
        s.cam(eye, target, lens, shake=0.006 * UNIT * pulse(t, drawing.TAP, 9), t=t, focus=writing.target(t), fstop=3.2 / UNIT)
    show.blur = [(1.12, 1.6, 10)]
    return show


FACE = (-0.72, 4.8, 1.31)  # where his head is
CAMERA = ((3.45, (*_close(3.45)[0], *_close(3.45)[1], 82)), (4.35, (-1.42, 4.5, 1.36, -0.74, 4.87, 1.22, 58)),
          (5.45, (-1.26, 4.28, 1.38, -0.72, 4.8, 1.33, 58)), (6.15, (-1.2, 4.08, 1.42, -0.72, 4.8, 1.33, 56)),
          (6.65, (-1.0, 2.8, 1.75, -0.6, 4.8, 1.4, 50)), (7.2, (-0.4, -1.6, 2.4, -0.1, 4.8, 1.5, 44)),
          (8.59, (0.0, -10.5, 2.75, 1.15, 4.8, 0.65, 40)))
TURN = (4.75, 5.55)  # he turns from the board to the room


def _turning(t):
    """(yaw, share of the turn). He anticipates with a small wind-up the other way."""
    x = seg(t, *TURN)
    last = writing.FACING
    return last - 0.07 * math.sin(math.pi * lin(t, TURN[0] - 0.22, TURN[0] + 0.1)) + (math.pi * 1.5 - 0.1 - last) * x, x


@shot("A2", 3.45, 8.59)
def a2(s):
    slate, _ = _set(s)
    slate.chart(drawing.END * FPS)
    casting.audience(range(room.ROWS))
    hold = writing.reaching(writing.target(drawing.END), {})[2]

    def show(t):
        yaw, turned = _turning(t)
        off = seg(t, 3.6, 4.5)
        pose = hold | {"reach": tuple(v * (1 - off) for v in hold["reach"]), "foot_turn": writing.FOOT_TURN * (1 - off)}
        hop = math.sin(math.pi * lin(t, TURN[0] + 0.12, TURN[1] - 0.1))
        glance = seg(t, 4.3, 4.75)
        pose |= {"head_yaw": mix(0.65 + 0.2 * glance, 0.95, turned), "head_pitch": 0.1 - 0.26 * seg(t, 5.5, 6.2), "head_tilt": 0.16 * seg(t, 6.1, 6.8),
                 "crouch": 0.16 * math.sin(math.pi * lin(t, TURN[0] - 0.2, TURN[0] + 0.25)), "tail_sway": -0.35 * math.sin(math.pi * lin(t, *TURN)),
                 "tail_lift": 0.15 * math.sin(math.pi * lin(t, *TURN)), "breath": 0.5 + 0.5 * math.sin(t * 1.6), "crest": 0.35 + 0.3 * seg(t, 5.4, 5.8)}
        x, y, z = writing.standing(yaw)
        s.bird(t, at=(x, y, z + 0.02 * hop), yaw=yaw, **pose)
        *eye, tx, ty, tz, lens = path(t, CAMERA)
        s.cam(eye, (tx, ty, tz), lens, focus=mix(writing.target(3.45), FACE, seg(t, 3.9, 4.8)), fstop=3.2 / UNIT)
    show.blur = [(5.8, 8.3, 8)]
    return show
