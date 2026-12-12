"""The jacket, and everything that lies on its front: shirt, waistcoat, lapels, tie, buttons."""

import math

from ... import finish, kit

# height, half width, half depth, how far the middle is forward
RINGS = ((0.78, 0.185, 0.135, 0.0), (0.86, 0.182, 0.132, 0.0), (0.98, 0.17, 0.124, 0.0), (1.12, 0.186, 0.134, 0.005),
         (1.25, 0.21, 0.142, 0.01), (1.32, 0.222, 0.134, 0.008), (1.37, 0.212, 0.118, 0.0), (1.415, 0.16, 0.096, -0.004),
         (1.455, 0.092, 0.076, -0.008), (1.475, 0.066, 0.066, -0.008))
POWER = 2.5
TIE = ((1.452, 0.016), (1.44, 0.022), (1.415, 0.014), (1.35, 0.02), (1.22, 0.029), (1.12, 0.033))
LAPEL = ((0.088, 1.448), (0.098, 1.4), (0.107, 1.35), (0.113, 1.305), (0.098, 1.26))


class Torso:
    """The shape of the jacket as a surface. Faces -Y."""

    def __init__(self, look):
        self.look = look

    def ring(self, z):
        """(half width, half depth, centre y) at a height."""
        z = min(max(z, RINGS[0][0]), RINGS[-1][0])
        low, high = next((a, b) for a, b in zip(RINGS, RINGS[1:]) if z <= b[0])
        s = (z - low[0]) / (high[0] - low[0])
        s = s * s * (3 - 2 * s) * 0.4 + s * 0.6
        wide, deep, ahead = (a + (b - a) * s for a, b in zip(low[1:], high[1:]))
        grow = 1 + (self.look.broad - 1) * min(max((1.46 - z) / 0.12, 0), 1)
        bulge = self.look.belly * math.exp(-((z - 1.0) / 0.17) ** 2)
        return wide * grow + bulge * 0.35, deep * grow + bulge * 0.5, -ahead - bulge * 0.5

    def front(self, x, z, off=0.0):
        """The point of the front at (x, z), pushed `off` metres out."""
        wide, deep, middle = self.ring(z)
        share = min(abs(x) / wide, 0.985)
        return (x, middle - deep * (1 - share ** POWER) ** (1 / POWER) - off, z)

    def row(self, z, sides=48):
        wide, deep, middle = self.ring(z)
        made = []
        for k in range(sides):
            c, n = math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides)
            made.append((wide * math.copysign(abs(c) ** (2 / POWER), c), middle + deep * math.copysign(abs(n) ** (2 / POWER), n), z))
        return made

    def band(self, shape, edges, look):
        """Cloth lying on the front between two lines of (x, z). look: (metres off, material)."""
        (left, right), (off, material), count = edges, look, 6
        rows = [[tuple(p + (q - p) * k / count for p, q in zip(a, b)) for k in range(count + 1)] for a, b in zip(left, right)]
        shape.sheet([[self.front(x, z, off) for x, z in row] for row in rows], (material, True))


def _line(start, end, count=14):
    return [(start[0] + (end[0] - start[0]) * k / count, start[1] + (end[1] - start[1]) * k / count) for k in range(count + 1)]


def _along(knots, count=14):
    """Evenly many points on a broken line."""
    spots = []
    for k in range(count + 1):
        place = k / count * (len(knots) - 1)
        i = min(int(place), len(knots) - 2)
        spots.append(tuple(a + (b - a) * (place - i) for a, b in zip(knots[i], knots[i + 1])))
    return spots


def _collar(shape, cloth):
    angles, rows = [2 * math.pi * k / 32 for k in range(32)], []
    for r, z in ((0.07, 1.445), (0.077, 1.452), (0.073, 1.484), (0.066, 1.49), (0.064, 1.45)):
        rows.append([(r * math.cos(a), -0.006 + r * math.sin(a), z - 0.022 * max(-math.sin(a), 0) ** 2) for a in angles])
    shape.grid(rows, (cloth, True))


def _half(shape, torso, side):
    """One side of the front."""
    look, shirt = torso.look, finish.cloth("#EFE8DA", 420.0)
    torso.band(shape, (_line((0, 1.452), (0, 1.1)), _line((side * 0.062, 1.452), (side * 0.004, 1.1))), (0.003, shirt))
    if look.waistcoat:
        vest = (_line((0, 1.19), (0, 1.02)), _line((side * 0.05, 1.36), (side * 0.004, 1.02)))
        torso.band(shape, vest, (0.006, finish.cloth(look.waistcoat)))
    outer = _along([(side * x, z) for x, z in (*LAPEL, (0.06, 1.17), (0.012, 1.05))])
    torso.band(shape, (_line((side * 0.064, 1.456), (side * 0.006, 1.05)), outer), (0.011, finish.cloth(look.jacket)))
    silk = finish.cloth(look.tie, 500.0)
    torso.band(shape, ([(0, z) for z, _ in TIE], [(side * w, z) for z, w in TIE]), (0.014, silk))


def add(shape, look):
    """Adds the upper body to a Build."""
    torso = Torso(look)
    heights = [RINGS[0][0] + (RINGS[-1][0] - RINGS[0][0]) * j / 43 for j in range(44)]
    shape.shut([torso.row(z) for z in heights], (finish.cloth(look.jacket), True))
    for side in (-1, 1):
        _half(shape, torso, side)
    for z in (1.0, 0.91):
        shape.ball(torso.front(0.012, z, 0.004), (0.009, 0.005, 0.009), kit.mat("#3A2A20", rough=0.3), sides=12)
    _collar(shape, finish.cloth("#EFE8DA", 420.0))
