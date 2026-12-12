"""Chorus 2: "Watch a mimic bring down every nation!". The dark that covered the city in chorus 1 covers the world."""

import math

import bpy
from mathutils import Vector

from . import kit, planet
from .clock import lin, path
from .registry import shot
from .satellite import Satellite
from .tempo4 import BRING, DOWN, EVERY, HE, NATION, WATCH, beat

OUT = beat(195)                                                      # whatever is left goes out
FAR = planet.spot(*planet.FACING).normalized() * planet.RADIUS * 4.1
# over which longitude and latitude, and the logarithm of how high: in units the curve would dip into the ground before it climbs
LOW = ((WATCH, (31.4, 13.5, 0.75)), (138.0, (31.0, 21.0, 0.75)), (138.65, (30.6, 25.5, 0.9)), (139.05, (30.2, 24.0, 3.2)), (139.45, (30.0, 23.0, 4.85)), (NATION + 0.1, (30.0, 23.0, 5.17)), (HE + 0.1, (30.0, 23.0, 5.21)))
# what it looks at, the lens and its roll
LOOK = ((WATCH, (31.4, 22.0, 0.0, 22, 0.12)), (138.0, (31.0, 29.5, 0.0, 22, -0.05)), (138.6, (30.6, 32.0, -2.0, 22, -0.05)), (138.85, (30.3, 30.2, -8.0, 24, -0.02)), (139.1, (30.0, 26.0, -22.0, 28, 0.0)), (139.45, (30.0, 23.0, -59.0, 33, 0.0)),
        (NATION + 0.1, (30.0, 23.0, -60.0, 34, 0.0)), (HE + 0.1, (30.0, 23.0, -60.0, 34, 0.0)))


def dark(t):
    """The blackout's clock: it runs under us between "bring" and "down", the wings open from "every", whole on "nation"."""
    return 0.39 * lin(t, BRING - 0.4, DOWN) + 0.65 * lin(t, EVERY - 0.1, NATION + 0.02) + 0.7 * lin(t, OUT, OUT + 0.1)


def _only(things, name):
    group = bpy.data.collections.new(name)
    for thing in things:
        group.objects.link(thing)
    return group


def _craft(globe):
    """The satellite that passes close, lit by a sun of its own."""
    craft, root = Satellite(), kit.add(None)
    for part in craft.parts:
        if part.parent is None:
            part.parent = root
    root.rotation_mode = "QUATERNION"
    root.scale = [0.13] * 3
    root.location = planet.spot(32.12, 18.3, 2.36)
    root.rotation_quaternion = root.location.to_track_quat("Z", "Y")
    craft.aim(0.4, 0.6)
    east = Vector((0, 0, 1)).cross(root.location).normalized()
    group = _only(craft.parts, "craft")
    for way, look in ((-east + Vector((0, 0, -0.6)), (3.2, "#FFE0B0", 1.5)), (east + Vector((0, 0, -0.5)), (0.8, "#6F8CE0", 8))):
        sun = kit.lamp("SUN", (way * 10, (0, 0, 0)), look)
        sun.light_linking.receiver_collection = group
    moon = kit.lamp("SUN", (FAR + Vector((0, 0, 160)) - east * 160, (0, 0, 0)), (1.9, "#8FA8FF", 4))
    moon.data.use_shadow = False
    moon.light_linking.receiver_collection = _only([globe], "night")


@shot("H2", WATCH, HE)
def h2(s):
    earth = planet.Earth(s)
    _craft(earth.globe)
    s.camera.data.clip_start, s.camera.data.clip_end = 0.02, 6000

    def show(t):
        earth.dark(dark(t))
        eye, (*aim, lens, roll) = path(t, LOW), path(t, LOOK)
        s.cam(planet.spot(*eye[:2], math.exp(eye[2])), planet.spot(*aim), lens, roll=roll)
    show.blur = [(WATCH, BRING, 8), (BRING, NATION, 12)]
    return show
