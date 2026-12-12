"""Chorus 2: "Step back, feathers dark, crown heavy on my head". The sky's drones are a crown, from one place and at one moment."""

import math

from mathutils import Matrix, Vector

from . import anamorph, city, finish, kit, likeness
from .build import Build
from .clock import lin, mix, pulse, seg
from .registry import shot
from .tempo4 import BACK, BUILT, CROWN, DARK, HEAD, HUSH, STEP, throb

HEIGHT, LENS, SIZE = 96.0, 85, 0.62             # over the streets; focal length; a drone's width
FACE = Vector((0.0, 0.0, 0.40))                 # his head, what the lens goes round
NEAR, FAR, LOW, LEFT = 0.5, 1.5, -0.07, 0.066    # how far the lens is before and after it steps back; how far under his head; how far aside it looks, at FAR
ANGLE = math.radians(-40)                       # how far round him: the other profile to D5's
WIDTH = 0.063                                   # half the crown's width, 1 metre ahead of the lens


def frame_at(far):
    """(eye, forward, right, up) of the lens when it is so far from his head. He faces -Y."""
    turn = Matrix.Rotation(ANGLE, 3, "Z")
    eye = FACE + turn @ Vector((0.0, -far, LOW * far / FAR))
    forward = turn @ Vector((LEFT / FAR, 1.0, (0.062 - LOW) / FAR)).normalized()
    right = forward.cross(Vector((0, 0, 1))).normalized()
    return eye, forward, right, right.cross(forward)


def far_at(t):
    """It creeps nearer, stands still in the stop, and steps back from "back" to "crown"."""
    share = lin(t, BACK, CROWN)
    return mix(NEAR + 0.03 * (1 - lin(t, STEP - 0.4, HUSH)), FAR, share ** 3 * (share * (6 * share - 15) + 10))


def crown():
    eye, *axes = frame_at(FAR)
    seen = FACE + Vector((0.0, -0.03, 0.05)) - eye
    ahead = seen.dot(axes[0])
    return anamorph.Crown(eye, axes, (seen.dot(axes[1]) / ahead, seen.dot(axes[2]) / ahead, WIDTH))


def when_frozen(t):
    """The drones' time: it stands still while everything stops."""
    return min(t, HUSH) if t < BACK else t - BACK + HUSH


def _ledge():
    stone = finish.plaster("#5E5666")
    Build().box((0, 0.25, -0.06), (1.0, 1.0, 0.12), stone).box((0, 0.3, -0.5), (0.8, 0.8, 0.8), stone).box((0, 3.0, -HEIGHT / 2 - 0.8), (7, 7, HEIGHT - 0.4), finish.plaster("#2A2638")).obj("ledge")


@shot("H5", STEP, BUILT)
def h5(s):
    town = city.City(s, ground=-HEIGHT, seed=23)
    _ledge()
    worn_by = crown()
    cloud, lamp = likeness.cloud_of("crown_dark", len(anamorph.outline()), ("gold", SIZE))
    warm = kit.lamp("AREA", (FACE, FACE), (0, "#FFC27A", 0.4))
    cold = kit.lamp("AREA", (FACE, FACE), (0, "#7F9CFF", 0.4))
    rim = kit.lamp("AREA", (FACE + Vector((-0.9, 0.5, 0.6)), FACE), (13, "#FF6A9E", 0.4))
    gold = kit.lamp("AREA", (FACE + Vector((-0.5, 0.7, 1.0)), FACE), (0, "#FFC24A", 0.5))
    eye, forward, right, up = frame_at(FAR)
    for lamp_, spot in ((warm, eye + right * 0.75 + up * 0.5), (cold, eye - right * 0.9 + up * 0.2 + forward * 0.4)):
        lamp_.location, lamp_.rotation_euler = spot, (FACE - spot).to_track_quat("-Z", "Y").to_euler()
    stop = BACK - HUSH

    def show(t):
        night, worn, still = seg(t, DARK - 0.1, DARK + 0.12), seg(t, CROWN - 0.03, CROWN + 0.08), when_frozen(t)
        town.show(still, pulse=0.6 * throb(t) * (t < HUSH or t > BACK))
        warm.data.energy, cold.data.energy, gold.data.energy, rim.data.energy = mix(15, 7, night), mix(5, 10, night), 26 * worn, mix(13, 9, night)
        cloud.move(worn_by.at(still, (BACK - stop, CROWN - stop)))
        kit.glow_level(lamp, 0.8 + 1.0 * worn + 1.6 * pulse(t, CROWN, 5) + 0.4 * throb(t) * worn)
        s.bird(t, base="upright", at=(0, 0, 0), crest=-1.0, dark=mix(0.25, 1.0, night), eye=0.55, brow=1.0, head_pitch=0.06, breath=0.5 + 0.35 * math.sin(2.2 * still))
        far, push = far_at(t), seg(t, HEAD - 0.6, BUILT + 0.3)
        eye, forward, _, _ = frame_at(far - 0.04 * push)
        s.cam(eye, eye + forward * 5, LENS * far / FAR * (1 - 0.1 * (1 - far / FAR)), focus=FACE + Vector((0, -0.03, 0)), fstop=mix(5.6, 22.0, seg(far, NEAR, FAR)), shake=0.003 * pulse(t, CROWN, 9), t=t)
    show.blur = [(BACK, CROWN, 12)]
    return show
