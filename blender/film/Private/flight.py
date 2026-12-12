"""The way down, 55.19-57.92: he leaps on "dark", stoops down the tower's face, pulls out of it, and is on the ground on the drop."""

from mathutils import Vector

from . import landing
from .clock import path, seg
from .tempo import DARK, DROP, STO

LEAP = DARK
START = Vector((0.0, 0.405, landing.SILL))  # where he stands on the ledge, his toes at its edge
TIME = DROP - LEAP
# his speed ahead and up, m/s, at seconds after the leap. The fastest speed down is whatever brings him to the ground on the drop
AHEAD = ((0, 3.2), (0.5, 2.3), (1.4, 3.0), (1.9, 14.0), (2.35, 38.0), (TIME - 0.1, 12.0), (TIME, 5.0))
LEAN = ((LEAP - 0.14, (0.0,)), (LEAP, (0.1,)), (LEAP + 0.3, (0.8,)), (LEAP + 0.62, (1.55,)), (LEAP + 0.95, (2.35,)), (STO - 0.5, (2.4,)),
        (STO, (1.5,)), (STO + 0.22, (0.5,)), (DROP - 0.06, (-0.16,)), (DROP + 0.12, (0.0,)))


def _gone(keys, u):
    """How far a speed that goes straight from key to key takes him in u seconds."""
    way = 0.0
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if u <= a:
            break
        x = min(u, b) - a
        way += va * x + (vb - va) * x * x / (2 * (b - a))
    return way


def _down(fastest):
    return ((0, 2.5), (0.27, 0.0), (0.75, -8.0), (1.95, -fastest), (TIME - 0.12, -11.0), (TIME, -5.0))


def _fastest():
    fall = landing.SILL - landing.SQUARE
    none, one = (_gone(_down(v), TIME) for v in (0.0, 1.0))
    return (none + fall) / (none - one)


_UP = _down(_fastest())
SPOT = START + Vector((0, _gone(AHEAD, TIME), _gone(_UP, TIME)))  # where he lands


def place(t):
    """Where his feet are."""
    u = min(max(t - LEAP, 0.0), TIME)
    return START + Vector((0, _gone(AHEAD, u), _gone(_UP, u)))


def pose(t):
    """What his body does on the way down and as he lands: the wings beat once, shut for the stoop, and brake."""
    beat = seg(t, LEAP, LEAP + 0.13) * (1 - seg(t, LEAP + 0.15, LEAP + 0.34))
    tuck = 0.86 * seg(t, LEAP + 0.5, LEAP + 1.0) * (1 - seg(t, STO - 0.06, STO + 0.16))
    land = seg(t, DROP - 0.05, DROP + 0.05)
    rise = seg(t, DROP + 0.45, DROP + 1.5)
    return {"posture": 1 - 0.8 * land * (1 - rise), "lean": path(t, LEAN)[0], "fold": 0.34 * beat + tuck + 0.2 * rise, "crouch": land * (1 - 0.8 * rise),
            "tail_lift": -0.3 * seg(t, LEAP - 0.2, LEAP - 0.04) * (1 - seg(t, LEAP + 0.35, LEAP + 0.7)) + 0.35 * seg(t, STO, STO + 0.2) * (1 - land) + 0.1 * land, "crest": 0.2 + 0.7 * seg(t, STO, DROP)}
