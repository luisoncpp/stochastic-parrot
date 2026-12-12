"""What he draws in A1, in board metres: the two curves, when each is drawn, and where the chalk is. No Blender.

Remotion draws the same curves from video/src/board/drawing.json, which export_drawing.py writes from here.
"""

import math

from .clock import FPS, lin, seg

FACE = 5.01                              # y of the slate's surface
CENTRE, SIZE = (0.0, 2.6), (9.0, 3.4)    # of the slate: x and z
CHART, SCALE = (1.5, 1.2), 0.34          # the chart in its own units, metres per unit: small enough for him to reach
PATCH = ((-1.26, 1.02), tuple(v * SCALE for v in CHART))  # where it is on the slate: low corner, size
START, RISE_END, SAG_START, SAG_END, TAP, END = 0.1, 1.15, 1.55, 2.6, 3.26, 3.45


def spot(u, v):
    """A point of the chart, in its own units from its low corner, on the board."""
    (x, z), _ = PATCH
    return (x + u * SCALE, z + v * SCALE)


STOP = spot(1.13, 0.2)


def _rise(s):
    return spot(0.25 + 0.72 * s, 0.24 + 0.03 * (math.exp(3.05 * s) - 1))


def _sag(s):
    return spot(0.25 + 0.8 * s, 0.66 - 0.44 * (1 - math.cos(math.pi * s)) / 2)


def points(curve, count=80):
    return [curve(k / count) for k in range(count + 1)]


CURVES = (points(_rise), points(_sag))


def shares(t):
    """How much of each curve is drawn."""
    return (0.5 * lin(t, START, RISE_END) + 0.5 * seg(t, START, RISE_END), seg(t, SAG_START, SAG_END))


def _at(curve, share):
    place = min(max(share, 0.0), 1.0) * (len(curve) - 1)
    i = min(int(place), len(curve) - 2)
    (x0, z0), (x1, z1) = curve[i], curve[i + 1]
    return (x0 + (x1 - x0) * (place - i), z0 + (z1 - z0) * (place - i))


def _hop(a, b, s):
    return (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s)


def tip(t):
    """(x, z, metres off the slate) of the chalk's end."""
    rise, sag = shares(t)
    if t < RISE_END:
        return (*_at(CURVES[0], rise), 0.05 * SCALE * (1 - seg(t, -0.1, START)))
    if t < SAG_START:
        s = seg(t, RISE_END, SAG_START)
        return (*_hop(CURVES[0][-1], CURVES[1][0], s), 0.06 * SCALE * math.sin(math.pi * s))
    if t < SAG_END:
        return (*_at(CURVES[1], sag), 0.0)
    s = seg(t, SAG_END, TAP - 0.12)
    ready = 0.045 * SCALE * math.sin(math.pi * min(s, 0.5)) if t < TAP - 0.12 else 0.045 * SCALE * (1 - lin(t, TAP - 0.12, TAP) ** 2)
    return (*_hop(CURVES[1][-1], STOP, s), ready if t < TAP else 0.03 * SCALE * seg(t, TAP + 0.06, END))


def export():
    """Plain data for Remotion."""
    frames = [[round(v, 5) for v in shares(f / FPS)] for f in range(round(END * FPS) + 1)]
    return {"centre": CENTRE, "chart": CHART, "size": SIZE, "patch": {"low": PATCH[0], "size": PATCH[1], "scale": SCALE}, "stop": STOP, "tapFrame": math.ceil(TAP * FPS),
            "curves": [[[round(x, 5), round(z, 5)] for x, z in curve] for curve in CURVES], "shares": frames}
