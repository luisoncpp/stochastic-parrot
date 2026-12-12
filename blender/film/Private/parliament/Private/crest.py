"""His mark: his head in profile, in low relief. Drawn in millimetres, facing +X, upright on +Y.

One silhouette, beak and crest grown out of the head: what hung apart from it read as a paw. Tall on purpose: the wax is seen at 26 degrees.
"""

import math

RELIEF, BEVEL = 0.0006, 0.4          # metres it stands out; millimetres its edge slopes in
SIZE = 1.15                          # how much larger it is made than it is drawn
BUST = [(-12.8, 0.5), (-12.2, 3.2), (-10.2, 6.0), (-6.8, 7.9), (-2.5, 8.6), (1.5, 8.2), (4.4, 7.2), (7.1, 7.4), (11.6, 8.4), (16.1, 6.7),
        (19.7, 2.7), (21.2, -3.1), (20.9, -8.7), (18.0, -15.2), (16.6, -14.8), (15.9, -10.0), (14.1, -6.5), (11.2, -4.6), (7.5, -4.2),
        (7.5, -5.4), (9.8, -6.4), (10.4, -8.7), (8.9, -11.0), (5.2, -11.8), (3.9, -13.5), (4.8, -16.8), (7.0, -20.3), (1.0, -22.2),
        (-5.8, -21.6), (-11.6, -19.4), (-16.6, -15.1), (-13.5, -10.6), (-12.0, -5.8)]
FEATHERS = (((0.9, 6.4), (1.4, 15.2), (-1.6, 22.6)), ((-4.4, 6.0), (-8.2, 12.8), (-14.0, 17.8)), ((-8.4, 1.6), (-15.0, 5.6), (-22.4, 4.6)))
WIDE = 2.7                           # half of a feather, where it is widest
EYE = [(0.6 + 3.2 * math.cos(a), 0.4 + 3.7 * math.sin(a)) for a in (2 * math.pi * k / 24 for k in range(24))]
CERE = [(6.5, 7.0), (5.9, 5.0), (5.7, 1.9), (6.2, -1.5), (7.2, -4.2), (8.5, -4.2), (7.5, -1.7), (7.0, 1.9), (7.2, 5.0), (7.8, 7.2)]  # where the beak begins


def _softened(outline, times=2):
    """Corners cut: a smooth closed line."""
    for _ in range(times):
        outline = [tuple(p + (q - p) * share for p, q in zip(a, b)) for a, b in zip(outline, outline[1:] + outline[:1]) for share in (0.25, 0.75)]
    return outline


def _feather(line):
    """A pointed leaf that bends back, its root inside the head. A round tip reads as a finger."""
    a, b, c = line
    spine = [tuple((1 - u) ** 2 * p + 2 * u * (1 - u) * (2 * q - (p + r) / 2) + u * u * r for p, q, r in zip(a, b, c)) for u in (k / 16 for k in range(17))]
    left, right = [], []
    for i, (x, y) in enumerate(spine):
        before, after, u = spine[max(i - 1, 0)], spine[min(i + 1, 16)], i / 8 - 1
        turn = math.atan2(after[1] - before[1], after[0] - before[0])
        half = 0.12 + WIDE * (0.5 + 0.5 * math.cos(math.pi / 2 * u) if u < 0 else math.cos(math.pi / 2 * u) ** 0.9)
        left.append((x - half * math.sin(turn), y + half * math.cos(turn)))
        right.append((x + half * math.sin(turn), y - half * math.cos(turn)))
    return right + left[::-1]


def _inset(outline):
    """The outline pulled in by the bevel, each point along its own normal."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1]))
    made = []
    for before, (x, y), after in zip(outline[-1:] + outline[:-1], outline, outline[1:] + outline[:1]):
        dx, dy = after[0] - before[0], after[1] - before[1]
        push = math.copysign(BEVEL / (math.hypot(dx, dy) or 1), area)
        made.append((x - dy * push, y + dx * push))
    return made


def add(shape, height, look):
    """Adds the mark to a flat face at a height. look: (radians it is turned from upright on +Y, the way it stands out, its material, the ground's)."""
    turn, out, metal, ground = look
    c, s = math.cos(turn), math.sin(turn)

    def place(outline, rise):
        return [(SIZE * (x * c - y * s) / 1000, SIZE * (x * s + y * c) / 1000, height + out * rise) for x, y in outline]
    for outline in (_softened(BUST), *(_feather(line) for line in FEATHERS)):
        low, high = place(outline, 0.0), place(_inset(outline), RELIEF)
        shape.grid([low, high], (metal, False)).poly(high, metal)
    return shape.poly(place(EYE, RELIEF * 1.08), ground).poly(place(CERE, RELIEF * 1.08), ground)
