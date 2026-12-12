"""Hair, beard, moustache and cap, all laid on the skull."""

import math

from ... import finish, kit
from . import skull

# rise of the hairline in degrees: straight ahead, at the temple, over the ear, at the nape
LINES = {"short": (50, 30, 6, -34), "swept": (46, 34, 4, -36), "curly": (44, 26, 2, -34), "bun": (48, 26, 8, -30), "fringe": (33, 22, 0, -40)}
THICK = {"short": 0.016, "swept": 0.024, "curly": 0.03, "bun": 0.013, "fringe": 0.02}


def _rise(line, turn):
    """The hairline at a turn, eased between its four knots."""
    away = abs((turn + math.pi) % (2 * math.pi) - math.pi)
    knots = ((0.0, line[0]), (0.95, line[1]), (1.5, line[2]), (math.pi, line[3]))
    for (a, low), (b, high) in zip(knots, knots[1:]):
        if away <= b:
            s = (away - a) / (b - a)
            return math.radians(low + (high - low) * s * s * (3 - 2 * s))
    return math.radians(line[3])


def _mop(style):
    line, thick = LINES[style], THICK[style]

    def limits(turn):
        return _rise(line, turn), math.pi / 2 * 0.985

    def depth(turn, share):
        rim = math.sin(math.pi / 2 * min(share * 5, 1))
        extra = 0.0
        if style == "swept":
            extra = 0.018 * max(math.cos(turn - 0.7), 0) * math.sin(math.pi * min(share * 1.2, 1))
        if style == "curly":
            extra = 0.009 * math.sin(turn * 9 + share * 5) * math.sin(share * 17) * (1 - share ** 2)
        return thick * rim * (0.75 + 0.5 * math.sin(math.pi * share * 0.5)) + extra * rim
    return skull.patch(limits, depth)


def _tufts(shape, hair):
    """What a bald man keeps: a band round the back, from ear to ear, fullest over the ears."""
    rows = []
    for k in range(49):
        turn = 1.8 + (2 * math.pi - 3.6) * k / 48
        fade = math.sin(math.pi / 2 * min(k, 48 - k, 8) / 8)
        puff = 0.016 + 0.022 * math.exp(-(min(k, 48 - k) / 9) ** 2)
        rows.append([skull.point(turn, math.radians(2 - 24 * fade + 48 * fade * s / 10), puff * fade * math.sin(math.pi * s / 10) - 0.001) for s in range(11)])
    shape.sheet(rows, (hair, True))


def _beard(shape, hair):
    angles, rings = [(-84 + 168 * k / 28) for k in range(29)], []
    for j in range(9):
        row = []
        for a in angles:
            top = -34 + 32 * abs(a / 84) ** 2.0
            rise = top + (-72 - top) * j / 8
            row.append(skull.point(math.radians(a), math.radians(rise), 0.02 * math.sin(math.pi * (j + 0.15) / 8.3) * (1 - 0.4 * abs(a / 84))))
        rings.append(row)
    shape.sheet(rings, (hair, True))


def _moustache(shape, hair):
    for side in (-1, 1):
        path = [skull.front(side * x, z, 0.012) for x, z in ((0.004, 0.138), (0.03, 0.134), (0.058, 0.122), (0.08, 0.108))]
        shape.tube(path, [0.019, 0.021, 0.015, 0.006], hair, round=True)


def _cap(shape):
    felt, n = finish.cloth("#3A4230"), 40
    rings = [[(r * math.cos(a), -0.012 + r * 1.1 * math.sin(a), z) for a in (2 * math.pi * k / n for k in range(n))]
             for r, z in ((0.155, 0.315), (0.158, 0.36), (0.2, 0.395), (0.205, 0.41), (0.15, 0.43), (0.01, 0.432))]
    shape.shut(rings, (felt, True))
    shape.box((0, -0.19, 0.318), (0.24, 0.12, 0.012), kit.mat("#14140F", rough=0.25), tip=0.25)


def add(shape, look):
    hair = finish.hair(look.hair)
    if look.style == "bald":
        _tufts(shape, hair)
    else:
        shape.shut(_mop(look.style), (hair, True))
    if look.style == "bun":
        shape.ball((0, 0.16, 0.34), (0.062, 0.058, 0.06), hair)
    if look.beard:
        _beard(shape, hair)
    if look.beard or look.moustache:
        _moustache(shape, hair)
    if look.cap:
        _cap(shape)
