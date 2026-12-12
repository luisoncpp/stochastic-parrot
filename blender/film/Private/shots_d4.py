"""Chorus 1, 74.43-77.81 and 81.19-84.97: an empire of their papers, and a city that opens its eyes."""

import math
import random

from mathutils import Vector

from . import city, kit, landing, paper
from .build import Build
from .clock import lin, mix, moves, pulse, seg, spring
from .registry import shot
from .tempo import ALONE, NOW, TAG, chorus, cut

FLOOR = landing.SQUARE
HERO = (0.0, 24.0, FLOOR)
PLAN = [(4, 3, 1.5), (3, 3, 1.1), (2, 2, 0.9)]
GROWING = ((-1.75, 25.9, FLOOR), [(4, 3, 1.25), (3, 3, 1.05), (2, 2, 0.95), (1, 1, 0.8)])
GROW = (44, 45, 46)                       # the beats on which its blocks come up
DARK = 0.85


def _skyline():
    """Towers in rows like a city's, leaving the hero's avenue open."""
    dice, plans = random.Random(21), []
    for i in range(-5, 6):
        for j in range(8):
            x, y = i * 1.75 + dice.uniform(-0.15, 0.15), 24.4 + j * 1.6 + dice.uniform(-0.2, 0.2)
            if abs(x) < 1.2 and j < 2 or math.hypot(x - GROWING[0][0], y - GROWING[0][1]) < 1.25:
                continue
            tall = dice.uniform(0.7, 1.25) + 0.1 * j
            blocks = [(dice.choice((3, 4)), dice.choice((2, 3)), tall * 1.3)]
            if dice.random() > 0.25:
                blocks.append((blocks[0][0] - 1, 2, tall * 0.9))
            if len(blocks) > 1 and dice.random() > 0.5:
                blocks.append((1, 1, tall * 0.6))
            plans.append(((x, y, FLOOR), blocks))
    return plans


def _paper_light(posts):
    for post in posts:
        post.data.energy = 120
    kit.lamp("SUN", ((-24, 16, FLOOR + 16), (0, 26, FLOOR)), (2.6, "#FFE2B8", 3))
    kit.lamp("SUN", ((20, 14, 14), (0, 30, FLOOR)), (0.07, "#6E8CFF", 4))
    kit.lamp("AREA", ((-2.0, 21.0, FLOOR + 2.4), (0, 24, FLOOR + 1.2)), (26, "#FFDDB4", 1.0))


def _empire(s):
    """The towers on the square, lit. Returns (the hero, the one that grows, where the first clip is)."""
    before = set(s.scene.objects)
    landing.Outside().show(dark=1.0)
    s.air("#1A1F4A", 0.4)
    _paper_light([o for o in set(s.scene.objects) - before if o.type == "LIGHT"])
    crest = Vector(HERO) + Vector((0, 0, 3.6))
    for off, power, code in (((-1.0, -1.2, 0.5), 30, "#FFC27A"), ((0.9, 1.0, 0.6), 45, "#7F9CFF")):
        kit.lamp("AREA", (crest + Vector(off), crest + Vector((0, 0, 0.2))), (power, code, 0.5))
    press = paper.Press()
    hero, growing = paper.Tower(press, 1, (HERO, PLAN)), paper.Tower(press, 2, GROWING)
    clip = press.hang(5, ((0.1075, -0.45, min(hero.layers, key=lambda z: abs(z - 1.0))), 0.0), hero.root)
    for k, plan in enumerate(_skyline()):
        paper.Tower(press if plan[0][1] < 31 else None, 10 + k, plan)
    return hero, growing, Vector(HERO) + Vector(clip.location)


