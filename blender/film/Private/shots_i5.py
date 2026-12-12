"""Bridge, "I tilt my head slow, then I flip the stage": his head tips, every eye in the hall tips with it, and the hall turns round."""

import math

from mathutils import Vector

from . import armful, captive, lair, revolve
from .clock import lin, mix, pulse, seg
from .people import Person
from .registry import shot
from .tempo_bridge import DROP, FLIP, FLIPS, HEAVY, SLOW, STAGE, TILT, TILTS, beat, count

ANGLE = 0.46                                # how far his head tips
STAND = Vector((0.12, 2.7, 0.0))            # the Chief, on the lift
TURN = (FLIPS + 0.1, STAGE)                 # the hall turns; it docks on "stage"
FLIGHT = (DROP + 0.28, HEAVY + 0.02)
RIM = Vector((-captive.PERCH.x, -captive.PERCH.y, 0.0))
SINK = (DROP, HEAVY + 0.25)


def tipped(t):
    """How far his head has tipped, 0 to 1. Slow, and over on "slow"."""
    return seg(t, TILT, SLOW + 0.12)


def echoed(t):
    """The drones do what he did exactly one beat before."""
    k = count(t) - 1
    return tipped(t - (t - beat(k)))


def turned(t):
    """How far round the hall is. It starts gently, is fastest on "flip", and stops dead with one small rebound."""
    x = lin(t, *TURN)
    late = max(t - STAGE, 0.0)
    return -math.pi * (x * x * (3 - 2 * x) + 0.012 * math.exp(-7 * late) * math.sin(24 * late))


def sunk(t):
    x = lin(t, *SINK)
    return x * x * (3 - 2 * x)


@shot("I5", TILTS, FLIPS)
def i5(s):
    set_ = lair.Lair(s)
    s.camera.data.clip_start = 0.02

    def show(t):
        set_.open_door(t)
        set_.eyes(ANGLE * echoed(t))
        set_.king(t, head_tilt=ANGLE * tipped(t), eye=mix(0.7, 0.62, tipped(t)))
        x = seg(t, TILTS, FLIPS + 0.3)
        s.cam((mix(0.5, 0.42, x), 2.05, 1.5), (mix(0.15, 0.08, x), 0, mix(1.52, 1.48, x)), mix(46, 70, x), focus=(0, 0.1, 1.45), fstop=14.0)
    return show


def flying(t):
    """His way from the throne to the rim, while the Chief goes down: place, pose. The wings open once they are clear of the arms."""
    x = lin(t, *FLIGHT)
    spot = Vector((0, 0, lair.SEAT + 0.0015)).lerp(RIM, x) + Vector((0, 0, 0.55 * 4 * x * (1 - x) * 0.5))
    out = seg(x, 0.2, 0.4) * (1 - seg(x, 0.8, 1.0))
    return {"at": spot, "yaw": lair.YAW + captive.FACING * seg(x, 0.2, 0.9), "sit": 1 - seg(t, FLIGHT[0] - 0.12, FLIGHT[0] + 0.05), "lean": 0.35 * out, "fold": 1 - out * (0.72 + 0.16 * math.cos((t - FLIGHT[0]) * 30)),
            "crouch": 0.5 * seg(t, FLIGHT[0] - 0.16, FLIGHT[0] - 0.04) * (1 - seg(t, FLIGHT[0] - 0.04, FLIGHT[0] + 0.06)), "tail_lift": 0.3 * out - 0.1 * (1 - x), "head_pitch": 0.04 + 0.35 * x}


def chief_in_the_turn(person, t):
    """He sways against the turn, finds his feet, pulls himself straight, and is lowered."""
    floor = -revolve.DEEP * sunk(t)
    going = seg(t, TURN[0], TURN[0] + 0.25) * (1 - seg(t, STAGE - 0.05, STAGE + 0.1))
    tip = 0.1 * going + 0.14 * lair.stumble(t, STAGE)
    person.put(STAND + Vector((0, 0, floor)), 0.05, lean=0.05 * going)
    person.root.rotation_euler.y = tip
    person.arm(0, 0.25 + 0.5 * going, 0.5 * going).arm(1, 0.25 + 0.4 * going, 0.6 * going)
    down = seg(t, SINK[0] + 0.1, SINK[0] + 0.4)
    person.look(0.4 * going + 0.25 * down, 0.1 + 0.35 * down).glance(0, -0.4 * down).mood(mix(-0.8, 0.4, going) * (1 - 0.5 * down), -0.3).speak(0.0)


@shot("I5B", FLIPS, HEAVY)
def i5b(s):
    set_, person, papers = lair.Lair(s), Person("chief"), armful.Armful()

    def show(t):
        set_.open_door(t)
        set_.eyes(ANGLE)
        set_.hall.turn(turned(t))
        papers.show(t).sink(set_.floor.sink(sunk(t)))
        set_.king(t, head_tilt=ANGLE * (1 - seg(t, STAGE + 0.5, STAGE + 1.0)), **flying(t))
        chief_in_the_turn(person, t)
        s.cam((3.0, 2.5, 1.6), (0, 1.3, 1.2), 25, focus=(0, 0.6, 1.4), fstop=8.0, shake=0.02 * pulse(t, STAGE, 7), t=t)
    show.blur = [(FLIP - 0.4, STAGE + 0.05, 24)]
    return show
