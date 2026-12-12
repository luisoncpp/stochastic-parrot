"""C2: the harmless face turns. A dolly zoom, his head staying put in the frame while the hall falls away behind it, and his shadow grows."""

import math

import bpy
from mathutils import Vector

from . import kit
from .clock import lin, mix, path, pulse, seg
from .tempo import beat

START, END = beat(27.5), beat(20) - 0.06    # of the camera's move
LONG, WIDE = 100.0, 16.0                    # millimetres
NEAR = 0.0119                               # metres from his face for each millimetre of lens: what keeps his head's size
# brow, eye, head's pitch, crest: each goes a step further on a beat
FACE = ((beat(28), (0.0, 0.95, 0.0, 0.42)), (beat(26), (0.0, 0.95, 0.0, 0.42)), (beat(25.4), (0.3, 0.8, 0.05, 0.25)), (beat(24), (0.38, 0.74, 0.07, 0.22)),
        (beat(23.5), (0.7, 0.6, 0.13, 0.4)), (beat(22), (0.76, 0.54, 0.15, 0.45)), (beat(21.6), (1.0, 0.4, 0.2, 0.75)), (beat(20), (1.0, 0.38, 0.21, 0.8)))
OUT = (26, 25, 24, 23, 22)                  # the beats on which the hall's lamps go out, one after the other


def zoomed(t):
    """How far the dolly zoom has gone, 0 to 1: slow at first, hardest into the last beat, and it lands."""
    x = lin(t, START, END)
    return x ** 1.7 * (2.7 - 1.7 * x)


def projected(t):
    """The projector goes out with the first of the hall's lamps, all the way: its box (B8) would glow on in the dark and over his shadow."""
    return 1 - seg(t, beat(OUT[0]), beat(OUT[0] - 0.3))


def _spare(lamp, root):
    """The lamp doesn't light the bird, but he still throws its shadow."""
    spared = bpy.data.collections.new("spared")
    for part in root.children_recursive:
        spared.objects.link(part)
    lamp.light_linking.receiver_collection = spared
    for link in spared.collection_objects:
        link.light_linking.link_state = "EXCLUDE"


class Turn:
    def __init__(self, s, stood, heading):
        """stood: where his feet are. heading: the yaw he stands at."""
        self._s, self._stood, self._heading = s, stood, heading
        self._ahead = Vector((math.sin(heading), -math.cos(heading), 0))
        self._right = Vector((-self._ahead.y, self._ahead.x, 0))  # the picture's
        self._face = stood + Vector((0, 0, 0.3)) + self._ahead * 0.06
        self._room = [(lamp.data, lamp.data.energy) for lamp in s.scene.objects if lamp.type == "LIGHT"]
        self._warm = self._lamp((0.9, 0.45, 0.45), (18, "#FFC27A", 0.4))
        self._rim = self._lamp((-0.5, 0.75, 0.5), (4, "#9FB0FF", 0.3))
        self._low = kit.lamp("SPOT", (self._spot(0.9, -0.4, -0.16), self._face), (0, "#9DB2FF", 95))
        self._shadow = kit.lamp("SPOT", (self._spot(0.9, -0.4, -0.16), self._face), (0, "#9DB2FF", 110))
        self._shadow.data.shadow_soft_size = 0.02
        _spare(self._shadow, s.bird(START, base="meek", at=stood, yaw=heading))

    def _spot(self, ahead, right, up):
        return self._face + self._ahead * ahead + self._right * right + Vector((0, 0, up))

    def _lamp(self, place, look):
        return kit.lamp("AREA", (self._spot(*place), self._face), look)

    def show(self, t):
        x = zoomed(t)
        self._light(t, x)
        brow, eye, pitch, crest = path(t, FACE)
        self._s.bird(t, base="meek", at=self._stood, yaw=self._heading, brow=min(max(brow, 0), 1), eye=eye, crest=crest, head_pitch=pitch,
                     head_yaw=-0.4 + 0.22 * x, head_tilt=-0.1 * x, fold=1 - 0.14 * seg(t, beat(22), beat(21.2)), breath=0.5 + 0.4 * math.sin(t * 2), tail_lift=0.05)
        self._shoot(t, x)

    def _light(self, t, x):
        left = [1 - seg(t, beat(k), beat(k - 0.3)) for k in OUT]
        for i, (lamp, energy) in enumerate(self._room):
            lamp.energy = energy * mix(0.06, 1.0, left[i % len(left)])
        self._s.air("#8F98C8", mix(0.12, 0.4, sum(left) / len(left)))
        self._warm.data.energy = 18 * left[1]
        self._rim.data.energy = mix(4, 22, seg(t, beat(25), beat(21)))
        self._low.data.energy = 42 * seg(t, beat(25.6), beat(22))
        self._shadow.location = self._spot(mix(2.6, 0.5, x), mix(-0.75, -0.2, x), mix(-0.2, -0.225, x))
        self._shadow.data.energy = 620 * seg(t, beat(26), beat(23.5))

    def _shoot(self, t, x):
        lens = LONG * (WIDE / LONG) ** x
        far = NEAR * lens * mix(1.0, 1.28, x)  # nearer than this his head, which is deep, would swell
        eye = self._spot(far, 0.2 * far, mix(-0.2, -0.32, x) * far)
        aim = self._face + self._right * mix(0.077, 0.27, x) * far + Vector((0, 0, mix(0.03, 0.2, x) * far))
        kicks = sum(pulse(t, beat(k), 9) for k in OUT)
        self._s.cam(eye, aim, lens, focus=self._face + self._ahead * 0.05 * min(far, 1), fstop=mix(5.6, 9.0, x), roll=-0.13 * x, shake=0.0025 * far * kicks, t=t)
