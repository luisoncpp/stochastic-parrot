"""Verse 2, Tuesday: a satellite turns by itself, and the grid below goes out block by block."""

import math

import bpy
from mathutils import Vector

from . import kit, nightside
from .clock import lin, mix, path, seg
from .registry import shot
from .satellite import Satellite
from .tempo2 import BEAT, at, cut

BLACKOUT, STEPS = 2.0, 7                      # the first blocks' beat, and how many half beats it takes
AIMED = 2.1                                   # the beat the dish stops on
LEVELS = [0.0, *(0.35 + 0.65 * k / STEPS for k in range(1, STEPS + 1))]  # what is below 0.35 is on the far side
NEAR, SIDE = (0.0, -3.492, 0.0), (2.9, -5.6, 0.75)
GAZE = Vector((0.02, 1, -0.13))               # where the lens ends up looking
LAST = nightside.hit(SIDE, (0.27, 1, -0.17))  # the one light that stays
SUNS = (((-7, -13, 8), (3.0, "#FFE0B0", 1.5)), ((6, -12, -3), (0.6, "#6F8CE0", 8)), ((4, 14, -8), (0.6, "#5A78D8", 8)))


def dark(t):
    """0 to 1 in steps on the half beats, each one quick."""
    x = min(max((t - at(2, BLACKOUT)) / (BEAT / 2), 0.0), STEPS)
    step = min(int(x), STEPS - 1)
    return mix(LEVELS[step], LEVELS[step + 1], seg(x - step, 0.0, 0.55))


def turn(t):
    """The dish's pan and tip. It winds up a little, swings, and settles on the last light's side."""
    x = seg(t, at(2, -0.4), at(2, AIMED))
    back = math.sin(math.pi * lin(t, at(2, -0.6), at(2, 0.0))) ** 2
    after = max(t - at(2, AIMED), 0.0)
    settle = 0.035 * math.exp(-7 * after) * math.sin(after * 16)
    return 2.95 * x - 0.06 * back + settle, 0.36 * seg(t, at(2, 0.3), at(2, AIMED))


def _only(things, name):
    group = bpy.data.collections.new(name)
    for thing in things:
        group.objects.link(thing)
    return group


def _lights(craft, globe):
    """The sun reaches the craft and not the planet's night side: lamps are linked to one or the other."""
    group = _only(craft.parts, "craft")
    for spot, look in SUNS:
        lamp = kit.lamp("SUN", (spot, (0, 0, 0)), look)
        lamp.light_linking.receiver_collection, lamp.data.use_shadow = group, spot == SUNS[0][0]
    moon = kit.lamp("SUN", ((-60, -20, 40), (0, 0, 0)), (1.8, "#8FA8FF", 4))
    moon.data.use_shadow = False  # else the craft's shadow lands on the planet
    moon.light_linking.receiver_collection = _only([globe], "night")


@shot("F3", cut(2), cut(3))
def f3(s):
    craft = Satellite()
    globe, dim = nightside.earth(s, LAST)
    _lights(craft, globe)

    def show(t):
        craft.aim(*turn(t))
        dim(dark(t))
        eye = path(t, [(at(2, -0.55), NEAR), (at(2, 3.4), SIDE), (cut(3), tuple(Vector(SIDE) + GAZE * 0.5))])
        gaze = mix((0, 1, 0), tuple(GAZE), seg(t, at(2, -0.4), at(2, 3.1)))
        s.cam(eye, tuple(Vector(eye) + Vector(gaze) * 10), 24)
    return show
