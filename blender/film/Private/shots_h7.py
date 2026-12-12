"""Chorus 2: "Keep swearing it's a trick, yeah, you never saw the sting". His beak, and the beak it stands in."""

import math

import numpy as np
import stochastic
from mathutils import Vector

from . import city, finish, kit, likeness
from .build import Build
from .clock import lin, mix, path, pulse, seg
from .registry import shot
from .tempo4 import BITE, JUST, KEEP, NEVER, STING, TRICK

INK = 0.9
SCALE, SIZE, TURN = 30.0, 0.5, math.radians(62)          # metres per model metre of the great head; a drone's width; it shows us its side
GULLET = Vector((0.0, -0.214, -0.102))                  # the place of the great head, in its own head's space, that is on him: between the mandibles
OPEN = ((KEEP - 0.5, (0.03,)), (153.9, (0.06,)), (155.3, (0.4,)), (STING, (0.44,)), (BITE - 0.07, (0.5,)), (BITE, (0.0,)))
CLEAR = 0.32                                             # metres the drones keep from him and from what he stands on
AWAY = (TRICK + 0.1, NEVER + 0.4)                        # the lens backs away
BEAK = Vector((0.049, -0.024, 0.402))                    # what D7's frame looks at: just behind the tip of his beak
NEAR, FAR = 0.216, 21.5                                  # how far it is from his beak, before and after


def jaw(t):
    return path(t, OPEN)[0] if t < BITE else 0.0     # the curve would overshoot the last key


def great(t):
    """The great head's pose: its beak does what his does, further."""
    back = seg(t, STING - 0.05, STING + 0.12) * (1 - lin(t, BITE - 0.07, BITE))
    return stochastic.Pose(dark=1.0, crest=-1.0, eye=0.45, jaw=2.0 * jaw(t), head_pitch=-0.1 - 0.07 * back, wear=("crown",))


class Head:
    """A head of drones as tall as a building, its mouth round him."""

    def __init__(self):
        view = {"only": ("head",), "fine": 1.5, "solid": True, "seen": (math.sin(-TURN), -math.cos(TURN), 0.0)}
        drawn = likeness.Likeness(great(BITE), **view)
        skull = next(p for p in stochastic.anatomy(great(BITE))[1] if p.name == "skull")
        self._drawn, self._origin = drawn, np.array(skull.centre) + np.array(GULLET)
        self._kept = np.ones(len(drawn.tones), bool)
        clear = [self._room(self.at(t)) for t in np.linspace(STING, BITE, 12)] + [self._way(self.at(t)) for t in np.linspace(*AWAY, 12)]
        self._kept = np.all(clear, axis=0)
        drawn.tones = [tone for tone, kept in zip(drawn.tones, self._kept) if kept]
        self._flock = likeness.Flock(drawn, SIZE)

    @staticmethod
    def _room(points):
        """Which drones are out of his way, and out of the rod's."""
        rod = np.hypot(points[:, 0], points[:, 1]) + 100 * (points[:, 2] > 0.6)
        return (rod > CLEAR) & (np.linalg.norm(points - [0, 0, 0.3], axis=1) > 2 * CLEAR)

    @staticmethod
    def _way(points):
        """Which are out of the lens's way, while it backs off through them."""
        return np.hypot(points[:, 0] + 0.02, points[:, 2] - 0.4) + 100 * (points[:, 1] > 0.5) > 1.5 * CLEAR

    def at(self, t):
        points = likeness.placed(self._drawn.at(great(t)) - self._origin, (0, 0, 0.1), (SCALE, TURN, 0.0))[self._kept]
        return points + 0.03 * np.sin(1.3 * t + np.arange(len(points)))[:, None]

    def show(self, t, power):
        self._flock.show(self.at(t), power)


def _perch():
    """The tip of a spire, on a tower that reaches down to the streets."""
    steel, stone = kit.brass(), finish.plaster("#2A2638")
    Build().ball((0, 0, -0.09), (0.1, 0.1, 0.09), steel).tube([(0, 0, -0.1), (0, 0, -9.0), (0, 0, -16)], [0.025, 0.09, 0.4], steel).tube([(0, 0, -0.022), (0, 0, -0.0005)], 0.085, steel).obj("finial")
    Build().box((0, 0, -60), (9, 9, 88), stone).box((0, 0, -15.6), (4, 4, 1.4), stone).obj("spire_tower")


def _lamps(head):
    for off, power, code, size in (((-0.5, -0.35, 0.35), 5.5, "#FFC27A", 0.25), ((0.6, -0.2, 0.1), 6.0, "#7F9CFF", 0.3), ((0.4, 0.5, 0.5), 9.0, "#FF6A9E", 0.3), ((-0.6, 0.4, 0.5), 7.0, "#8FA6FF", 0.3)):
        yield kit.lamp("AREA", (head + Vector(off), head), (power, code, size)), power


def _pose(s, t):
    back, hit = seg(t, 155.2, STING) * (1 - lin(t, BITE - 0.09, BITE)), lin(t, BITE - 0.09, BITE) ** 2
    s.bird(t, base="upright", yaw=0.5, lean=0.16 * hit - 0.04 * back, crest=-1.0, dark=INK, jaw=jaw(t), head_yaw=-0.12, eye=0.5 + 0.12 * hit, brow=1.0, crouch=0.15 * back,
           head_pitch=-0.05 - 0.2 * seg(t, 154.4, 155.6) * (1 - hit) + 0.1 * hit, fold=1 - seg(t, 154.9, 155.8) * (1 - hit), breath=0.5 + 0.5 * math.sin(2 * t))


def lens_at(t):
    """(eye, aim, focal length): from his beak straight back, its distance keyed as a logarithm."""
    share = lin(t, *AWAY)
    share = share * share * share * (share * (6 * share - 15) + 10)
    far = NEAR * (FAR / NEAR) ** share
    way = Vector((0.213, -0.949, -0.24)).lerp(Vector((0.0, -1.0, -0.01)), min(far / 2, 1.0)).normalized()
    return BEAK + way * far, BEAK.lerp(Vector((-4.4, 0, 3.1)), min(far / FAR, 1.0)), mix(33, 22, min(far / 6, 1.0))


@shot("H7", KEEP, JUST)
def h7(s):
    town = city.City(s, ground=-104.0)
    town.show(0.0, dark=1.7)
    s.air("#1E2352", 0.35)
    s.camera.data.clip_start = 0.02
    head, lamps = Head(), list(_lamps(Vector((0.0, 0.0, 0.4))))
    _perch()
    glow = kit.lamp("AREA", ((2.5, -6, 3), (0, 0, 0)), (0, "#FFB060", 4))

    def show(t):
        _pose(s, t)
        on, gone = seg(t, 154.75, 155.5), seg(t, BITE - 0.03, BITE + 0.02)
        head.show(t, 0.9 * on + 0.8 * pulse(t, BITE, 5))
        for lamp, power in lamps:
            lamp.data.energy = power * (1 - gone)
        glow.data.energy = 160 * on
        eye, aim, lens = lens_at(t)
        s.cam(eye, aim, lens, focus=(0, -0.05, 0.4), fstop=mix(11.0, 22.0, lin(t, *AWAY)), shake=0.25 * pulse(t, BITE, 8), t=t)
    show.blur = [(AWAY[0], AWAY[1], 12), (BITE - 0.1, BITE + 0.1, 24)]
    return show
