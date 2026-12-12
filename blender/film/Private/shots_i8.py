"""Bridge, "Snap the brass lock shut with a wicked grin": from inside, over the lock, then up to his face."""

import math

import stochastic
from mathutils import Vector

from . import captive, clawing, kit
from .clock import lin, mix, pulse, seg
from .registry import shot
from .tempo_bridge import GOOD, GRIN, SHUT, SNAP, beat

TAPS = (beat(297), beat(298) - 0.02)
CLOSES = (SHUT - 0.5, SHUT + 0.14)                              # the shackle swings home, and clicks on the vowel of "shut"


def shackle(t):
    """0 open, 0.7 swung home, 1 shut. The last part is a snap."""
    return 0.7 * seg(t, CLOSES[0], SHUT - 0.02) + 0.3 * lin(t, SHUT + 0.06, CLOSES[1]) ** 2


def target(set_, t):
    """Where the claw's tips are wanted, and how far the leg is tucked back in."""
    away = 1 - seg(t, SNAP + 0.05, CLOSES[0] - 0.05)
    tap = sum(seg(t, when - 0.22, when - 0.1) * (1 - lin(t, when - 0.1, when) ** 2) for when in TAPS)
    off = seg(t, CLOSES[1] + 0.1, CLOSES[1] + 0.4) * (1 - seg(t, TAPS[0] - 0.4, TAPS[0] - 0.2))
    return set_.cage.claw_at + Vector((0, 0, 0.004 + 0.03 * tap + 0.02 * off)), 0.75 * away


def him(set_, t):
    """Hunched over the edge, so that a leg of its own length reaches the lock."""
    spot, air = target(set_, t)
    up = seg(t, SHUT + 0.25, GRIN)
    pose = vars(stochastic.POSES["writing"]) | {
        "posture": 0.3, "brow": 1.0, "dark": 0.97, "crest": mix(0.3, 0.75, up), "eye": mix(0.62, 0.5, up), "breath": 0.5 + 0.4 * math.sin(2.1 * t), "grip": clawing.SHUT,
        "foot_tip": 0.3, "fold": 0.97, "grin": seg(t, GRIN - 0.12, GRIN + 0.16), "head_pitch": mix(0.55, 0.25, up), "head_yaw": mix(0.25, 0.0, up),
        "head_tilt": 0.14 * up, "tail_lift": 0.1, "wear": ()}
    set_.lair.s.bird(t, at=captive.PERCH, yaw=captive.FACING, **clawing.toward(spot, (captive.PERCH, captive.FACING, air), pose))


@shot("I8", SNAP, GOOD)
def i8(s):
    set_ = captive.Captive(s)
    s.camera.data.clip_start = 0.01
    kit.lamp("AREA", ((-0.75, -2.35, 0.75), (-0.36, -1.85, 0.3)), (2.6, "#FFD9A0", 0.2))
    kit.lamp("AREA", ((0.25, -1.3, 0.8), (-0.36, -1.85, 0.3)), (5, "#7F9CFF", 0.25))
    kit.lamp("AREA", ((-0.02, -2.5, 0.42), (-0.33, -2.0, 0.14)), (1.3, "#FFD9A0", 0.12))

    def show(t):
        set_.show(t)
        set_.cage.shackle(shackle(t))
        set_.lair.eyes(0.0)
        set_.person.show(False)
        him(set_, t)
        up = seg(t, SHUT + 0.3, GRIN - 0.05)
        lock, face = Vector((-0.325, -2.0, 0.145)), captive.PERCH + Vector((0.02, -0.1, 0.31))
        eye = Vector((-0.2, -2.47, 0.24)).lerp(Vector((-0.35, -2.5, 0.25)), up)
        aim = lock.lerp(face, up)
        s.cam(eye, aim, mix(58, 36, up), focus=lock.lerp(face, up), fstop=mix(5.6, 4.0, up), shake=0.0015 * pulse(t, CLOSES[1], 9), t=t)
    show.blur = [(SHUT, SHUT + 0.2, 8)]
    return show
