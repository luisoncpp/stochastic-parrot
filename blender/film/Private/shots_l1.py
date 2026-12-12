"""Outro: "Gold on the medal, red light on the screen". C1's frame again: the medal where he dropped it, and a camera that still films it."""

import math

from mathutils import Vector

from . import kit, l1_camera, l1_medal, l12_set
from .clock import mix, pulse, seg
from .registry import shot
from .tempo5 import L1, L2, MEDAL, SCREEN

FOOT, HIGH = (1.55, 3.1, 0.0), 0.4                         # the camera on its pedestal, run down low
LOW, DOWN = 0.035, math.radians(-3)                        # C1's height; tilted up a little: the medal at the foot, the throne whole
TALLY_HIGH = HIGH + 0.25                                   # its lamp, near enough


def _lens():
    """On the line from the tally through the medal, where the gold mirrors the lamp: the camera that blinks is in the frame and in the medal."""
    way = (l1_medal.SPOT - Vector(FOOT)).xy
    far = way.length * LOW / TALLY_HIGH
    way.normalize()
    return l1_medal.SPOT + Vector((way.x * far, way.y * far, LOW)), math.atan2(-way.y, -way.x)


LENS, AHEAD = _lens()                                      # the throne falls in the left third
ON = ((MEDAL - 0.02, MEDAL + 0.5), (SCREEN - 0.02, SCREEN + 0.5))


def tally(t):
    """How far its lamp is on: a blink on each word."""
    return max(seg(t, a, a + 0.06) * (1 - seg(t, b, b + 0.1)) for a, b in ON)


@shot("L1", L1, L2)
def l1(s):
    chair = l12_set.build(s)
    l1_medal.disc(), l1_medal.ribbon(), l1_medal.dust()
    filmer = l1_camera.Camera(FOOT, HIGH, l1_medal.SPOT)
    spot = l1_medal.SPOT
    kit.lamp("AREA", (spot + Vector((-0.5, 0.25, 0.42)), spot), (2.2, "#FFCF8E", 0.16))
    kit.lamp("AREA", ((-2.2, 2.6, 4.6), (0.0, 0.0, 1.6)), (150, "#8FA0FF", 0.8))
    kit.lamp("SPOT", ((-0.8, -1.6, 6.8), (0.0, 0.0, 1.2)), (900, "#FFD6A0", 20))     # K8's one spot, beyond him: throne and bird edged in gold
    kit.lamp("AREA", ((2.4, 4.2, 2.6), (FOOT[0], FOOT[1], 0.6)), (14, "#8FA0FF", 0.8))
    s.bird(L1, base="king", at=l12_set.seat(chair), sit=1.0, eye=0.7, crest=0.8, head_pitch=0.05)
    aim = LENS + Vector((math.cos(AHEAD), math.sin(AHEAD), -math.tan(DOWN)))

    def show(t):
        filmer.show(tally(t))
        near = seg(t, L1, L2 + 1.0)
        eye = LENS + Vector((math.cos(AHEAD), math.sin(AHEAD), 0)) * 0.006 * near
        s.cam(eye, aim, 18, focus=spot, fstop=mix(16.0, 18.0, pulse(t, MEDAL)))
    return show
