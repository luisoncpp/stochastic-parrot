"""Chorus 3: "He doesn't know a thing, he's just copying the sound!". Beyond him, on the pit's rim, the bird dances, a circle a beat; his finger copies the beat, late."""

import math

import bpy
from mathutils import Vector

from . import cage, finish, gripping, kit, people, room
from .arena import plan
from .build import Build
from .clock import mix, pulse, seg, talk
from .registry import shot
from .tempo5 import COPYING, K3, K4, SOUND, beat, count

DANCING = (338.6, 345.4)                               # beats: he sways in from the first, out by the last
SWAY = 0.2                                             # radians his body leans round the circle, about his feet
LATE = 1.0                                             # beats the professor is behind
TAPS = (344 + LATE, 345 + LATE, 346 + LATE)            # the professor copies the last three; at the last he is alone
TURN = math.radians(54.0)                              # where the lens looks
AHEAD, RIGHT, UP = Vector((math.cos(TURN), math.sin(TURN), 0)), Vector((math.sin(TURN), -math.cos(TURN), 0)), Vector((0, 0, 1))
PIT = Vector(plan.PIT[0])
BAR = 0.018                                            # radius of one of the cage's bars (cage/Private/plan.py; tested)
GRIP_Z = -0.30                                         # of the hand, in the hall
OFF, LENS, ASIDE, LOW = 0.88, 85, 0.066, -0.42         # the lens: from the bar, its length, how far right of the bar, its height
TILT = math.radians(13.2)
FACE, BESIDE = 0.34, 0.052                             # how far behind the bar he stands, and how far right of it
RIM = (plan.PIT[1] + 0.12, math.radians(-37))         # the bird on the far rim: from the pit's middle, and how far right of the lens's way
PAN = math.tan(math.radians(4))                        # the lens looks a little right of the bar: room for him beside the face


def dance(now):
    """The party parrot's loop, one circle a beat: his whole body leans round about his feet, the head swinging with it. (lean, roll, pose fields)."""
    amount = seg(now, DANCING[0], DANCING[0] + 0.6) * (1 - seg(now, DANCING[1] - 0.4, DANCING[1]))
    turn = 2 * math.pi * now
    bob = 0.5 - 0.5 * math.cos(2 * turn)
    how = {"head_tilt": 0.3 * amount * math.sin(turn), "head_pitch": 0.05 + 0.12 * amount * math.cos(turn), "crouch": 0.12 * amount * bob, "fold": 1.0}
    return SWAY * amount * math.cos(turn), SWAY * amount * math.sin(turn), how


def lift(now):
    """How far up his index is at a beat: up before each tap, down on it."""
    best = 0.0
    for when in TAPS:
        u = now - when
        down = 1 - min(max((u + 0.14) / 0.14, 0.0), 1.0) ** 2
        best = max(best, seg(u, -0.62, -0.26) * down if u < 0 else 0.12 * math.sin(math.pi * min(u / 0.16, 1.0)))
    return best


def bar_of(house):
    """(number, foot) of the bar nearest the lens."""
    near = PIT - AHEAD * plan.CAGE[1] - RIGHT * 0.06
    return min(((k, house.bar(k)[0]) for k in range(house.bars)), key=lambda one: (one[1].xy - near.xy).length)


def _pit():
    """The hall's floor with the pit in it, open behind the lens, and the dais."""
    (x, y, deep), radius = plan.PIT
    wood, open_ = room.HALL["throne"][7], (290, 542)
    for thing in bpy.data.objects:
        if thing.name.startswith(("windows_outside", "floor")):
            thing.hide_render = True
    stone, boards = finish.plaster("#5A4A52"), finish.planks(wood)
    shape = Build().arc(open_, ((radius, 18.2), (-0.08, 0.0)), boards).arc(open_, ((radius, radius + 0.2), (deep, -0.08)), stone)
    shape.arc((0, 360), ((0.0, radius), (deep - 0.05, deep)), stone).arc(open_, ((radius, radius + 0.05), (0.0, 0.015)), kit.brass())
    shape.obj("pit_floor", (x, y, 0))
    dais = Build()
    for r, _, top in plan.RINGS:
        dais.arc((0, 360), ((0.01, r), (top - plan.STEP, top)), kit.wood(wood))
    return dais.obj("dais")


