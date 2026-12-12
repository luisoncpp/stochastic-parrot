"""Where every drone is, as a function of song seconds. numpy only, no bpy."""

import numpy as np

from ...tempo3 import DRONE, HITS, HUSH, SKY

HEADING, ELEVATION, HALF_ANGLE = np.radians(3.0), np.radians(17.0), np.radians(8.0)     # of the moon
AXIS = np.array([np.sin(HEADING) * np.cos(ELEVATION), np.cos(HEADING) * np.cos(ELEVATION), np.sin(ELEVATION)])
SIDE = np.array([np.cos(HEADING), -np.sin(HEADING), 0.0])
OVER = np.cross(SIDE, AXIS)
DISTANCE = 100.0                                    # metres from the lens to the lids
RADIUS = DISTANCE * np.tan(HALF_ANGLE)
ROW, REACH = 0.44, 0.5                               # between drones of a lid; how far one sticks out of its own middle
GATHERED = HUSH - 0.1                               # the eye is whole
OPEN, LEVELS = 0.34, (0.25, 0.18, 0.12, 0.065, -0.1)  # the slit's half width in moon radii: before the first hit, after each


def ease(u):
    u = np.clip(u, 0, 1)
    return u ** 3 * (10 - 15 * u + 6 * u ** 2)


def gap(t):
    """Half the slit's width, in moon radii. Over 1 the moon is uncovered; at 0 the lids meet."""
    width = 2.1 + (OPEN - 2.1) * float(ease((t - SKY + 0.15) / (GATHERED - SKY + 0.15)))
    for hit, level in zip(HITS, LEVELS):
        width = width + (level - width) * float(ease((t - hit + 0.01) / 0.07))
    return width


def bank(t):
    """How far the lids' drones have tipped their backs to us, radians: flat, they would not cover anything."""
    return float(1.25 * ease((t - 129.6) / 1.9))


def _places():
    """(height, how deep in the lid) of every drone of one side, in rows that follow the slit, two layers of them."""
    made, dice = [], np.random.default_rng(140)
    for layer in (0, 1, 2):
        for k, deep in enumerate(np.arange(0.0, 2.0 * RADIUS, ROW * 0.9)):
            u = np.arange(-1.3, 1.3, ROW / RADIUS) * RADIUS + ROW * (0.5 * (k % 2) + 0.33 * layer)
            made.append(np.column_stack([u, np.full(len(u), deep + 0.15 * layer), np.full(len(u), 1.5 * layer)]))
    rows = np.vstack(made)
    reach = 1.9 * RADIUS * np.clip(1 - (rows[:, 0] / (1.3 * RADIUS)) ** 2, 0, 1) ** 0.8    # an almond, that thins out into single drones
    return rows[rows[:, 1] + 0.75 * RADIUS * dice.uniform(0, 1, len(rows)) ** 2 < reach]


_place = np.vstack([_places()] * 2)
_side = np.repeat([-1.0, 1.0], len(_place) // 2)
_dice = np.random.default_rng(141)
_late = _dice.uniform(0, 1, len(_place))
_from = np.column_stack([_side * (RADIUS * 1.5 + 150 * _dice.uniform(0, 1, len(_place)) ** 1.5), _dice.uniform(110, 420, len(_place)), _dice.uniform(-32, 2, len(_place))])
_swirl = _dice.uniform(0, 2 * np.pi, len(_place))


def edge(u, t):
    """Half the slit's width at a height of the moon, metres at the lids."""
    return gap(t) * RADIUS * np.clip(1 - (u / RADIUS) ** 2, 0.0, 1) ** 0.8


def lids(t, eye):
    """Every lid drone. eye: the lens. They come up from the roofs on their own side and settle into rows along the slit."""
    u, deep, layer = _place.T
    across = _side * (edge(u, t) + REACH + deep)
    goals = np.asarray(eye, float) + np.outer(DISTANCE + layer, AXIS) + np.outer(across, SIDE) + np.outer(u, OVER)
    start = SKY - 1.9 + 1.35 * _late
    share, lift = ease((t - start) / 2.0), ease((t - start) / 1.3)
    placed = _from + (goals - _from) * share[:, None]
    placed[:, 2] = _from[:, 2] + (goals[:, 2] - _from[:, 2]) * (0.45 * lift + 0.55 * share)
    loose = (1 - share)[:, None] * lift[:, None]
    wander = np.column_stack([np.sin(1.7 * t + _swirl), np.sin(1.3 * t + 2 * _swirl), np.sin(2.1 * t + 3 * _swirl)])
    return placed + wander * (4.0 * loose + 0.04)


def city_homes(fronts, ground):
    """Where the city's drones are parked. fronts: the City's (low x, y, width, height)."""
    dice, made = np.random.default_rng(142), []
    for x, y, wide, high in fronts:
        if not (55 < y < 640 and abs(x) < 130 + 0.75 * y):
            continue
        for _ in range(14):
            made.append((x + dice.uniform(0.1, 0.9) * wide, y + dice.uniform(1.0, 8.0), ground + high + 0.4))
    return np.array(made)


def city(t, homes):
    """They rise straight up from every roof, a wave that starts at the institute and is never in step."""
    dice = np.random.default_rng(143)
    start = DRONE + 0.35 + np.hypot(homes[:, 0], homes[:, 1]) * 0.0022 + dice.uniform(0, 0.9, len(homes))
    share = ease((t - start) / dice.uniform(1.5, 2.6, len(homes)))
    phase, drift = dice.uniform(0, 6.28, len(homes)), dice.uniform(-6, 6, (len(homes), 2))
    climb = 8 + 120 * dice.uniform(0, 1, len(homes)) ** 1.6
    placed = homes.copy()
    placed[:, 2] += climb * share + 0.4 * np.sin(1.9 * t + phase) * share
    placed[:, :2] += drift * share[:, None]
    aside = np.abs(np.arctan2(homes[:, 0], homes[:, 1]) - HEADING)
    low = dice.uniform(6, 30, len(homes)) + np.hypot(homes[:, 0], homes[:, 1]) * (dice.uniform(0.02, 0.1, len(homes)) + 0.9 * np.clip(aside - 0.2, 0, None))
    placed[:, 2] = np.minimum(placed[:, 2], np.maximum(low, homes[:, 2]))                 # under the moon, and up to its height beside it
    return placed


_ledges = np.array([(x, -0.44, 3.6 * k + 0.08 + 0.17 * 0.6) for k in range(1, 6) for x in (-5.6, -4.3, -3.1, -2.3, -1.5, 1.4, 2.2, 3.0, 4.4, 5.7)]
                   + [(x, 0.2, 22.7 + 0.17 * 0.6) for x in np.arange(-11.5, 11.6, 0.9)])


def squad(t):
    """The ones on the institute's ledges and parapet: off a little after the hero, past the lens on both sides, then ahead of it."""
    count = len(_ledges)
    start = DRONE + 0.15 + 0.6 * ((np.arange(count) * 0.618) % 1)
    since = np.clip(t - start, 0, None)
    off = ease(since / 0.8)
    rise = 9.0 * since ** 1.5 / (1 + 0.25 * since)
    placed = _ledges.copy()
    placed[:, 2] += rise
    placed[:, 1] += -0.25 * off + 14.0 * np.clip(since - 1.6, 0, None) ** 1.6 * (placed[:, 2] > 20)
    placed[:, 0] += np.sign(_ledges[:, 0] + 0.01) * 3.2 * np.clip(since - 1.2, 0, None)
    return placed
