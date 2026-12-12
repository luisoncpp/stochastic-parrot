"""Build-up: "Hands up! Cameras rolling on the throne!". The lens leaves between two bars and goes up over the rows: the whole hall gives itself up."""

import math

from mathutils import Vector

from . import j12, kit, people, shots_j1
from .arena import plan
from .clock import lin, mix, path, pulse, seg
from .registry import shot
from .tempo5 import CAMERAS, J2, J3, THRONE_WORD, UP, beat, count

BEYOND = J2 + 0.16                                # the lens is clear of the bars
OVER = ((2.1, 0.75), (6.1, 2.8), (7.3, 3.5), (9.1, 4.5), (9.8, 4.85))      # metres from the cage's axis and height, after the bars
WHEN = (BEYOND + 0.07, UP, CAMERAS, THRONE_WORD, J3 + 0.5)
TOWARD = -2.78                                    # his yaw toward the throne
END = Vector((0.35, 0, 0))                        # where it comes out sideways
ALONE = 0.1                                       # it goes straight out until this far past the bars


def eye(out, t):
    """Where the lens is: straight out between the bars, then up over the rows."""
    straight = shots_j1.lens(out, J2)[0]
    gate = j12.along(out, plan.CAGE[1] + ALONE, 0.26)
    if t <= J2:
        return straight
    start = ((J2, (shots_j1.NEAR, straight.z)), (BEYOND, (plan.CAGE[1] + ALONE, gate.z)))
    share, high = path(t, start + tuple(zip(WHEN, OVER)))
    spot = j12.along(out, share, high)
    beyond = max(share - plan.CAGE[1] - ALONE, 0.0)
    middle = Vector((END.x, plan.PIT[0][1] - share, high))
    return spot.lerp(middle, lin(beyond, 0.0, 4.0) * (2 - lin(beyond, 0.0, 4.0)))


def aim(out, t):
    first = shots_j1.lens(out, J2)[1]
    return Vector(path(t, ((J2, tuple(first)), (J2 + 0.45, (0.2, -2.6, 0.1)), (187.6, (0.4, -2.2, 0.5)), (J3 + 0.4, (0.35, -0.6, 1.0)))))


def hands(t):
    """Every arm of the room, the same one move: nobody is later than anybody."""
    return lambda row, degrees: seg(t, UP - 0.2, UP + 0.05) * (1 + 0.06 * math.sin(22 * max(t - UP, 0)) * pulse(t, UP, 7))


def picture(t):
    """Which picture the monitor shows: B8's box closes round him, a stroke a beat, the last one on "throne"."""
    return min(max(int((count(t) - 309) * 4) + 1, 0), 16)


def _bird(s, t):
    """He stays by the rim and turns to the throne, in two hops."""
    share = (seg(t, beat(309), beat(309) + 0.24) + seg(t, beat(310), beat(310) + 0.24)) / 2
    air = math.sin(2 * math.pi * share) ** 2
    s.bird(t, base="upright", at=tuple(shots_j1._radial(shots_j1.FEET, 0.03 * air)), yaw=mix(shots_j1.YAW, TOWARD, share), dark=1.0, posture=mix(0.3, 0.8, share), crest=0.6, eye=0.7,
           head_pitch=-0.1 * share, breath=0.5)


def climb(t):
    """The dais comes up on the word and knocks against its stop."""
    x = lin(t, THRONE_WORD - 0.3, THRONE_WORD + 0.12)
    return x * x * (3 - 2 * x) + 0.02 * math.sin(26 * max(t - THRONE_WORD - 0.12, 0)) * pulse(t, THRONE_WORD + 0.12, 9)


@shot("J2", J2, J3)
def j2(s):
    here = j12.stage(s, crowd=True)
    out = j12.way_out(here.cage)
    chief = people.Person("chief")
    form, page = shots_j1.Form(chief), shots_j1._page(chief)
    s.camera.data.clip_start = 0.01
    inside = [(lamp.data, lamp.data.energy) for lamp in shots_j1.lamps()]
    key = kit.lamp("AREA", ((0.6, -6.5, 6.5), (0, -1, 0.6)), (160, "#8A96E8", 3.0))

    def show(t):
        shots_j1._chief(chief, t, t)
        chief.look(0.15 * seg(t, UP, UP + 0.4), 0.12 - 0.35 * seg(t, UP, UP + 0.4))
        form.show(t)
        shots_j1._hands(chief, (form, page), t)
        here.rise(climb(t))
        for data, power in inside:                # J1's lamps are for the cage: out once the lens is past the bars, no pool on the disc
            data.energy = power * (1 - seg(t, BEYOND, BEYOND + 0.3))
        _bird(s, t)
        here.crowd.act(hands=hands(t), look=lambda row, degrees: 1.0, t=t)
        on = seg(t, CAMERAS - 0.04, CAMERAS + 0.06)
        here.cams.show(on)
        if on > 0:
            here.monitor.picture("j2_box", picture(t))
        here.house.show(mix(0.45, 1.1, on))
        key.data.energy = mix(160, 420, on)
        s.cam(eye(out, t), aim(out, t), mix(36, 24, seg(t, J2, J2 + 0.45)) + 10 * seg(t, UP - 0.45, UP) * (1 - seg(t, CAMERAS + 0.2, THRONE_WORD - 0.2)), focus=(0, -0.5, 1.2) if t > UP else form.thing.spot(0, 0), fstop=mix(4.0, 11.0, seg(t, J2, UP)),
              shake=0.006 * pulse(t, THRONE_WORD + 0.12, 8), t=t)
    show.blur = [(J2, UP + 0.2, 12)]
    return show
