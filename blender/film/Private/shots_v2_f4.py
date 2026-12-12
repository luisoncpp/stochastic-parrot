"""Verse 2, Tuesday: the pundit explains it by candlelight. Behind him a parked drone wakes."""

import math

from . import kit, rooftops, studio
from .clock import mix, seg, talk
from .people import Person
from .registry import shot
from .tempo2 import at, cut

LINE = 3
BLINKS = tuple(at(LINE, beat) for beat in (3, 4, 5.5))   # "HE doesn't KNOW what he DID": 103.09, 103.51, 104.14
SPIN, LIFT = at(LINE, 3.1), (at(LINE, 4), at(LINE, 5.7))
RISE = 0.72  # metres: off the roof, until it stands against the sky
OFF, ON, LIT = 0.6, 16.0, 11.0


def lit(t):
    """The red light's strength: steady, then a flash on each stressed word. After the last one it stays lit: it is awake."""
    if t < BLINKS[0]:
        return 5.0
    since = t - max(b for b in BLINKS if b <= t)
    return mix(ON, LIT if t >= BLINKS[-1] else OFF, seg(since, 0.08, 0.28))


def turned(t):
    """Radians the rotors have gone round: they spin up, to 21.6 a second."""
    x = max(t - SPIN, 0.0)
    return 9 * x * x if x < 1.2 else 12.96 + 21.6 * (x - 1.2)


def risen(t):
    return (RISE + 0.012 * math.sin(t * 5)) * seg(t, *LIFT)


def _explains(person, t):
    """Calm: one hand opens and turns over above the desk, the other rests on it."""
    x, (px, py, _) = t - at(LINE), studio.SEAT
    person.look(0.05 + 0.1 * math.sin(x * 1.5), 0.03 + 0.035 * math.sin(x * 3.1), 0.04 * math.sin(x * 1.9)).glance(0.1 * math.sin(x * 1.3), 0)
    person.speak(0.75 * talk(t, 2)).mood(0.45 + 0.25 * math.sin(x * 2.1), 0.1)
    beat = 0.5 + 0.5 * math.sin(x * 4.2)
    person.reach(0, (px - 0.27, py - 0.4, studio.DESK + 0.17 + 0.07 * beat), way=(0.25, -0.9, 0.35 + 0.2 * beat),
                 palm=(0.75, 0.1, 0.55), pole=(-0.7, 0.4, -0.8))
    person.reach(1, (px + 0.2, py - 0.36, studio.DESK + 0.062), way=(-0.5, -0.85, 0.0), palm=(0, 0, -1), pole=(0.7, 0.4, -0.7))


@shot("F4", cut(LINE), cut(LINE + 1))
def f4(s):
    drones = rooftops.build(s)
    candle = studio.build()
    hero = drones[rooftops.HERO]
    x, y, z = hero.ground
    red = hero.lamp.data.materials[0]
    spill = kit.lamp("POINT", ((x, y - 0.3, z + 0.16), (0, 0, 0)), (1, "#FF2A34", 0.04))
    pundit = Person(4, "sit").put(studio.SEAT, 0.12)

    def show(t):
        _explains(pundit, t)
        candle.show(t)
        hero.wake(turned(t), risen(t))
        kit.glow_level(red, lit(t))
        spill.data.energy, spill.location.z = 0.5 * lit(t), z + 0.16 + risen(t)
        s.cam((0.08, -2.35, 1.3), (0.05, 1.5, 1.14), 50, focus=(-0.42, 0.4, 1.2), fstop=7.0)
    show.blur = ((SPIN, cut(LINE + 1), 16),)
    return show
