"""Bridge, "Drop the heavy bars of a golden cage": over the rim and his shoulder, then from the floor of the pit."""

import math

from mathutils import Vector

from . import captive, kit
from .clock import mix, pulse, seg
from .registry import shot
from .tempo_bridge import BARS, CAGE, GOLDEN, HEAVY, SNAP

LOOKS_UP = (BARS - 0.15, BARS + 0.12)


@shot("I6", HEAVY, GOLDEN)
def i6(s):
    set_ = captive.Captive(s)
    shade = captive.Shade(set_.top)

    def show(t):
        set_.show(t)
        set_.lair.eyes(0.0)
        shade.show(seg(t, HEAVY + 0.1, BARS - 0.1))
        up = seg(t, *LOOKS_UP)
        set_.person.put(captive.STAND, math.pi).look(0.1, mix(-0.3, -0.75, up)).mood(mix(-0.7, 0.5, up), -0.2).glance(0, 0.4).speak(0.0)
        captive.hips(set_.person, 1 - 0.4 * up)
        captive.waits(set_, t)
        s.cam((-1.0, -1.12, 0.62), (-0.12, -2.5, 0.1), 28, focus=(-0.2, -2.3, 0.0), fstop=5.6)
    return show


@shot("I7", GOLDEN, SNAP)
def i7(s):
    set_ = captive.Captive(s)
    s.camera.data.clip_start = 0.01
    kit.lamp("AREA", (captive.PERCH + Vector((0.5, -0.2, 0.9)), captive.PERCH + Vector((0, 0, 0.3))), (9, "#FFD9A0", 0.3))

    def show(t):
        set_.show(t)
        set_.lair.eyes(0.0)
        late = seg(t, CAGE + 0.22, CAGE + 0.5)
        duck = pulse(t, CAGE, 9)
        set_.person.put(captive.STAND + Vector((0, 0, 0)), math.pi + 0.15 * late, lean=0.05 * duck)
        set_.person.look(-0.9 * late, mix(-0.75, -0.1, late) + 0.35 * duck, 0.0).mood(mix(0.5, -0.9, late), -0.4).glance(0, 0.1).speak(0.0)
        captive.hips(set_.person, 0.6 + 0.4 * late)
        captive.waits(set_, t)
        s.cam((-0.55, -4.03, -1.56), (-0.08, -2.6, mix(-0.1, -0.22, seg(t, CAGE, CAGE + 0.5))), 16, focus=(-0.1, -2.8, -0.4), fstop=8.0, shake=0.045 * captive.shaken(t), t=t)
    show.blur = [(GOLDEN, CAGE + 0.15, 12)]
    return show
