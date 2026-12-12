"""Stochastic's profile as a coin's relief: a height over every point of the field, in one skin. No bpy.

Drawn from the bird's own measures (stochastic's head and beak): a round head, a hooked beak that grows out of it, a slit eye under a
brow, three crest feathers. Millimetres on a 22 mm coin, y right and z up, looking right.
"""

import math

import numpy as np

HIGH, GROWN = 0.9, 1.1                                # how far it stands over the field, how much larger it is than drawn
HEAD = [(-1.2, 0.2, 5.5), (-1.0, 0.0, 5.6)]
NECK = [(-1.4, -0.6, 5.2), (-2.3, -5.0, 5.4), (-3.0, -9.0, 6.6), (-3.4, -13.0, 8.2)]
UPPER = [(3.1, 0.5, 2.35), (4.0, 0.8, 2.6), (5.5, 0.4, 2.25), (6.8, -0.9, 1.65), (7.3, -2.6, 1.05), (7.1, -4.0, 0.55), (6.6, -5.1, 0.1)]
LOWER = [(2.0, -2.6, 1.3), (3.1, -2.9, 1.3), (4.5, -3.2, 0.95), (5.3, -3.3, 0.5)]
CREST = [((-2.0, 4.3), math.radians(98), 8.2), ((-3.6, 3.7), math.radians(146), 8.0), ((-2.8, 4.2), math.radians(121), 10.0)]
BROW = [(1.7, 2.5, 0.35), (0.3, 3.3, 0.6), (-1.6, 3.95, 0.5), (-3.6, 4.0, 0.15)]
EYE, SLIT = (-0.95, 0.35), (0.95, 1.8)
CUT = -11.4                                           # the portrait is cut off here


def _along(knots, count=48):
    """Points of a smooth run through knots, each a list of numbers."""
    knots = np.array(knots, float)
    steps = np.linspace(0, len(knots) - 1, count)
    padded = np.vstack([2 * knots[0] - knots[1], knots, 2 * knots[-1] - knots[-2]])
    made = []
    for u in steps:
        k = min(int(u), len(knots) - 2)
        a, b, c, d = padded[k:k + 4]
        f = u - k
        made.append(0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return np.array(made)


def _depth(spots, knots):
    """How deep inside a run of circles each spot is. Negative outside."""
    best = np.full(len(spots), -1e9)
    for y, z, r in _along(knots):
        best = np.maximum(best, r - np.hypot(spots[:, 0] - y, spots[:, 1] - z))
    return best


def _feather(root, angle, long):
    """A lens shape that bends back a little."""
    run = []
    for u in np.linspace(0, 1, 9):
        a = angle + 0.28 * u
        run.append((root[0] + long * u * math.cos(a), root[1] + long * u * math.sin(a), 0.12 + 1.25 * math.sin(math.pi * u ** 0.8) ** 0.8))
    return run


def _raised(depth, high, round_=0.55):
    return high * (1 - np.exp(-np.maximum(depth, 0) / round_))


def _scallops(spots):
    """How close each spot is to the lower edges of the neck's feathers, 0 to 1."""
    close = np.zeros(len(spots))
    for row in range(4):
        for k in range(-3, 4):
            y, z = -2.2 - 0.25 * row + 2.5 * (k + 0.5 * (row % 2)), -5.0 - 1.75 * row
            gone = np.abs(np.hypot(spots[:, 0] - y, (spots[:, 1] - z) * 0.9) - 1.35)
            close = np.maximum(close, np.where(spots[:, 1] < z, np.exp(-(gone / 0.16) ** 2), 0))
    return close


def _lay(high, part, level):
    """Lays a part over what is there, with a groove round it where it overlaps."""
    groove = 0.42 * np.exp(-(part / 0.2) ** 2)
    return np.where(part > 0, np.maximum(_raised(part, level), high * 0.4) - groove * (high > 0.25), high - groove * (high > 0.25))


def height(y, z):
    """Millimetres over the field, for arrays of places in millimetres."""
    spots = np.column_stack([np.ravel(y), np.ravel(z)]) / GROWN
    high = np.zeros(len(spots))
    for root, angle, long in CREST:
        blade = _depth(spots, _feather(root, angle, long))
        high = _lay(high, blade, HIGH * 0.8)
        rib = np.array([p[:2] for p in _feather(root, angle, long)[2:]])
        high -= 0.28 * np.exp(-(np.min([np.hypot(*(spots - p).T) for p in _along(rib, 40)], axis=0) / 0.16) ** 2) * (blade > 0.1)
    neck = np.minimum(_depth(spots, NECK), spots[:, 1] - CUT - 0.5 * np.cos(spots[:, 0] * 0.35))
    trunk = np.maximum(neck, _depth(spots, HEAD))
    high = _lay(high, trunk, HIGH)
    high -= 0.3 * _scallops(spots) * (neck > 0.5)
    high = _lay(high, _depth(spots, LOWER), HIGH * 0.78)
    high = _lay(high, _depth(spots, UPPER), HIGH * 1.12)
    ball = np.hypot((spots[:, 0] - EYE[0]) / SLIT[0], (spots[:, 1] - EYE[1]) / SLIT[1])
    high = np.where(ball < 1.4, high - 0.7 * np.clip((1.4 - ball) / 0.25, 0, 1), high)       # the lid is sunk
    high = np.where(ball < 1.0, high + 0.75 * np.sqrt(np.clip(1 - ball ** 2, 0, 1)) ** 0.5, high)  # the slit, inside it
    return np.maximum(_lay(high, _depth(spots, BROW), HIGH * 1.15), 0).reshape(np.shape(y))
