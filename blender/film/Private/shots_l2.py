"""Outro: "Just predicting the next move in your machine". Him on the throne, in the one spot and the cold light where the monitor stood (the monitor is gone: it read as a second throne)."""

from mathutils import Vector

from . import kit, l12_set, l2_act
from .clock import mix, seg
from .registry import shot
from .tempo5 import L2, L3

FACE = Vector((0.0, -0.02, 1.9))
EYE = (Vector((-1.5, -2.62, 1.82)), Vector((-1.08, -1.86, 1.9)))     # 50 mm, a slow push with a slight rise
AIM = (Vector((-0.2, 0.03, 1.79)), Vector((-0.17, 0.03, 1.83)))
SCREEN = (-0.77, -0.3, 1.86)                                         # where the monitor's light comes from


def light(s):
    """The one spot of K8, a cold edge, and the screen's own light on him."""
    kit.lamp("SPOT", ((-0.6, -2.0, 7.0), (0, 0.0, 1.7)), (900, "#FFD6A0", 22))
    kit.lamp("AREA", ((1.3, 0.8, 2.6), FACE), (22, "#8C98FF", 0.5))
    kit.lamp("AREA", ((-1.2, -1.2, 2.1), FACE), (7, "#FFE0B8", 0.4))


def build(s):
    chair = l12_set.build(s)
    light(s)
    seat = l12_set.seat(chair)

    def act(t):
        s.bird(t, at=seat, **l2_act.pose(t))
    return act


@shot("L2", L2, L3)
def l2(s):
    act = build(s)
    glow = kit.lamp("AREA", (Vector(SCREEN) + Vector((-0.03, -0.1, 0)), FACE + Vector((0, 0, -0.1))), (1.6, "#A8C4FF", 0.3))
    glow.data.use_shadow, glow.data.specular_factor = True, 0.0

    def show(t):
        act(t)
        push = seg(t, L2 - 0.6, L3 + 0.6)
        eye = EYE[0].lerp(EYE[1], push)
        s.cam(eye, AIM[0].lerp(AIM[1], push), 50, focus=FACE, fstop=mix(7.1, 7.1, push))
    return show
