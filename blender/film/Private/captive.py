"""The bridge's end: the Chief at the bottom of the pit, and the cage that falls round him from under the ceiling."""

import math
import random

from mathutils import Vector

from . import armful, cage, kit, lair, revolve
from .build import Build
from .clock import pulse, seg
from .people import Person
from .tempo_bridge import CAGE

PIT = Vector((0.0, -revolve.AHEAD, -revolve.DEEP))
STAND = Vector((-0.12, -2.7, -revolve.DEEP))           # where the lift took him, in the hall's axes
FALL, GRAVITY = 1.35, 9.81                             # seconds in the air
HIGH = GRAVITY * FALL ** 2 / 2
CEILING = 13.6
MOTES = 130
LOCK = Vector((-0.325, 1.2, 0)).normalized()                    # from the pit's middle
SIDE = Vector((-LOCK.y, LOCK.x, 0.0))                          # to his left, along the rim
PERCH = PIT + LOCK * (revolve.PIT + 0.07) + SIDE * 0.08 + Vector((0.0, 0.0, revolve.DEEP))   # his toes on the floor, his left foot near the lock
FACING = math.atan2(-LOCK.x, LOCK.y)


def height(t):
    """How far the cage's foot is off the pit's floor: let go, free fall, and one small hop."""
    late = t - CAGE
    if late >= 0:
        return 0.05 * abs(math.sin(math.pi * late / 0.2)) * (late < 0.2)
    return HIGH - GRAVITY * max(t - (CAGE - FALL), 0.0) ** 2 / 2


class Dust:
    """What the cage's foot throws up from the boards: motes on their own arcs, that slow down in the air and settle."""

    def __init__(self):
        dice, self.motes = random.Random(8), []
        meshes = [Build().ball((0, 0, 0), (r, r, r * 0.7), kit.mat("#A89478", rough=1.0), sides=6).mesh("mote") for r in (0.003, 0.005, 0.008)]
        for _ in range(MOTES):
            around, out = dice.uniform(0, 2 * math.pi), dice.choice((1.05, 1.28))
            self.motes.append((kit.add(dice.choice(meshes)), around, out, dice.uniform(-0.55, 0.25), dice.uniform(0.15, 0.75)))

    def show(self, t):
        late = max(t - CAGE, 0.0)
        drag = (1 - math.exp(-3.2 * late)) / 3.2
        for thing, around, out, push, up in self.motes:
            thing.hide_render = late <= 0
            r = min(max(out + (push if out < 1.2 else 0.1 * push) * drag * 3, 0.05), 1.42)
            thing.location = PIT + Vector((r * math.cos(around), r * math.sin(around), max(0.004, 0.02 + 3.2 * up * drag - 0.45 * late * late)))


class Shade:
    """The shadow of bars that closes round him before they come: a small grille under the top lamp, which no lens sees."""

    def __init__(self, lamp):
        shape, dark = Build(), kit.mat("#000000", rough=1.0)
        for k in range(16):
            a = 2 * math.pi * k / 16
            shape.box((0.085 * math.cos(a), 0.085 * math.sin(a), 0), (0.07, 0.0055, 0.002), dark, turn=a)
        ring = [(0.072 * math.cos(a), 0.072 * math.sin(a), 0) for a in (2 * math.pi * k / 48 for k in range(49))]
        self.thing = shape.tube(ring, 0.0032, dark, sides=6).obj("shade", tuple(lamp.location + (PIT - lamp.location).normalized() * 0.8))
        self.thing.rotation_euler, self.thing.visible_camera = lamp.rotation_euler, False
        lamp.data.shadow_soft_size = 0.006

    def show(self, share):
        self.thing.hide_render, self.thing.scale = share <= 0, [3.2 - 2.2 * share] * 3


class Captive:
    def __init__(self, s):
        self.lair, self.person = lair.Lair(s, docked=True), Person("chief")
        self.lair.floor.sink(1.0)
        self.papers, self.cage = armful.Armful(), cage.Cage(PIT, math.pi)
        self.rope = Build().tube([(0, 0, 0), (0, 0, 1)], 0.018, kit.mat("#3A3028", rough=0.9)).obj("cage_rope", (PIT.x, PIT.y, 0))
        self.dust = Dust()
        self.top = kit.lamp("SPOT", (PIT + Vector((0.25, 0.5, 14.6)), PIT), (17000, "#FFD9A0", 20))
        self.fill = kit.lamp("AREA", ((0.9, -1.4, 1.5), (STAND.x, STAND.y, -0.2)), (48, "#FFD9A8", 0.6))
        self.rim = kit.lamp("AREA", ((-1.0, -5.2, 1.8), (STAND.x, STAND.y, -0.2)), (120, "#7F8CFF", 0.8))

    def show(self, t):
        """Everything but him, his head and the Chief's acting."""
        self.lair.open_door(t)
        self.papers.show(t)
        self.papers.sink(PIT.z)
        self.papers.dock()
        hop = 0.5 * seg(t, CAGE, CAGE + 0.02) * max(t - CAGE, 0) - 3.6 * max(t - CAGE, 0) ** 2
        for k, page in enumerate(self.papers.pages):
            if page.thing.location.z < -1:
                page.thing.location.z += max(hop * (0.7 + 0.1 * (k % 5)), 0.0)
        z = height(t)
        self.cage.fall(z)
        hang = self.cage.hang.z
        self.rope.location.z, self.rope.scale.z = hang, max(CEILING - hang, 0.01)
        self.dust.show(t)


def shaken(t):
    return pulse(t, CAGE, 6)


def hips(person, share):
    """Hands on his hips, as someone who waits for an explanation. share: 0 hanging."""
    for side, sign in enumerate((-1, 1)):
        place = person.place()
        loose, held = place @ Vector((sign * 0.27, -0.06, 0.82)), place @ Vector((sign * 0.24, -0.06, 1.0))
        turn = place.to_3x3().normalized()
        person.reach(side, loose.lerp(held, share), way=turn @ Vector((-sign * 0.75 * share, -0.75, -0.5)), palm=turn @ Vector((-sign, 0, -0.1)),
                     pole=turn @ Vector((sign, 0.4, -0.2)), hand="relaxed")


def waits(set_, t):
    """On the rim, before he goes to the lock: he looks down at what he has caught."""
    set_.lair.s.bird(t, base="upright", at=PERCH, yaw=FACING, posture=0.9, dark=0.97, brow=1.0, crest=0.5, eye=0.62, head_pitch=0.5, head_yaw=-0.2, breath=0.5 + 0.4 * math.sin(2.1 * t))
