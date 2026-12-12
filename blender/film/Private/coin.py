"""F2's coin, pure in t: flicked on its word, falls past the hand, bounces on its edge, rolls in a tightening curl, stops face on to the lens.

Its own floor: the lens looks along +Y and the coin ends on (0, 0). No bpy.
"""

import math

from . import tempo2
from .clock import lin, mix, seg

RADIUS, THICK, GRAVITY = 0.027, 0.0039, 9.81
START, CUT = tempo2.cut(1), tempo2.cut(2)
LEAVES, LANDS = tempo2.WORDS["coin"], tempo2.at(1, 2)   # the flick, on "coin"; its first touch, on a beat
END = CUT - 0.37                     # it stands face on from here, so the portrait can be read
TOP, OUT = 1.16, 0.65                # where the thumb leaves it, how fast it goes out
BOUNCE, FIRST_UP = 0.32, 1.6         # what a bounce keeps, speed after the first
FLIGHT = LANDS - LEAVES
UP = GRAVITY * FLIGHT / 2 - (TOP - RADIUS) / FLIGHT      # how fast it goes up, to be down on the beat
HOPS = [2 * FIRST_UP * BOUNCE ** k / GRAVITY for k in range(3)]
ROLLS = LANDS + sum(HOPS)            # from here on it never leaves the floor
FAST, SLOW = 1.25, 0.0               # roll speeds, first and last
SKEW, STEPS = 0.35, 400               # the way it goes at first, radians from -Y toward +X
CURL = 6                             # how late it turns: higher is later and quicker. The lens goes with it, so it can be low
ROLL = (FAST + SLOW) / 2 * (END - ROLLS)
FLIPS = 6.25                         # turns in the air; the quarter puts it on its edge


def heading(far):
    """Radians from -Y toward +X, `far` metres into the roll. It curls tighter as it slows."""
    return SKEW + (math.pi / 2 - SKEW) * lin(far, 0, ROLL) ** CURL


def curl(far):
    """Radians a metre."""
    return (math.pi / 2 - SKEW) * CURL * lin(far, 0, ROLL) ** (CURL - 1) / ROLL


def speed(t):
    return mix(FAST, SLOW, lin(t, ROLLS, END))


def distance(t):
    """Metres rolled since ROLLS, negative while it still hops."""
    if t < ROLLS:
        return FAST * (t - ROLLS)
    x = min(t, END) - ROLLS
    return FAST * x - (FAST - SLOW) / (END - ROLLS) * x * x / 2


def _track():
    """Points of the roll at equal steps, ending at (0, 0)."""
    step, spots = ROLL / STEPS, [(0.0, 0.0)]
    for k in range(STEPS, 0, -1):
        way = heading((k - 0.5) * step)
        x, y = spots[-1]
        spots.append((x - math.sin(way) * step, y + math.cos(way) * step))
    return spots[::-1]


TRACK = _track()


def ground(t):
    """Where it touches the floor, or what it is above."""
    if t < LANDS:
        x, y = ground(LANDS)
        back = OUT * (max(t, LEAVES) - LANDS)
        return x + math.sin(SKEW) * back, y - math.cos(SKEW) * back
    far = distance(t)
    if far <= 0:
        return TRACK[0][0] + math.sin(SKEW) * far, TRACK[0][1] - math.cos(SKEW) * far
    at = min(far / ROLL, 1.0) * STEPS
    k = min(int(at), STEPS - 1)
    return mix(TRACK[k], TRACK[k + 1], at - k)


def height(t):
    """Of the lowest point over the floor."""
    if t < LANDS:
        x = max(t, LEAVES) - LEAVES
        return TOP - RADIUS + UP * x - GRAVITY * x * x / 2
    start = LANDS
    for k, hop in enumerate(HOPS):
        if t < start + hop:
            x = t - start
            return FIRST_UP * BOUNCE ** k * x - GRAVITY * x * x / 2
        start += hop
    return 0.0


def lean(t):
    """Radians into the curve."""
    far = distance(t)
    return math.atan(speed(t) ** 2 * curl(far) / GRAVITY) if far > 0 else 0.0


def spin(t):
    """Radians rolled: from ROLLS on, distance over radius. It spins up over the hops. 0 at END, so it ends upright."""
    if t >= ROLLS:
        return (distance(t) - ROLL) / RADIUS
    rest = ROLLS - max(t, LANDS)
    return -(ROLL + FAST * (rest - rest * rest / (2 * (ROLLS - LANDS)))) / RADIUS


def flip(t):
    """Radians turned end over end in the air: flat on the thumb, on its edge when it lands."""
    return 2 * math.pi * FLIPS * lin(t, LEAVES, LANDS)


def yaw(t):
    """Its heading. It lands face on to the lens and pirouettes onto its way over the hops. Stopped, it rocks a little."""
    if t > END:
        return heading(ROLL) + 0.05 * math.exp(-9 * (t - END)) * math.sin(22 * (t - END))
    if t >= ROLLS:
        return heading(distance(t))
    return SKEW - (math.pi * 1.5 + SKEW) * (1 - seg(t, LANDS, ROLLS))


def centre(t):
    x, y = ground(t)
    way, tip = yaw(t), lean(t)
    inward = RADIUS * math.sin(tip)
    return x + math.cos(way) * inward, y + math.sin(way) * inward, height(t) + RADIUS * math.cos(tip)
