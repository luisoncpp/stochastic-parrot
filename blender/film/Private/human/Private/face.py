"""The head, and the parts of the face that move: pupils, brows, mouth."""

import math

from ... import finish, kit
from . import hair, skull

EYE = (0.066, 0.232)     # x, z
LENS = 0.056             # half width
MOUTH = (0.0, 0.098)


def _lens_plane():
    return skull.front(*EYE)[1] - 0.022


def _outline(look, size):
    """The rim of one lens round its middle, in XZ."""
    n, power = 32, 2.0 if look.glasses == "round" else 5.0
    spots = []
    for k in range(n + 1):
        c, s = math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)
        tall = 1.0 if look.glasses == "round" else 0.86
        spots.append((size * math.copysign(abs(c) ** (2 / power), c), size * tall * math.copysign(abs(s) ** (2 / power), s)))
    return spots


def _temple(side):
    """An arm of the glasses: straight back from the rim, then close along the head to the top of the ear."""
    (x0, z0), y = (side * EYE[0], EYE[1]), _lens_plane()
    start, ear = (x0 + side * (LENS - 0.001), y + 0.001, z0 + 0.012), skull.point(side * 1.5, 0.12, 0.006)
    knee = (x0 + side * (LENS + 0.018), y + 0.05, z0 + 0.012)
    return [tuple(a * (1 - s) ** 2 + 2 * b * s * (1 - s) + c * s * s for a, b, c in zip(start, knee, ear)) for s in (k / 10 for k in range(11))]


def lens_spot(side):
    """The middle of a lens."""
    return (side * EYE[0], _lens_plane(), EYE[1])


def add_glasses(shape, look, glass=None):
    """glass: the lenses' material, plain white by default."""
    rim, glass, y = kit.mat("#1C1712", rough=0.25), glass or kit.mat("#F4EEE0", rough=0.16), _lens_plane()
    for side in (-1, 1):
        x0, z0 = side * EYE[0], EYE[1]
        shape.tube([(x0 + x, y, z0 + z) for x, z in _outline(look, LENS)], 0.0068, rim)
        rings = [[(x0 + x * s, y - 0.004 * (1 - s * s), z0 + z * s) for x, z in _outline(look, LENS)[:-1]] for s in (1.0, 0.8, 0.5, 0.2, 0.02)]
        shape.shut(rings, (glass, True))
        shape.tube(_temple(side), 0.005, rim, round=True)
    shape.tube([(-EYE[0] + LENS, y, EYE[1] + 0.008), (0, y - 0.006, EYE[1] + 0.016), (EYE[0] - LENS, y, EYE[1] + 0.008)], 0.006, rim)


def _ears(shape, flesh):
    for side in (-1, 1):
        x, y, z = skull.point(side * 1.6, 0.02, -0.004)
        rings = []
        for s in (0.0, 0.5, 0.8, 1.0, 0.75):
            size, out = (0.2 + 0.8 * s), (0.028 * s if s != 0.75 else 0.016)
            rings.append([(x + side * out, y + 0.006 + 0.026 * size * math.cos(a) + 0.016 * s, z + 0.042 * size * math.sin(a))
                          for a in (2 * math.pi * k / 20 for k in range(20))])
        shape.shut(rings, (flesh, True))


def add_beads(shape):
    """The eyes behind the glasses: small, and screwed up."""
    for side in (-1, 1):
        x, y, z = skull.front(side * EYE[0], EYE[1])
        arc = [(x + k * 0.006, skull.front(x + k * 0.006, z)[1] - 0.001, z - 0.0035 * (k / 3) ** 2) for k in range(-3, 4)]
        shape.tube(arc, [0.0016, 0.0032, 0.004, 0.0044, 0.004, 0.0032, 0.0016], kit.mat("#2A1A12", rough=0.4), round=True)


def add_eyes(shape, look):
    """Open eyes on a face with no glasses: white, a dark iris, the upper lid half down. Over the beads of a bare head."""
    white, iris, lid = kit.mat("#EEE8DC", rough=0.3), kit.mat("#1E140E", rough=0.15), finish.skin(look.skin)
    for side in (-1, 1):
        x, y, z = skull.front(side * EYE[0], EYE[1], -0.004)
        shape.ball((x, y, z), (0.025, 0.009, 0.018), white, sides=20)
        shape.ball((x, y - 0.0072, z - 0.002), (0.0115, 0.0032, 0.0125), iris, sides=16)
        shape.ball((x, y - 0.0008, z + 0.0165), (0.0275, 0.0104, 0.0125), lid, sides=20)


def add_head(shape, look, bare=False):
    """bare: the glasses are a thing of their own."""
    flesh = finish.skin(look.skin)
    shape.tube([(0, 0.0, -0.03), (0, -0.004, 0.11)], [0.066, 0.062], flesh, sides=28)
    shape.shut(skull.rows(), (flesh, True))
    _ears(shape, flesh)
    nose = [skull.front(0, z, off) for z, off in ((0.232, -0.006), (0.2, 0.004), (0.176, 0.02))]
    shape.tube(nose, [0.012, 0.016, 0.024], flesh, round=True)
    hair.add(shape, look)
    if bare:
        add_beads(shape)
    else:
        add_glasses(shape, look)


def add_pupils(shape):
    for side in (-1, 1):
        shape.ball((side * EYE[0], _lens_plane() - 0.0055, EYE[1]), (0.0155, 0.0035, 0.018), kit.mat("#120D0A", rough=0.15), sides=24)


def add_brow(shape, look, side):
    """Built round its own middle, which sits at brow_spot()."""
    hue = look.hair if look.style != "bald" else "#B9AFA0"
    arc = [(side * x, 0.004 * abs(x) / 0.04, z) for x, z in ((-0.045, -0.004), (-0.015, 0.006), (0.018, 0.005), (0.05, -0.008))]
    shape.tube(arc, [0.008, 0.0115, 0.0105, 0.005], finish.hair(hue), round=True)


def brow_spot(side, lift=0.0):
    """Where a brow lies on the forehead, `lift` metres above its rest."""
    return skull.front(side * EYE[0], EYE[1] + 0.074 + lift, 0.012)


def add_lips(shape, look):
    """A closed mouth, its corners 10 mm below the middle. Scale z to make it level or smile."""
    r, g, b = (int(look.skin[i:i + 2], 16) for i in (1, 3, 5))
    tone = "#%02X%02X%02X" % (int(r * 0.6), int(g * 0.42), int(b * 0.4))
    path = []
    for k in range(13):
        x = -0.042 + 0.084 * k / 12
        path.append((x, skull.front(x, MOUTH[1])[1] - skull.front(0, MOUTH[1])[1], -0.01 * (x / 0.042) ** 2))
    shape.tube(path, [0.0025 + 0.005 * math.sin(math.pi * k / 12) for k in range(13)], kit.mat(tone, rough=0.5), round=True)


def add_gape(shape):
    """An open mouth, 40 mm tall at scale 1."""
    shape.ball((0, 0.004, 0), (0.034, 0.012, 0.02), kit.mat("#3A1512", rough=0.6))
    shape.box((0, -0.004, 0.0125), (0.042, 0.008, 0.008), kit.mat("#EFE6D6", rough=0.3))


def mouth_spot():
    x, y, z = skull.front(*MOUTH)
    return (x, y - 0.001, z)
