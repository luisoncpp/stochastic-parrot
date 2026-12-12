"""How he goes up the dais (J3): along -X at y = LINE, in front of the throne, a ring a beat. Pure in `t`, no Blender."""

import functools
import math

import numpy as np
import stochastic

from .arena import plan
from .clock import lin, mix, pulse, seg
from .tempo5 import J4, beat, count

LINE, TREAD = -0.45, 0.095                # y of his way; how far behind a ring's edge the middle of his feet comes down
LANDS = (314, 315, 316, 317)              # beats he lands on. The first is before the cut
FIRST = 2                                 # the ring he lands on at LANDS[0]
AIR = (0.42, 1.0)                         # the share of a beat he is off the wood
GROW = (0.0, 0.3, 0.6, 0.9)               # crouches the tail is solved for
INK = 0.92


def edge(ring):
    """x of a ring's edge on his way."""
    return math.sqrt(plan.RINGS[ring][0] ** 2 - LINE ** 2)


def tread(ring):
    """Where his feet come down on a ring."""
    return np.array([edge(ring) - TREAD, LINE, plan.RINGS[ring][2]])


def _leg(t):
    """(hops landed, how far into the next one's air)."""
    n = min(max(count(t) - LANDS[0], 0.0), len(LANDS) - 1 - 1e-6)
    done = int(n)
    return done, lin(n - done, *AIR) if count(t) < LANDS[-1] else 1.0


def place(t):
    done, air = _leg(t)
    here, there = tread(FIRST + done), tread(FIRST + done + 1)
    spot = here + (there - here) * np.array([seg(air, 0.18, 1.0), 1, 0]) if air < 1 else there.copy()
    spot[2] = mix(here[2], there[2], seg(air, 0, 0.75)) + 0.055 * 4 * air * (1 - air) * (1 - 0.35 * air)
    return spot


def sunk(t):
    """How far he is crouched: before each spring, and as each landing is taken."""
    total = 0.0
    for k in LANDS:
        down = beat(k)
        total += 0.6 * (seg(t, down - 0.02, down + 0.05) - seg(t, down + 0.06, down + 0.2))
        leave = down + AIR[0] * (beat(k + 1) - down)
        total += 0.75 * (seg(t, leave - 0.13, leave - 0.01) - seg(t, leave + 0.0, leave + 0.09)) * (k < LANDS[-1])
    return total


def wing(t):
    """How open the wings are: one flick per hop, shut as he is down."""
    air = _leg(t)[1]
    return 0.16 * math.sin(math.pi * air) ** 2


def pose(t):
    up = math.sin(math.pi * _leg(t)[1])
    turn = seg(t, beat(317.15), beat(317.75))
    return {"posture": 0.85, "dark": INK, "brow": 1.0, "crouch": sunk(t), "fold": 1 - wing(t), "lean": 0.16 * up, "roll": 0.02 * up,
            "crest": 0.15 + 0.2 * sum(pulse(t, beat(k), 6) for k in LANDS) + 0.45 * turn, "head_yaw": 1.25 * turn, "head_pitch": -0.06 + 0.2 * turn + 0.1 * sunk(t),
            "eye": 0.6, "tail_lift": drag(t), "breath": 0.5 + 0.4 * math.sin(2.1 * t)}


@functools.lru_cache(maxsize=None)
def _quills(grade):
    """Spines of the tail's quills at a crouch: (points by 3, in film metres, his own space)."""
    feathers = stochastic.anatomy(stochastic.Pose(posture=0.85, crouch=GROW[grade]))[0]["tail"]
    rows = []
    for f in (f for f in feathers if f.kind == "tail"):
        for u in np.linspace(0.1, 1, 12):
            bend = f.curl * u
            r = f.length / f.curl
            rows.append(f.root + f.along * r * math.sin(bend) + f.up * r * (1 - math.cos(bend)))
    return np.array(rows) * stochastic.SCALE


def _tail(sink):
    """The spines at any crouch."""
    sink = min(max(sink, GROW[0]), GROW[-1])
    k = min(int(sink / 0.3), len(GROW) - 2)
    return _quills(k) + (_quills(k + 1) - _quills(k)) * (sink / 0.3 - k)


def _room(spots, lift, at):
    """The least height of the tail over the wood with the tail lifted that much."""
    root = spots[0]
    y, z = spots[:, 1] - root[1], spots[:, 2] - root[2]
    turned_y, turned_z = y * math.cos(lift) - z * math.sin(lift) + root[1], y * math.sin(lift) + z * math.cos(lift) + root[2]
    x, across = at[0] + turned_y, at[1] - spots[:, 0]
    far = np.hypot(x, across) - 0.012
    ground = np.zeros(len(far))
    for radius, _, high in plan.RINGS:
        ground = np.where(far <= radius, high, ground)
    return float((at[2] + turned_z - ground).min())


@functools.lru_cache(maxsize=None)
def _rest(frame):
    """The lowest the tail can be at a 48th of a second without going into the rings."""
    t = frame / 48
    at, spots = place(t), _tail(sunk(t))
    for lift in np.arange(-0.75, 0.6, 0.02):
        if _room(spots, lift, at) > 0.006:
            return float(lift)
    return 0.6


def drag(t):
    """The tail lies on the edges. As it slips off one it falls no faster than 2.2 rad/s."""
    now = t * 48
    k = math.floor(now)
    ends = [max(_rest(frame - back) - 2.2 * back / 48 for back in range(0, 24)) for frame in (k, k + 1)]
    return mix(*ends, now - k)


END = J4
