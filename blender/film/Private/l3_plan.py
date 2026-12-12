"""L3 in numbers (no bpy): the box on the pane, its four strokes, where the chalk is, where he stands and how."""

import math

from stochastic import SCALE

from . import writing
from .clock import mix, seg
from .tempo5 import CLOSE, D, E, L3, Q

FACE = -1.994                                             # y of the pane's outer face; he is on the +Y side of it
PLATE = 0.012                                             # top of the brass plate he stands on, over the rim
SIDE = 0.1175                                             # between the short bars over the door (x 0 and 0.235): none crosses the box
CENTRE, HALF = (SIDE, PLATE + 0.65 * SCALE), (0.06, 0.056)  # the box on the pane (x, z) and half its sides
LENS = (SIDE, FACE - 1.95, 0.436)                          # so the reflection of CHIEF's face falls in the box
CHIEF = (SIDE, -4.25, -1.8)                                # he stands behind the lens
REACH = 0.16                                              # half the side of the picture of him, on the pane
STROKES = ((Q - 0.05, Q + 0.28), (E - 0.05, E + 0.26), (D - 0.04, D + 0.22), (CLOSE - 0.17, CLOSE))
ROOT, YAW = (SIDE - 0.095, FACE + 0.55 * SCALE, PLATE), -0.3
BREATH = (227.55, 228.35)
LIFT, TOUCH = (228.45, 229.35), (229.5, 229.78)
AWAY = (CLOSE + 0.08, CLOSE + 0.3)
LAST = 28                                                 # number of the last picture of his reflection, every 4th frame


def corner(k):
    """Top left, as the lens sees it, then clockwise."""
    x, z = ((-1, 1), (1, 1), (1, -1), (-1, -1))[k % 4]
    return (CENTRE[0] + x * HALF[0], CENTRE[1] + z * HALF[1])


def drawn(t):
    """How much of each stroke there is."""
    return [seg(t, *span) for span in STROKES]


def tip(t):
    """Where the chalk's tip is on the pane (x, z), and how far off it."""
    spot = corner(0)
    for k, share in enumerate(drawn(t)):
        if share > 0:
            spot = mix(corner(k), corner(k + 1), share)
    off = 0.03 * (1 - seg(t, *TOUCH)) + 0.035 * seg(t, *AWAY)
    return (*spot, off)


def target(t):
    x, z, off = tip(t)
    return (x, FACE + 0.0005 + off, z)


def fogged(t):
    """(how thick his breath is on the glass, how far in from its edge it has cleared)."""
    return seg(t, BREATH[0] + 0.1, BREATH[1]), seg(t, 228.9, CLOSE + 0.1)


def number(t):
    return min(max(int((t - L3) * 6), 0), LAST)


def pose(t):
    """The fields that put the chalk's tip where it has to be. Before LIFT both feet are down."""
    x, z, _ = tip(t)
    high = (z - CENTRE[1]) / HALF[1]
    up, back, breathe = seg(t, *LIFT), seg(t, *AWAY), math.sin(math.pi * seg(t, BREATH[0] - 0.35, BREATH[1] + 0.35))
    fields = {"base": "king", "wear": ("crown", "chalk"), "posture": 0.5 + 0.12 * high * up - 0.15 * breathe, "crest": 0.8, "eye": 0.75, "dark": 1.0, "brow": 1.0,
              "foot_turn": 0.0, "chalk": 0.16, "raise_foot": 1.0, "grip": 1.0, "tail_lift": 0.6, "breath": 0.5 + 0.5 * breathe, "jaw": 0.28 * seg(t, *BREATH) * (1 - seg(t, BREATH[1], BREATH[1] + 0.25)),
              "head_yaw": mix(mix(0.3, 0.55 + 1.6 * (x - CENTRE[0]), up), 0.32, back), "head_pitch": mix(0.12 + 0.1 * breathe, mix(0.26 - 0.06 * high, 0.02, back), up)}
    base = fields.pop("base")
    solved = writing.touching(target(t), (ROOT, YAW), fields)
    return solved | {"base": base, "raise_foot": up}
