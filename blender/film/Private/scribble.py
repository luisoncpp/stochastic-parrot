"""What he chalks on the slate's bottom row in verse 1: the last line of a proof (B1), and the circle round it (B2). No Blender.

Remotion draws the same strokes from video/src/board/scribble.json, which export_drawing.py writes from here.
"""

import math

from .clock import FPS, lin, seg, to_frame

UNITS, SCALE = (2.7, 0.4), 0.235       # its picture in the line's own units, metres per unit: as small as he is
PATCH = ((-2.09, 1.104), tuple(v * SCALE for v in UNITS))  # its part of the board: low corner, size
START, LAST = to_frame(13.74), to_frame(20.59) - 1  # frames that have a picture of their own
WRITE, CIRCLE = (15.7, 16.85), (17.38, 18.6)        # when he writes, when he draws the circle
BASE, TALL = (1.18, 0.165), 0.1        # the line's left end, the letters' height, in units
LIFT = 0.022 * SCALE                   # metres the chalk leaves the slate between strokes
RING = ((1.405, 0.21), (0.315, 0.135), 1.9)  # middle, half axes, where it starts (radians)

# strokes of a letter as points in a box 1 tall, y up from the line, then how far on the next letter starts
LETTERS = {
    "⇒": ((((0, 0.6), (0.62, 0.62)), ((0.02, 0.38), (0.6, 0.39)), ((0.46, 0.84), (0.76, 0.51), (0.48, 0.16))), 1.1),
    "A": ((((0, 0), (0.18, 0.5), (0.34, 1.02), (0.5, 0.5), (0.64, 0)), ((0.14, 0.36), (0.52, 0.38))), 0.82),
    "P": ((((0.02, 0), (0, 1), (0.28, 1.0), (0.44, 0.88), (0.46, 0.7), (0.34, 0.54), (0.02, 0.47)),), 0.56),
    "k": ((((0, 1), (0.02, 0)), ((0.42, 0.62), (0.05, 0.3), (0.2, 0.2), (0.46, 0))), 0.75),
    "∀": ((((0, 1), (0.17, 0.5), (0.33, 0), (0.5, 0.5), (0.66, 1.02)), ((0.1, 0.66), (0.54, 0.64))), 0.8),
}
LINE = (("⇒", 1.0, 0.0), ("A", 1.0, 0.0), ("P", 1.0, 0.0), ("k", 0.55, -0.22), (" ", 0.25, 0.0), ("∀", 1.0, 0.0), ("k", 0.85, 0.0))
DONE = 8                               # strokes already there when the verse begins


def spot(u, v):
    """A point of the line's own units, from its picture's low corner, on the board."""
    return (PATCH[0][0] + u * SCALE, PATCH[0][1] + v * SCALE)


def _letters():
    """Strokes of the line, in world metres."""
    x, made = 0.0, []
    for letter, scale, drop in LINE:
        shapes, wide = LETTERS.get(letter, ((), 1.0))
        made += [[spot(BASE[0] + TALL * (x + px * scale + 0.06 * py * scale), BASE[1] + TALL * (drop + py * scale)) for px, py in shape] for shape in shapes]
        x += wide * scale
    return made


def _ring(count=90):
    """Once round and a little more, not quite closing where it began."""
    (cx, cz), (rx, rz), first = RING
    spots = []
    for k in range(count + 1):
        a, grow = first + 1.06 * 2 * math.pi * k / count, 1 + 0.05 * k / count
        spots.append(spot(cx + rx * grow * math.cos(a), cz + rz * grow * math.sin(a)))
    return spots


def _length(spots):
    return sum(math.dist(a, b) for a, b in zip(spots, spots[1:]))


def _schedule():
    """(points, start, end) of every stroke. Long strokes take longer, hops a fixed time."""
    everything, hop = _letters(), 0.085
    letters = everything[DONE:]
    weights = [_length(spots) ** 0.6 for spots in letters]
    share = (WRITE[1] - WRITE[0] - hop * (len(letters) - 1)) / sum(weights)
    t, made = WRITE[0], [(spots, WRITE[0] - 60, WRITE[0] - 59) for spots in everything[:DONE]]
    for spots, weight in zip(letters, weights):
        made.append((spots, t, t + weight * share))
        t += weight * share + hop
    return [*made, (_ring(), *CIRCLE)]


STROKES = _schedule()


def shares(t):
    """How much of each stroke is drawn, in shares of its length."""
    return [lin(t, start, end) if i < len(STROKES) - 1 else 0.4 * lin(t, start, end) + 0.6 * seg(t, start, end)
            for i, (_, start, end) in enumerate(STROKES)]


def along(spots, share):
    """The point a share of the length along a line."""
    rest = _length(spots) * min(max(share, 0.0), 1.0)
    for a, b in zip(spots, spots[1:]):
        step = math.dist(a, b)
        if rest <= step and step > 0:
            return (a[0] + (b[0] - a[0]) * rest / step, a[1] + (b[1] - a[1]) * rest / step)
        rest -= step
    return spots[-1]


def tip(t):
    """(x, z, metres off the slate) of the chalk's end."""
    drawn = shares(t)
    for i, (spots, start, end) in enumerate(STROKES):
        if i >= DONE and t <= end:
            break
    if t >= start:
        return (*along(spots, drawn[i]), 0.0 if t <= end else 0.05 * SCALE * seg(t, end + 0.05, end + 0.4))
    if i == DONE:
        return (*spots[0], 0.04 * SCALE * (1 - seg(t, start - 0.2, start)))
    before, left, _ = (*STROKES[i - 1][:1], STROKES[i - 1][2], 0)
    s = seg(t, max(left, start - 0.35), start) if i == len(STROKES) - 1 else lin(t, left, start)
    off = LIFT * math.sin(math.pi * s) if i < len(STROKES) - 1 else 0.05 * SCALE * seg(t, left, left + 0.25) * (1 - seg(t, start - 0.2, start))
    return (before[-1][0] + (spots[0][0] - before[-1][0]) * s, before[-1][1] + (spots[0][1] - before[-1][1]) * s, off)


def export():
    """Plain data for Remotion."""
    frames = [[round(v, 4) for v in shares(f / FPS)] for f in range(START, LAST + 1)]
    return {"patch": {"low": PATCH[0], "size": PATCH[1], "scale": SCALE}, "units": UNITS, "base": BASE,
            "strokes": [[[round(x, 5), round(z, 5)] for x, z in spots] for spots, _, _ in STROKES], "shares": frames}
