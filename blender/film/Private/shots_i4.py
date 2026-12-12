"""Bridge, "You don't understand a thing, confess!": two hands, one small bird, and no answer."""

import math

import stochastic
from mathutils import Matrix, Vector

from . import armful, holding, lair
from .clock import lin, mix, path, pulse, seg
from .people import SIDES, Person
from .registry import shot
from .tempo_bridge import CONFESS, FESS, TILTS, YOU, beat

SHAKES = tuple(beat(k) for k in (268, 269, 270, 271))
STOP = beat(272)
GRAB, LIFT = (YOU - 0.04, YOU + 0.14), (YOU + 0.12, YOU + 0.38)
LOWER, FREE = (FESS + 0.2, FESS + 0.52), (FESS + 0.5, FESS + 0.68)
SEATED, HELD = (0.1, 0.235), (0.1, 0.262)      # where the palms lie on him, out and up from his root: sitting, and hanging in their hands
SPOT = Vector((0.0, 0.9, lair.FLOOR))
LOW, HIGH = Vector((0, 0, lair.SEAT + 0.0015)), Vector((0, 0.33, 1.54))


def lifted(t):
    """How far up he is, from the throne to the Chief's face."""
    return seg(t, *LIFT) * (1 - seg(t, *LOWER))


def rock(t):
    """How far he is tipped: each beat shoves him away and pulls him back, and after the last he comes to rest."""
    angle = 0.0
    for k, when in enumerate(SHAKES):
        late = t - when + 0.06
        if 0 < late < 0.4:
            angle += (0.3 + 0.03 * k) * math.sin(2 * math.pi * late / 0.38) * math.exp(-3.0 * late) * min(late / 0.03, 1)
    return angle * (1 - seg(t, STOP - 0.06, STOP + 0.04))


def head(t):
    """His head's pitch: it follows what the hands do a tenth of a second late, and settles on its own."""
    settle = 0.2 * pulse(t, STOP, 3.2) * math.sin(13 * (t - STOP))
    return 0.0 + 1.7 * rock(t - 0.08) - 0.5 * rock(t) + settle


def place(t):
    """(his root, how far he is tipped)."""
    x = lifted(t)
    arc = Vector((0, 0.06, 0.05)) * 4 * x * (1 - x)
    return LOW.lerp(HIGH, x) + arc + Vector((0, 0.22 * rock(t), 0)), rock(t)


def him(set_, t):
    """Off the seat his tail hangs straight on along his back: the floor it lay on is the seat, as far below him as he is lifted."""
    at, angle = place(t)
    up, loose = lifted(t), 0.07 * math.sin(37 * t) * min(abs(angle) * 6, 1)
    sway = 0.5 * rock(t - 0.12)
    set_.king(t, at=at, lean=angle, sit=1 - up, head_pitch=head(t), head_tilt=loose, head_yaw=loose, crest=0.3 + 0.5 * min(abs(angle) * 4, 1), eye=0.62, breath=0.5,
              tail_lift=mix(-0.1, -1.0, up) + 0.6 * sway, tail_sway=0.3 * loose, crouch=0.25 * up, floor=(at.z - LOW.z) / stochastic.SCALE)


def palms(t):
    """The two points of him the palms lie on, his right first, and the way out of each."""
    at, angle = place(t)
    out_, up = mix(SEATED, HELD, lifted(t))
    tip = Matrix.Rotation(math.pi, 3, "Z") @ Matrix.Rotation(angle, 3, "X")
    for side in SIDES:
        yield at + tip @ Vector((-side * out_, 0, up)), Vector((side, 0, 0))


def chief(person, t):
    """He grabs, lifts, shakes with his whole back, stops nose to beak, and puts him down."""
    up, angle = lifted(t), rock(t)
    near = seg(t, STOP, FESS + 0.02) * (1 - seg(t, *LOWER))
    low = seg(t, GRAB[0] - 0.2, GRAB[1]) * (1 - up) * (1 - seg(t, *FREE))
    person.put(SPOT, 0.0, lean=0.42 * low + up * (0.05 - 0.28 * angle) + 0.02 * near)
    shout = path(t, ((YOU, (0.5,)), (YOU + 0.25, (1.0,)), (SHAKES[0], (0.4,)), (SHAKES[1], (1.1,)), (SHAKES[2], (0.5,)), (SHAKES[3], (1.2,)), (STOP, (0.1,)),
                     (CONFESS + 0.06, (0.7,)), (FESS - 0.06, (0.1,)), (FESS + 0.12, (1.25,)), (FESS + 0.32, (0.35,)), (FESS + 0.45, (0.0,))))[0]
    person.look(0.0, 0.25 * low + 0.1 * up - 0.3 * angle, 0.0).speak(max(shout, 0.0)).mood(-1.0 + 0.5 * seg(t, *FREE), -0.4).glance(0, -0.2)
    for side, (spot, out) in enumerate(palms(t)):
        hold(person, side, (spot, out), t)


def hold(person, side, place, t):
    (spot, out), held = place, seg(t, *GRAB) * (1 - seg(t, *FREE))
    rest = person.place() @ Vector((SIDES[side] * 0.2, -0.3, 1.1))
    off = rest if t > FREE[0] else person.place() @ Vector((SIDES[side] * 0.17, -0.5, 1.12))
    target = off.lerp(spot + out * 0.1 * (1 - held) * min(held * 4, 1), held)
    way = Vector((-0.15 * out.x * held, -1.0, mix(-0.4, 0.15, held)))
    person.bring(side, target, holding.PALM, way=way, palm=(-out).lerp(Vector((0, 0, -1)), 0.35 * (1 - held)), pole=out * 0.7 + Vector((0, 0.2, -0.8)),
                 hand="relaxed")


@shot("I4", YOU, TILTS)
def i4(s):
    set_, person = lair.Lair(s), Person("chief")
    lair.fill(set_)
    papers = armful.Armful()

    def show(t):
        set_.open_door(t)
        set_.eyes()
        papers.show(t)
        him(set_, t)
        chief(person, t)
        x, up = lin(t, STOP, TILTS), lifted(t)
        s.cam((mix(2.3, 2.05, x), 0.42, 1.85), (0.0, 0.46, 1.66 + 0.16 * up), 53, focus=(0.0, 0.4, 1.8), fstop=5.0)
    show.blur = [(SHAKES[0] - 0.1, STOP + 0.1, 16)]
    return show
