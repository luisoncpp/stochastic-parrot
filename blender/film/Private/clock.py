"""Song time helpers. Everything in the film is a pure function of song seconds."""

import math

FPS = 24
BEAT = 60 / 140
FIRST = 0.02
DARK_KEYS = [(0.0, 0.0), (42.9, 0.0), (52.0, 0.35), (60.0, 0.55), (92.0, 0.7), (133.0, 0.85), (162.0, 1.0), (999.0, 1.0)]


def to_frame(seconds):
    return round(seconds * FPS)


def lin(t, start, end):
    return min(max((t - start) / (end - start), 0.0), 1.0)


def seg(t, start, end):
    """Smoothstep from 0 at `start` to 1 at `end`."""
    x = lin(t, start, end)
    return x * x * (3 - 2 * x)


def mix(a, b, x):
    """Linear blend of numbers or of tuples."""
    if isinstance(a, (tuple, list)):
        return tuple(p + (q - p) * x for p, q in zip(a, b))
    return a + (b - a) * x


def land(t, start, length):
    """Accelerates into a landing, then a small damped bounce. 0 to 1."""
    x = lin(t, start, start + length)
    after = max(t - start - length, 0.0)
    return x * x - 0.06 * math.exp(-9 * after) * math.sin(after * 22)


def spring(t, start, speed=11.0):
    x = max(t - start, 0.0)
    return 1 - math.exp(-8 * x) * (math.cos(speed * x) + 8 / speed * math.sin(speed * x))


def pulse(t, at, decay=7.0):
    """1 at `at`, decaying after. 0 before."""
    return math.exp(-decay * (t - at)) if t >= at else 0.0


def beats(t, offset=0.0):
    """Decaying pulse on every beat."""
    return math.exp(-6 * ((t - FIRST - offset) % BEAT))


def talk(t, seed=0):
    return 0.5 + 0.5 * math.sin(t * 17 + seed * 2.1) * math.sin(t * 6.3 + seed)


def wobble(t, seed=0.0):
    return math.sin(t * 1.3 + seed) * 0.6 + math.sin(t * 2.9 + seed * 1.7) * 0.4


def darkness(t):
    """Plumage: daylight teal in verse 1, ink and gold from the bridge on."""
    for (t0, v0), (t1, v1) in zip(DARK_KEYS, DARK_KEYS[1:]):
        if t < t1:
            return mix(v0, v1, (t - t0) / (t1 - t0))
    return 1.0


def path(t, keys):
    """A smooth curve through keys (time, tuple). It leaves the first key and reaches the last at rest, and never stops between."""
    keys = [(time, tuple(spot)) for time, spot in keys]
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    i = next(k for k in range(len(keys) - 1) if t < keys[k + 1][0])
    (t0, a), (t1, b) = keys[i], keys[i + 1]
    span, u = t1 - t0, (t - t0) / (t1 - t0)

    def slope(k):
        if k in (0, len(keys) - 1):
            return (0.0,) * len(a)
        return tuple((q - p) / (keys[k + 1][0] - keys[k - 1][0]) for p, q in zip(keys[k - 1][1], keys[k + 1][1]))
    h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, 3 * u ** 2 - 2 * u ** 3, u ** 3 - u ** 2
    return tuple(h00 * p + h10 * span * m + h01 * q + h11 * span * n for p, m, q, n in zip(a, slope(i), b, slope(i + 1)))


def moves(t, *paths):
    """Several paths with a real hold between them. Equal keys inside one path don't hold: the curve overshoots them."""
    current = next((keys for keys in reversed(paths) if t >= keys[0][0]), paths[0])
    return path(t, current)
