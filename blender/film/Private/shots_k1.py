"""Chorus 3: "Stochastic! Yeah, you call it imitation". Out of the lamp's white disc, down the beam to his feet: the crown comes down with us, and he lifts his head under it."""

import math

from mathutils import Vector

from . import k1_bearers as bearers
from . import k1_court, kit
from .clock import lin, mix, path, pulse, seg
from .registry import shot
from .tempo5 import DROP, IMITATION, K1, K2, YEAH, count, throb

STAND, YAW = Vector((0.0, -0.66, k1_court.HIGH)), math.pi - 0.42      # on the top ring, his back to the rows
LET_GO = DROP + 0.2
IRIS = (K1, K1 + 0.42)                                               # ten frames: it closes, not pops
FALL = (K1 + 0.06, DROP)
HIGHEST, LANDED = 8.4, 0.6                                           # how far the lens is from his head, along the fall: landed, it is clear of the throne's front
BOW = ((K1, (0.3,)), (DROP - 0.02, (0.26,)), (DROP + 0.12, (0.44,)), (YEAH - 0.35, (0.36,)), (YEAH + 0.3, (-0.16,)), (IMITATION + 0.4, (-0.1,)), (K2 + 0.2, (-0.12,)))
BEAM = "#FFE7BE"


def crown_lift(t):
    """How far above its seat the crown is, metres. It touches on the drop, still moving."""
    return 0.9 * (1 - lin(t, K1 - 0.5, DROP)) ** 1.5 if t < DROP else 0.0


def pose(s, t):
    lift = seg(t, YEAH - 0.3, YEAH + 0.3)
    s.bird(t, base="king", at=STAND, yaw=YAW, crown_lift=crown_lift(t) / 0.27, crest=-1.0, dark=1.0, head_pitch=path(t, BOW)[0], head_yaw=0.16 * lift, brow=1.0, tail_lift=0.04,
           eye=0.34 + 0.4 * lift, crouch=0.14 * seg(t, DROP - 0.02, DROP + 0.1) * (1 - seg(t, DROP + 0.25, YEAH)), posture=mix(0.86, 1.0, lift), breath=0.5 + 0.4 * math.sin(2.2 * t))


def bear(pair, t, left):
    """The two drones hold the rim down to his head, open, and go up and out of the picture. left: where they let go."""
    opened, gone = seg(t, LET_GO, LET_GO + 0.12), lin(t, LET_GO + 0.1, LET_GO + 1.25) ** 2
    for one in pair:
        spot = left[one.side] if t > LET_GO else bearers.rim(one.side, YAW)
        out = Vector((math.cos(YAW), math.sin(YAW), 0)) * one.side
        one.place(spot + Vector((0, 0, 0.0)) + out * (0.04 * opened * seg(t, LET_GO + 0.1, LET_GO + 0.3) + 1.1 * gone) + Vector((0, 0, 0.05 * seg(t, LET_GO + 0.1, LET_GO + 0.3) + 1.3 * gone)), YAW, (opened, 0.35 * gone, t))


def levels(t):
    """The rig: all on, throbbing; from YEAH a dark half goes round it, one lamp after the other."""
    sweep, turn = seg(t, YEAH - 0.05, YEAH + 0.1), count(t) * 8
    return [mix(1.0, 0.25 + 1.2 * max(0.0, math.cos(2 * math.pi * (k - turn) / 16)) ** 2, sweep) * (0.8 + 0.35 * throb(t)) for k in range(16)]


class Disc:
    """The white disc the shot opens in: the lamp we fell out of, its iris closing. Held before the lens."""

    def __init__(self, s):
        from .build import Build
        self.camera = s.camera
        self.glass = kit.mat("#FFF2DA", glow=9.0, alpha=0.999, key="k1_disc")
        self.thing = Build().disc((0, 0, 0), 1.0, self.glass).obj("k1_disc")

    def show(self, t):
        x = lin(t, *IRIS)
        self.thing.hide_render = x >= 1
        size = mix(0.62, 0.05, x ** 1.6)
        self.thing.matrix_world = self.camera.matrix_world @ _scaled(size)
        kit.see_through(self.glass, 1 - seg(t, IRIS[0] + 0.06, IRIS[1]))


def _scaled(size):
    from mathutils import Matrix
    return Matrix.Translation((0, 0, -0.3)) @ Matrix.Diagonal((size, size, size, 1))


def lens(t):
    """(eye, target) of the fall: the way to him is keyed as its logarithm, and swings from straight down to just above the floor."""
    share = lin(t, *FALL)
    far = HIGHEST * (LANDED / HIGHEST) ** min(share / 0.65, 1.0) ** 1.35       # then it swings round his head at that distance
    tilt, side = mix(math.radians(88), math.radians(-19), seg(share, 0.12, 1.0)), math.radians(62) - 0.12 * seg(t, DROP, K2)
    if far * math.cos(tilt) > LANDED:                                            # never further out than where it lands: the throne is right behind that
        tilt = math.acos(LANDED / far)
    head = STAND + Vector((0, 0, mix(0.3, 0.34, share)))
    way = Vector((math.cos(side) * math.cos(tilt), math.sin(side) * math.cos(tilt), math.sin(tilt)))
    left = Vector((math.sin(side), -math.cos(side), 0)) * 0.13 * seg(share, 0.7, 1.0)      # landed, he stands in the right third, the cage in the left
    return head + way * far, head + left


@shot("K1", K1, K2)
def k1(s):
    set_ = k1_court.court(s)
    disc, eyes = Disc(s), kit.mat("#FFB25E", glow=4.0, key="bearer_eye")
    pose(s, LET_GO)
    pair = [bearers.Bearer(side, eyes) for side in (-1, 1)]
    left = {side: bearers.rim(side, YAW) for side in (-1, 1)}
    face = STAND + Vector((0, 0, 0.4))
    key = kit.lamp("AREA", (face + Vector((0.9, 0.35, 0.7)), face), (9, "#FFD9A8", 0.5))
    kit.lamp("AREA", (face + Vector((-0.7, -0.4, 0.9)), face), (16, "#8FA6FF", 0.4))
    kit.lamp("AREA", (face + Vector((0.3, 0.45, 0.1)), face), (2.0, "#FFB25E", 0.4))

    def show(t):
        pose(s, t)
        bear(pair, t, left)
        set_.levels(levels(t))
        key.data.energy = 9 * (0.8 + 0.4 * throb(t))
        eye, target = lens(t)
        s.cam(eye, target, 18, focus=STAND + Vector((0, 0, 0.4)), fstop=8.0, shake=0.03 * pulse(t, DROP, 8), t=t)
        disc.show(t)
    show.blur = [(FALL[0], DROP, 24)]
    return show