@shot("D6", cut("D6"), cut("D7"))
def d6(s):
    town = city.City(s, ground=landing.GROUND)
    hero, growing, clip = _empire(s)
    s.camera.data.clip_start = 0.01
    near = clip + Vector((0.045, -0.15, -0.035))
    close = (*(near + Vector((-0.005, -0.03, 0))), *(clip + Vector((-0.02, 0, -0.04))), 32)
    keys = (((cut("D6"), (*near, *(clip + Vector((-0.012, 0, -0.03))), 32)), (74.85, close)),
            ((74.85, close), (75.1, (0.2, 23.12, FLOOR + 1.0, 0.11, 23.6, FLOOR + 0.94, 31)), (75.6, (0.3, 22.2, FLOOR + 1.0, 0.05, 24.0, FLOOR + 0.98, 28)), (76.4, (-0.9, 19.6, FLOOR + 0.9, 0.2, 25.0, FLOOR + 2.0, 22)),
             (cut("D7"), (-1.5, 18.6, FLOOR + 0.5, 0.45, 25.5, FLOOR + 2.7, 20))),)

    def show(t):
        town.show(t, dark=1.7)
        for k, at in enumerate(GROW):
            growing.rise(k + 1, min(spring(t, chorus(at) - 0.1, 14), 1.0))
        x, y, z, *aim, lens = moves(t, *keys)
        s.bird(t, base="king", at=Vector(HERO) + Vector((0, 0, hero.top)), yaw=0.2, crest=-1.0, dark=DARK, fold=1 - min(spring(t, chorus(46) - 0.12, 9), 1.0), head_pitch=0.25, head_yaw=-0.2)
        far = seg(t, 74.9, 76.0)
        s.cam((x, y, z), aim, lens, focus=mix(tuple(clip), (0, 24.0, FLOOR + 1.5), far), fstop=mix(5.6, 9.0, far),
              shake=0.006 * sum(pulse(t, chorus(k), 9) for k in GROW), t=t)
    show.blur = [(74.9, 77.0, 12)]
    return show


PERCH = Vector((0.0, landing.APEX[1], landing.APEX[2] + 0.11))
STAND = Vector((city.GAZE[0], city.GAZE[1], city.GAZE[2] + landing.GROUND))   # where the eyes are eyes


@shot("D8", cut("D8"), TAG)
def d8(s):
    town = city.City(s, ground=landing.GROUND)
    landing.build()
    landing.Outside().show(dark=1.0)
    ball = kit.brass()
    Build().ball((0, 0, 0), (0.11, 0.11, 0.11), ball).rod(((0, 0, -0.5), (0, 0, 0)), 0.03, ball).obj("finial", PERCH - Vector((0, 0, 0.11)))
    s.air("#1A1F4A", 0.5)
    for off, power, code in (((-0.9, 0.6, 0.6), 14, "#6E8CFF"), ((1.0, 0.4, 0.8), 12, "#FF6A9E"), ((0.6, -1.4, 0.8), 4, "#9FB4FF")):
        kit.lamp("AREA", (PERCH + Vector(off), PERCH + Vector((0, 0, 0.3))), (power, code, 0.5))
    gold = kit.lamp("AREA", (PERCH + Vector((0, 2.4, 0.2)), PERCH + Vector((0, 0, 0.3))), (0, "#FFB84A", 2.0))
    s.camera.data.clip_end = 9000
    keys = (((cut("D8"), (*(PERCH + Vector((0.8, -0.3, 0.44))), *(PERCH + Vector((-0.02, 0.06, 0.37))), 42)), (82.2, (*(PERCH + Vector((0.86, -0.42, 0.45))), *(PERCH + Vector((-0.02, 0.08, 0.36))), 38)),
             (82.9, (*(PERCH + Vector((0.75, -1.0, 0.75))), *(PERCH + Vector((0, 0.5, 0.36))), 28)), (NOW, (*(PERCH + Vector((0.12, -2.2, 1.2))), *(PERCH + Vector((0, 6.0, 0.35))), 24)),
             (84.2, (*STAND, *(STAND + Vector((0, 10, -1.1))), 20))),)

    def show(t):
        opened = 0.06 * seg(t, NOW, NOW + 0.08) + 0.94 * seg(t, NOW + 0.12, 84.3) - 0.96 * seg(t, 84.8, TAG)
        town.show(t, dark=1.7, gaze=max(opened, 0.0))
        gold.data.energy = 30 * max(opened, 0.0)
        turned = seg(t, ALONE - 0.1, ALONE + 0.8)
        s.bird(t, base="king", at=PERCH, yaw=math.pi, crest=-1.0, dark=DARK, head_pitch=0.15 + 0.2 * turned, head_yaw=mix(-0.85, 0.0, seg(t, 82.2, 82.9)), eye=0.5,
               fold=1 - seg(t, NOW - 0.05, NOW + 0.5), tail_lift=0.3 * lin(t, NOW, NOW + 0.4), breath=0.5 + 0.5 * math.sin(2 * t))
        x, y, z, *aim, lens = moves(t, *keys)
        s.cam((x, y, z), aim, lens, focus=PERCH + Vector((0, 0, 0.3)), fstop=11.0, t=t)
    show.blur = [(82.3, 84.2, 10)]
    return show
