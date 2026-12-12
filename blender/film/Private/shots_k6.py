"""Chorus 3: "Built an empire off the words you said". A country of paper that says PARROT; on SAID its last tower is finished."""

from mathutils import Vector

from . import k6
from .clock import moves, pulse
from .registry import shot
from .tempo5 import EMPIRE, K6, K7, SAID, WORDS, beat

UP = [beat(363.5 + 0.5 * k) for k in range(6)]        # a letter each half beat, whole just after "empire"
KEYS = (((K6, (0.0, -165, 222, 0.0, 205, 0, 18)), (EMPIRE, (0.0, -165, 214, 0.0, 215, 2, 18)), (UP[-1], (0.0, -150, 196, 0.0, 230, 8, 18)), (WORDS, (0.8, -8, 64, 0.0, 330, 42, 18)),
         (SAID, (0.6, 48, 46, 0.0, 400, 70, 19)), (K7 + 0.1, (-0.4, 165, 17, 0.0, 438, 68, 20))),)


@shot("K6", K6, K7)
def k6_shot(s):
    s.camera.data.clip_start, s.camera.data.clip_end = 0.5, 12000
    k6.air.light(s.scene)
    country, last, sheets = k6.Country(), k6.Last(), k6.Sheets()

    def show(t):
        country.show(t, UP)
        last.show(t, SAID)
        sheets.show(t, SAID)
        x, y, z, *aim, lens = moves(t, *KEYS)
        s.cam((x, y, z), Vector(aim), lens, shake=0.5 * pulse(t, SAID + 0.06, 6), t=t)
    show.blur = [(EMPIRE, K7, 12)]
    return show
