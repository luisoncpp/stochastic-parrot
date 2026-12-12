"""Bridge, "Now the chief professor bursts right through my door": a line of light under a door, two feet in it, and then the door."""

import math
import random

from mathutils import Vector

from . import entrance, holding, kit, lair, steps
from .build import Build
from .clock import lin, mix, pulse, seg
from .people import Person
from .registry import shot
from .tempo_bridge import BURSTS, NOW, THROWS

START, WAY = Vector((-19.5, entrance.MIDDLE, 0.0)), Vector((1.0, 0.0, 0.0))
COMES, WAITS = (NOW + 0.25, NOW + 0.95), 0.65        # he walks up to the door and stops with both feet down
PACE = 2.0                                           # metres a second, once it is open
AHEAD, HIGH = 0.43, 1.17                             # of the pile in his arms, for somebody 1.75 m tall


def walked(t):
    late = max(t - BURSTS + 0.1, 0.0)
    return WAITS * seg(t, *COMES) + PACE * (late * late / 0.5 if late < 0.25 else late - 0.125)


def pile():
    """The papers while he carries them, round their own middle."""
    dice, shape = random.Random(12), Build()
    tones = [kit.mat(code, rough=0.9) for code in ("#EDE3D0", "#F4EDE0", "#E2D6BF")]
    for k in range(30):
        shape.box((dice.uniform(-0.01, 0.01), dice.uniform(-0.01, 0.01), 0.004 * (k - 15)), (0.21, 0.297, 0.0034), tones[k % 3], turn=dice.uniform(-0.12, 0.12))
    return shape.obj("pile")


def carry(person, thing, bob=0.0):
    """Both forearms under a pile held against his chest."""
    place = person.place()
    middle = place @ Vector((0, -AHEAD, HIGH + bob))
    thing.location, thing.rotation_euler = middle, (0, 0, person.root.rotation_euler.z)
    turn = place.to_3x3().normalized()
    for side, sign in enumerate((-1, 1)):
        spot = middle + turn @ Vector((sign * 0.06, 0.02, -0.074))
        person.bring(side, spot, holding.PALM, way=turn @ Vector((-sign * 0.45, -1, 0.05)), palm=(0, 0, 1), pole=turn @ Vector((sign * 0.8, 0.5, -0.8)), hand="flat")


@shot("I1", NOW, THROWS)
def i1(s):
    set_, person, thing = lair.Lair(s), Person("chief"), pile()
    legs = steps.Legs(person)
    cold = kit.lamp("AREA", ((-0.8, 0.9, 2.2), (0, 0, 1.4)), (0, "#FFE9C4", 0.3))

    def show(t):
        set_.open_door(t)
        open_ = seg(t, BURSTS - 0.12, BURSTS + 0.05)
        set_.eyes(0.0, 0.5)
        set_.key.data.energy, cold.data.energy = 90, 5 * open_
        set_.king(t, eye=mix(0.7, 0.5, seg(t, BURSTS + 0.05, BURSTS + 0.35)), crest=0.35 + 0.2 * pulse(t, BURSTS + 0.05, 4))
        far = walked(t)
        person.put((0, 0, 0), math.pi / 2, lean=0.06 * open_).look(0.0, -0.02).mood(-1.0, -0.6).speak(0.0)
        legs.walk(START, WAY, far)
        carry(person, thing, 0.012 * math.sin(2 * math.pi * far / 0.56))
        x = lin(t, NOW, THROWS)
        s.cam((1.45, mix(0.13, 0.05, x), 1.5), (-17.9, mix(1.3, 1.2, x), 1.62), mix(46, 49, x), focus=(-17.9, 2, 1.5), fstop=4.0, shake=0.012 * pulse(t, BURSTS, 7), t=t)
    show.blur = [(BURSTS - 0.25, BURSTS + 0.5, 16)]
    return show
