"""Chorus 1, 60.05-64.71: the screens take his shape, and the dark goes out over the city from under his wing."""

import math

from mathutils import Vector

from . import city, flight, kit, landing, screens
from .clock import FPS, lin, mix, moves, pulse, seg, spring
from .registry import shot
from .tempo import BRING, EVERY, NATION, WATCH, chorus, cut, throb

HIM, AHEAD = flight.SPOT, math.pi          # where he landed, and the yaw that faces the city
WALLS = ((12.0, 90.0, 24.0), (-39.0, 90.0, 24.0), (39.0, 90.0, 28.0), (-66.0, 90.0, 22.0))   # low x, y, middle's height above the street
CHANGE = tuple(chorus(k) - 8 / FPS for k in (5, 6, 7, 7.5))  # the ring has narrowed to a slit on the beat


def _night(at):
    """Cold from in front of him, warm and pink from behind."""
    x, y, z = at
    kit.lamp("AREA", ((x - 1.0, y - 1.6, z + 0.9), (x, y, z + 0.3)), (26, "#6E8CFF", 0.6))
    kit.lamp("AREA", ((x + 1.6, y - 0.4, z + 0.8), (x, y, z + 0.3)), (34, "#FF6A9E", 0.5))
    kit.lamp("AREA", ((x - 1.4, y + 1.2, z + 1.0), (x, y, z + 0.3)), (40, "#FFB878", 0.5))


def _boards():
    return [screens.Screen(k, (x + 13.5, y, landing.GROUND + z)) for k, (x, y, z) in enumerate(WALLS)]


@shot("D1", 60.05, cut("D2"))
def d1(s):
    town = city.City(s, ground=landing.GROUND)
    landing.build()
    landing.Outside().show(dark=1.0)
    boards = _boards()
    _night(HIM)

    def show(t):
        town.show(t, pulse=throb(t))
        for board, start in zip(boards, CHANGE):
            board.show((t - start) * FPS)
        up = seg(t, 60.1, 60.5)
        beat = seg(t, chorus(7) - 0.12, chorus(7)) * (1 - seg(t, chorus(7) + 0.05, chorus(8)))
        s.bird(t, base="upright", yaw=AHEAD, at=HIM, posture=1.0, fold=mix(0.2, 0.0, up) + 0.3 * beat, crouch=0.1 * beat, crest=0.9, head_pitch=-0.12, tail_lift=0.1)
        near = seg(t, 60.05, cut("D2"))
        s.cam(HIM + Vector((0.3 - 0.2 * near, -1.85 + 0.25 * near, 0.09)), HIM + Vector((0.0, 4.0, 1.3)), 17, focus=HIM + Vector((0, 0, 0.3)), fstop=9.0,
              shake=0.01 * sum(pulse(t, chorus(k), 9) for k in (5, 6, 7)), t=t)
    return show


LEAP = 61.98
# how far up the avenue, and the logarithm of how high: in metres the curve would dip under the square before it climbs
RISE = ((LEAP, (0.0, 0.0)), (62.2, (0.2, 0.96)), (62.7, (5, 3.13)), (63.3, (9, 5.0)), (NATION, (4, 6.0)), (64.75, (-6, 6.33)))
BESIDE = ((LEAP, (-0.4, -0.78, 0.09)), (62.5, (-0.3, -1.3, 0.35)), (63.3, (0, -2.0, 1.7)), (NATION, (0, -1.6, 3.0)), (64.75, (0, -1.6, 3.2)))
STROKES = (LEAP + 0.12, 62.57, 63.0, 63.4)


def _dark(t):
    """The blackout's clock: the avenue on "bring down", the wings whole on "nation", everything as the line ends."""
    return 0.4 * lin(t, BRING, EVERY) ** 1.2 + 0.62 * lin(t, EVERY, NATION + 0.12) + 0.7 * lin(t, 64.22, 64.62) ** 2


def _climb(t):
    """His pose: he coils, leaps, beats his wings up, and holds them open over the dark that has their shape."""
    coil = seg(t, WATCH, 61.75) * (1 - seg(t, LEAP, LEAP + 0.1))
    beats = sum(math.sin(math.pi * lin(t, at, at + 0.34)) ** 2 for at in STROKES)
    held = min(spring(t, 63.5, 9), 1.0)
    return {"fold": 0.12 * coil + 0.5 * min(beats, 1.0) * (1 - held), "crouch": 0.6 * coil, "crest": 0.9, "head_pitch": 0.35 * seg(t, 62.5, 63.4),
            "lean": 0.45 * seg(t, LEAP, LEAP + 0.3) * (1 - 0.4 * seg(t, 63.4, 64.0)), "tail_lift": 0.3 * seg(t, LEAP, LEAP + 0.3)}


@shot("D2", cut("D2"), cut("D3"))
def d2(s):
    town = city.City(s, ground=landing.GROUND)
    landing.build()
    landing.Outside().show(dark=1.0)
    boards = _boards()
    lamps = [(kit.lamp("POINT", ((0, 0, 0), (0, 0, 0)), (power, code, 0.4)), Vector(off)) for power, code, off in
             ((55, "#FF6A9E", (1.2, -0.3, 0.8)), (60, "#6E8CFF", (-1.2, -0.7, 1.0)), (34, "#FFC07A", (0.2, 1.1, 0.7)))]
    s.camera.data.clip_start, s.camera.data.clip_end = 0.05, 9000

    def show(t):
        town.show(t, dark=_dark(t), pulse=throb(t) * (1 - seg(t, 62.4, 62.6)))
        for board in boards:
            board.show(screens.LAST, 1 - seg(t, BRING + 0.08, BRING + 0.14))
        along, high = moves(t, RISE)
        here = HIM + Vector((0, along, math.exp(high) - 1))
        s.bird(t, base="upright", yaw=AHEAD, at=here, **_climb(t))
        for lamp, off in lamps:
            lamp.location = here + off
        gone = seg(t, LEAP, 63.2)
        aim = (here + Vector((0.1, 0.5, 0.42))).lerp(Vector((0, 520, landing.GROUND + 10)), seg(t, 62.4, 63.6))
        s.cam(here + Vector(moves(t, BESIDE)), aim, mix(15, 19, gone), focus=here + Vector((0, 0, 0.3)), fstop=mix(5.6, 16.0, gone), shake=0.02 * pulse(t, NATION, 7), t=t)
    show.blur = [(61.95, 62.6, 24), (62.6, 63.9, 12)]
    return show
