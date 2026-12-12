"""Chorus 2: "Say it louder from your knees on the ground!". Everyone drops at once, a balloon goes up, and the forms draw a tick."""

import math
from dataclasses import replace

from mathutils import Vector

from . import city, human, kit, people, plaza
from .build import Build
from .clock import mix, moves, pulse, seg
from .registry import shot
from .tempo4 import GROUND, KNEES, SAY, STEP, throb

CHILD, TALL = Vector((0.5, 3.3, 0.0)), 0.66         # where the child is, and how tall for a grown-up's 1
FLOOR = 0.03
LET_GO = KNEES + 0.1
STRING = 0.34
GRIP = CHILD + Vector((0.16, -0.16, FLOOR + 1.0))     # where the string is held, standing
EYES = (((SAY, (-0.12, 1.72, 1.12, 44)), (KNEES - 0.12, (-0.06, 1.72, 1.12, 42))),
        ((KNEES - 0.12, (-0.06, 1.72, 1.12, 42)), (145.05, (0.0, 1.5, 1.75, 31)), (145.48, (0.0, 0.2, 5.0, 28)), (145.9, (0.2, -5.0, 21.0, 27)), (146.35, (0.6, -10.5, 43.0, 27)), (146.7, (0.6, -11.0, 46.0, 27))))
AIMS = (((SAY, (0.45, 9.0, 1.12)), (KNEES - 0.12, (0.5, 9.0, 1.12))),
        ((KNEES - 0.12, (0.5, 9.0, 1.12)), (145.05, (0.1, 14.0, 1.6)), (145.48, (0.5, 22.0, 2.4)), (145.9, (2.0, 30.0, 2.0)), (146.35, (2.5, 33.0, 0.0)), (146.7, (2.5, 33.0, 0.0))))


class Child:
    """One small person with a balloon, kneeling down like everybody else."""

    def __init__(self):
        self.person = people.Person(3)
        self.person.style = replace(self.person.style, height=TALL)
        self.person.root.scale = [TALL] * 3
        red = kit.mat("#D02030", rough=0.22)
        rows = [[(0.145 * w * math.cos(a), 0.145 * w * math.sin(a), z) for a in (2 * math.pi * k / 32 for k in range(32))]
                for w, z in ((0.1, -0.2), (0.07, -0.185), (0.16, -0.17), (0.5, -0.12), (0.83, -0.04), (0.98, 0.05), (1.0, 0.1), (0.93, 0.18), (0.72, 0.24), (0.38, 0.275), (0.02, 0.285))]
        shape = Build().shut(rows, (red, True)).tube([(0, 0, -0.19), (0.004, 0, -0.35), (-0.004, 0.003, -0.5), (0, 0, -0.19 - STRING)], 0.0016, kit.mat("#F4EEE2"))
        self.balloon = shape.obj("balloon")

    def show(self, t):
        person, fall = self.person, seg(t, KNEES - 0.03, KNEES + 0.17) ** 2
        down = t > KNEES - 0.03
        person.body.data = human.body(person.style, "kneel" if down else "stand")
        person.drop = human.DROP["kneel" if down else "stand"]
        person.put(CHILD + Vector((0, 0, FLOOR + (human.DROP["kneel"] * TALL * (1 - fall) if down else 0))), -0.05)
        person.look(0.0, -0.3).glance(-0.1, 0.5).mood(0.5, 0.4).speak(0.15 * (t < KNEES))
        person.arm(0, 0.15)
        free = max(t - LET_GO, 0.0)
        sunk = Vector((0, 0, 0.28))
        hand, left = GRIP - sunk * fall, GRIP - sunk * seg(min(t, LET_GO), KNEES - 0.03, KNEES + 0.17) ** 2
        person.bring(1, hand, (0.0, -0.06, -0.02), way=(0.1, -0.35, 0.9), palm=(-1, 0, 0), pole=(0.8, 0.3, -0.7), hand="fist" if free <= 0 else "flat")
        self.balloon.location = left + Vector((0.12 * free + 0.02 * math.sin(2 * t), 2.2 * free ** 1.5, 0.19 + STRING + 2.6 * free ** 1.6))
        self.balloon.rotation_euler = (0.05 * math.sin(1.7 * t), 0.07 * math.sin(2.3 * t), 0)


@shot("H4", SAY, STEP)
def h4(s):
    town = city.City(s, ground=-0.05, seed=5)
    plaza.paving()
    crowd, child = plaza.Crowd(), Child()
    s.camera.data.clip_start = 0.05
    kit.lamp("SUN", ((0, -30, 42), (0, 10, 0)), (1.5, "#FFD9AE", 6))
    kit.lamp("SUN", ((-30, 40, 30), (0, 10, 0)), (0.5, "#7F8CFF", 6))
    kit.lamp("AREA", ((-1.8, 0.6, 2.6), (0.2, 4.0, 1.1)), (60, "#FFC890", 1.2))

    def show(t):
        town.show(t, pulse=0.5 * throb(t))
        crowd.show(t)
        child.show(t)
        x, y, z, lens = moves(t, *EYES)
        near = 1 - seg(t, KNEES, 145.4)
        s.cam((x, y, z), moves(t, *AIMS), lens, focus=mix((0, 60.0, 0), (0, 3.6, 1.1), near), fstop=mix(22.0, 6.3, near), shake=0.012 * pulse(t, KNEES + 0.17, 9) + 0.02 * pulse(t, GROUND, 6), t=t)
    show.blur = [(145.1, 146.4, 12)]
    return show
