"""Verse 2, Wednesday: the bunker. F5 and F6 are one take from a locked camera; only its focus moves."""

import math

from mathutils import Vector

from . import bunker, casting, holding, tempo2
from .clock import lin, mix, seg
from .registry import shot

EYE, AIM, LENS = (-0.62, -2.0, 1.4), (0.06, 1.6, 1.07), 31
FACES = Vector((0.2, 1.68, 1.6))
SLAMS = (0.0, 4.0)                    # beats of line 4 the palm lands on: "hacked" 105.20, "tight" 106.88
LET_GO = (1.1, 7.4)                   # and those the switch is let up after them
WAVE, RACK = (10.2, 12.2), (11.4, 12.8)   # the flick is widest on "glitch", 109.82
GLANCES = ((1.7, 2.8), (4.8, 5.9))    # the others look at each other in both pauses
PRESS = 0.35                          # the heel of his fingers is on the switch: at the palm, the cuff cuts the cap
AHEAD, DOWN = Vector((0.0, -1.0, 0.0)), Vector((0.0, 0.0, -1.0))
LEANT = Vector((0.0, -0.9, -0.42))    # fingers of a hand that rests on its fingertips, so its forearm clears the console


def beats_in(t):
    """Beats since line 4's downbeat. F5 runs from -1 to 6.45, F6 to 14.98."""
    return (t - tempo2.at(4)) / tempo2.BEAT


def palm(b):
    """How far the palm is over the released switch, in metres. Below 0 it pushes it."""
    over = 0.055
    for hit, free in zip(SLAMS, LET_GO):
        if b < hit - 1.0:
            break
        up = mix(over, 0.27, seg(b, hit - 0.95, hit - 0.3))
        over = mix(up, -bunker.TRAVEL, lin(b, hit - 0.26, hit) ** 2)
        over = mix(over, 0.055, seg(b, free, free + 0.7))
    return over


class Take:
    def __init__(self, s):
        self._s = s
        s.air("#3A4452", 0.5)
        self._room = bunker.Bunker()
        spots = (((-0.72, 1.82, 0), 0.22), ((0.24, 1.70, 0), -0.04), ((1.2, 1.84, 0), -0.26))
        self._crew = [bunker.Officer(who).put(*spot) for who, spot in enumerate(spots)]

    def show(self, t):
        b = beats_in(t)
        self._slam(b)
        self._wave(b)
        self._others(b)
        for i, person in enumerate(self._crew):
            person.speak(casting.talk(t, i) * self._shouting(b, i)).mood(-0.25 * (i == 1) + 0.15 * (i != 1))
        x = seg(b, *RACK)
        focus = FACES.lerp(bunker.CUT + Vector((0, -0.02, 0)), x)
        self._s.cam(EYE, AIM, LENS, focus=focus, fstop=mix(0.75, 1.1, x))

    def _shouting(self, b, i):
        return seg(b, 6.4 + 0.25 * i, 6.9 + 0.25 * i)

    def _slam(self, b):
        """The middle one's right palm: on the switch, then on the console."""
        person, over = self._crew[1], palm(b)
        hit = sum(math.exp(-4 * (b - k)) * lin(b, k, k + 0.1) for k in SLAMS if b >= k)
        puzzled = seg(b, 1.0, 1.7) * (1 - seg(b, 2.7, 3.3))
        person.put((0.24, 1.70, 0), -0.04, 0.05 + 0.05 * hit)
        aside = seg(b, 4.7, 5.3) * (1 - seg(b, 5.9, 6.4))
        person.look(0.5 * puzzled - 0.45 * aside - 0.2 * seg(b, 6.0, 6.7), 0.3 * (1 - seg(b, 5.8, 6.4)) * (1 - puzzled) - 0.02)
        away = seg(b, 7.6, 8.5)
        rest = self._rest(-0.02, 1.16)
        arc = (1 - away) * over + 0.1 * math.sin(math.pi * away)
        self._room.press(max(-over, 0.0))
        self._hand(1, self._room.top.lerp(rest, away) + Vector((0, 0, arc)), side=0, tips=mix(PRESS, 1.0, away))

    def _wave(self, b):
        """One dismissive flick of the middle one's left hand, and back to the console."""
        lift = seg(b, WAVE[0] - 0.8, WAVE[0]) * (1 - seg(b, WAVE[1] - 0.1, WAVE[1] + 0.9))
        flick = math.sin(math.pi * lin(b, WAVE[0], WAVE[1] - 0.4)) ** 2
        rest = self._rest(0.46, 1.16)
        spot = rest.lerp(Vector((0.62, 1.34, 1.36)), lift) + Vector((0.09, -0.03, -0.05)) * flick
        way = LEANT.lerp(Vector((0.1 + 0.8 * flick, -0.35, 1.0 - 0.55 * flick)), lift)
        self._hand(1, spot, side=1, tips=1 - lift, way=way, pole=(0.9 - 0.5 * lift, 0.3, 0.1 - 1.0 * lift), palm=DOWN.lerp(Vector((-0.1, -1.0, -0.25)), lift))

    def _hand(self, who, spot, **how):
        """Puts a hand on a world point. how: side; tips (1 its fingertips, 0 its palm); way, palm, pole as Person.reach()."""
        side, tips = how.pop("side"), how.pop("tips", 1.0)
        grip = Vector(holding.PALM).lerp(Vector(holding.TIP), tips)
        out = -0.9 if side == 0 else 0.9
        how = {"way": AHEAD.lerp(LEANT, tips), "palm": DOWN, "pole": (out, 0.3, 0.1)} | how
        self._crew[who].bring(side, spot, grip, hand="flat", **how)

    def _rest(self, x, y):
        return Vector((x, y, self._room.counter + 0.001))

    def _others(self, b):
        """They watch the switch, then each other, then shout at the glass, hands on the console."""
        for who, x, sign in ((0, -0.6, 1), (2, 1.06, -1)):
            person, loud = self._crew[who], self._shouting(b, who)
            nod = 0.06 * math.sin(b * 2.6 + who * 1.7) * loud
            glance = sum(seg(b, start, start + 0.6) * (1 - seg(b, stop, stop + 0.5)) for start, stop in GLANCES)
            turn = mix(0.35, -0.22 if who == 0 else 0.18, loud) + 0.3 * glance
            person.look(sign * turn, 0.22 * (1 - loud) * (1 - glance) + nod)
            for side, dx in ((0, -0.16), (1, 0.16)):
                self._hand(who, self._rest(x + dx, 1.25), side=side)


@shot("F5", tempo2.cut(4), tempo2.cut(5))
def f5(s):
    return Take(s).show


@shot("F6", tempo2.cut(5), tempo2.cut(6))
def f6(s):
    return Take(s).show