class _Bird:
    """Him on the far rim, facing the cage, dancing round a circle a beat; the professor's finger copies the beat, late."""

    def __init__(self, s):
        way = TURN + RIM[1]
        self._s, self.feet = s, PIT + Vector((math.cos(way), math.sin(way), 0)) * RIM[0]
        self.feet.z = 0.0
        self._yaw = TURN - math.pi / 2
        kit.lamp("AREA", (self.feet + Vector((0.4, 0.0, 0.9)) - AHEAD * 0.5, self.feet + UP * 0.2), (14, "#FFCF95", 0.4))
        kit.lamp("AREA", (self.feet + AHEAD * 0.6 + UP * 0.5, self.feet + UP * 0.2), (22, "#7F9BFF", 0.3))

    def show(self, t):
        lean, roll, how = dance(count(t))
        self._s.bird(t, base="king", at=self.feet, yaw=self._yaw, lean=lean, roll=roll, dark=1.0, crest=0.9, eye=0.7, brow=1.0, **how)


def _lights(spot):
    face = spot + AHEAD * FACE + UP * 0.14
    kit.lamp("AREA", (spot - AHEAD * 0.55 - RIGHT * 0.75 + UP * 0.7, spot + UP * 0.05), (9, "#FFCF95", 0.35))
    kit.lamp("AREA", (face + AHEAD * 0.5 + RIGHT * 0.75 + UP * 0.35, face), (9, "#7F9BFF", 0.4))
    kit.lamp("AREA", (face + AHEAD * 0.6 - RIGHT * 0.8 + UP * 0.6, face), (6, "#FF8FB0", 0.4))


@shot("K3", K3, K4)
def k3(s):
    room.hall(s, "throne")
    _pit()
    house = cage.Cage(plan.CAGE[0], plan.CAGE[3])
    _, foot = bar_of(house)
    spot = Vector((foot.x, foot.y, GRIP_Z))
    body = spot + AHEAD * FACE + RIGHT * BESIDE
    chief = people.Person("chief").put((body.x, body.y, plan.PIT[0][2]), TURN - math.pi / 2)
    grip = gripping.Grip(chief, 0, BAR)
    bird = _Bird(s)
    _lights(spot)
    eye = spot - AHEAD * OFF + RIGHT * ASIDE
    eye.z = LOW

    def show(t):
        now, done = count(t), seg(t, COPYING - 0.06, COPYING + 0.02)
        seen, hit = seg(t, SOUND - 0.12, SOUND + 0.1), sum(pulse(t, beat(when), 14) for when in TAPS)
        chief.look(0.05 * math.sin(2.1 * t) * (1 - done) - 0.06 * seen, 0.03 + 0.035 * math.sin(math.pi * now) ** 2 * (1 - done) + 0.1 * seen)
        chief.mood(mix(-0.5, 0.15, done) + 0.6 * seen, -0.3 * done).glance(-0.75 * seen, -0.7 * seen)
        chief.speak((0.2 + 0.7 * talk(t, 2)) * (1 - done)).arm(1, 0.12)
        grip.hold(spot, way=RIGHT * 0.5 - AHEAD * 0.85, palm=RIGHT * 0.85 + AHEAD * 0.5, pole=-UP - RIGHT * 0.5)
        grip.lift(lift(now))
        bird.show(t)
        rack, aim = seg(t, COPYING - 0.25, COPYING + 0.25), eye + AHEAD + UP * math.tan(TILT) + RIGHT * PAN
        s.cam(eye, aim, LENS, focus=eye + AHEAD * mix(2.4, OFF, rack), fstop=32.0, shake=0.0006 * hit, t=t)
    return show
