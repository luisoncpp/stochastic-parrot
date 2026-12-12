"""Legs for the three stances. The upper body stays put: sitting and kneeling bring the floor up to it."""

import math

from ... import finish, kit

HIP = 0.86
DROP = {"stand": 0.0, "sit": 0.38, "kneel": 0.4}  # how far the floor is above z = 0


def _shoe(shape, ankle):
    """The ankle is 85 mm above the sole."""
    x, y, z = ankle
    rows = []
    for s in range(11):
        u = s / 10
        wide = 0.052 * min(1, 0.72 + u) * (1 - max(u - 0.75, 0) ** 2 * 9)
        tall, ahead = 0.085 - 0.045 * min(u * 1.4, 1) ** 1.5, 0.075 - 0.27 * u
        angles = [2 * math.pi * k / 16 for k in range(16)]
        rows.append([(x + wide * math.cos(a), y + ahead, z - 0.085 + tall * (0.5 + 0.5 * math.sin(a))) for a in angles])
    shape.shut(rows, (kit.mat("#2A1C15", rough=0.3), True))


def _standing(shape, x, cloth):
    shape.tube([(x, 0, HIP), (x * 1.05, -0.012, 0.5), (x * 1.1, 0.012, 0.07)], [0.084, 0.078, 0.066], cloth, sides=24)
    _shoe(shape, (x * 1.1, 0.0, 0.085))


def _sitting(shape, x, cloth):
    knee, foot = (x * 1.2, -0.4, HIP + 0.02), (x * 1.25, -0.38, DROP["sit"] + 0.07)
    shape.tube([(x, 0.02, HIP), (x * 1.1, -0.2, HIP + 0.02), knee], [0.1, 0.088, 0.078], cloth, round=True, sides=24)
    shape.tube([knee, foot], [0.076, 0.062], cloth, round=True, sides=24)
    _shoe(shape, (foot[0], foot[1] - 0.01, DROP["sit"] + 0.085))


def _kneeling(shape, x, cloth):
    floor = DROP["kneel"]
    knee = (x * 1.3, -0.2, floor + 0.085)
    shape.tube([(x, 0.02, HIP + 0.02), knee], [0.1, 0.082], cloth, round=True, sides=24)
    shape.tube([knee, (x * 1.3, 0.22, floor + 0.07)], [0.08, 0.06], cloth, round=True, sides=24)
    _shoe(shape, (x * 1.3, 0.28, floor + 0.085))


def add(shape, look, stance):
    cloth = finish.cloth(look.trousers)
    for x in (-0.092, 0.092):
        {"stand": _standing, "sit": _sitting, "kneel": _kneeling}[stance](shape, x, cloth)
    shape.ball((0, 0.01, HIP - 0.01), (0.165, 0.108, 0.1), cloth)
