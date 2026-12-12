"""Chorus 2: "Built an empire off the words you said". Banners made of their sentences, and the sentences make his face."""

import math

from mathutils import Vector

from . import city, kit
from .banners import Banner
from .build import Build
from .clock import lin, mix, moves, pulse, seg, spring
from .registry import shot
from .tempo4 import BUILT, EMPIRE, KEEP, SAID, beat, throb

BEAM = Vector((0.0, 582.0, 40.0))                                    # the middle of the great banner's hem, between two towers of the avenue
GREAT, SMALL = (18.0, 31.0), (8.0, 13.8)
LET_GO, TAUT = 150.5, 151.55                                         # the great one
ROLLED = 0.055                                                       # of it that shows while it is rolled up
# along the avenue, and the top of the tower's wall on each side (left, right), and when they are taut
SIDES = ((571.0, (42.0, 56.0), beat(222)), (562.2, (42.0, 56.0), beat(223)), (527.0, (35.0, 35.0), beat(224)), (513.5, (35.0, 35.0), SAID))
FALLS = 0.6                                                          # seconds a small one takes
CLOSE = BEAM + Vector((0.18, -1.55, -0.1))
KEYS = (((BUILT, (*CLOSE, *(BEAM + Vector((0.05, 0, -0.22))), 50)), (LET_GO, (*(CLOSE + Vector((0, -0.1, -0.06))), *(BEAM + Vector((0.05, 0, -0.26))), 50))),
        ((LET_GO, (*(CLOSE + Vector((0, -0.1, -0.06))), *(BEAM + Vector((0.05, 0, -0.26))), 50)), (150.85, (0.6, 578.4, 38.3, 0.1, 582, 36.6, 38)), (151.2, (1.2, 572.5, 29.5, 0.2, 582, 27.5, 28)),
         (151.55, (0.9, 556.0, 18.5, 0.1, 582, 20.0, 24)), (152.0, (0.2, 514.0, 18.0, 0, 582, 23.5, 29)), (SAID, (0.0, 483.0, 22.0, 0, 582, 26.6, 37)), (KEEP + 0.1, (0.0, 478.0, 22.4, 0, 582, 27.0, 38.5))))


def great_share(t):
    return ROLLED + (1 - ROLLED) * lin(t, LET_GO, TAUT) ** 2


def small_share(t, taut):
    return 0.03 + 0.97 * lin(t, taut - FALLS, taut) ** 2


def ringing(t, taut):
    """A taut cloth's swing: it starts on the snap and dies away."""
    late = max(t - taut, 0.0)
    return math.exp(-3.5 * late) * math.sin(15 * late) * min(late * 12, 1)


def _beam():
    steel = kit.mat("#1A1826", rough=0.4, metal=0.5)
    shape = Build().box((0, 0.3, 0.28), (24.4, 0.5, 0.5), steel)
    for x in (-11.6, 11.6):
        shape.box((x, 0.3, 0.28), (0.8, 0.9, 1.2), steel)
    shape.obj("banner_beam", BEAM)


def _small():
    """Along both walls of the avenue, each close to the wall and facing it."""
    made = []
    for y, tops, taut in SIDES:
        for side, top in zip((-1, 1), tops):
            banner = Banner((side * 11.75, y, top - 4.0), SMALL)
            banner.root.rotation_euler = (0, 0, -side * math.pi / 2)
            made.append((banner, taut))
    return made


@shot("H6", BUILT, KEEP)
def h6(s):
    town = city.City(s, ground=0.0, seed=5)
    _beam()
    great, small = Banner(BEAM, GREAT, detail=True), _small()
    s.camera.data.clip_start = 0.05
    kit.lamp("SUN", ((0.5, -60, 24), (0, 0, 0)), (1.5, "#FFE2B8", 3))
    kit.lamp("SUN", ((30, -10, 30), (0, 0, 0)), (0.3, "#6E8CFF", 4))
    for side in (-1, 1):
        kit.lamp("AREA", ((-side * 8, 540, 40), (side * 12, 540, 34)), (5200, "#FFE2B8", 8))
    near = kit.lamp("AREA", (CLOSE + Vector((-0.6, -0.6, 0.9)), BEAM), (30, "#FFDDB4", 0.6))
    crest = BEAM + Vector((0, 0.3, 0.55))
    for off, power, code in (((-1.0, -1.2, 0.5), 30, "#FFC27A"), ((0.9, 1.0, 0.6), 45, "#7F9CFF")):
        kit.lamp("AREA", (crest + Vector(off), crest + Vector((0, 0, 0.2))), (power, code, 0.5))

    def show(t):
        town.show(t, pulse=0.6 * throb(t))
        great.show(great_share(t), ringing(t, TAUT))
        for banner, taut in small:
            banner.show(small_share(t, taut), ringing(t, taut))
        near.data.energy = 30 * (1 - seg(t, LET_GO, EMPIRE))
        s.bird(t, base="upright", at=crest - Vector((0, 0, 0.02)), crest=-1.0, dark=0.9, fold=1 - min(spring(t, SAID - 0.12, 9), 1.0), head_pitch=0.2)
        x, y, z, *aim, lens = moves(t, *KEYS)
        far = seg(t, LET_GO, 151.2)
        s.cam((x, y, z), aim, lens, focus=mix(tuple(BEAM), (0, 582.0, 22.0), far), fstop=mix(5.6, 16.0, far), roll=mix(0.0, 0.06, seg(t, 150.6, 151.2)) * (1 - seg(t, 151.4, 152.2)),
              shake=0.03 * sum(pulse(t, taut, 9) for _, _, taut in SIDES) + 0.05 * pulse(t, TAUT, 8), t=t)
    show.blur = [(LET_GO, SAID, 12)]
    return show
