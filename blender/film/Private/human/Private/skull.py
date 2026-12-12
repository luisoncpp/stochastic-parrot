"""The head as a surface, so ears, glasses, hair and beard can lie on it. Origin at the base of the neck, faces -Y."""

import math

CENTRE = (0.0, -0.012, 0.215)
WIDE, DEEP, TALL = 0.148, 0.168, 0.186


def point(turn, rise, off=0.0):
    """turn: radians from straight ahead, positive to its left. rise: radians above level. off: metres out."""
    low = max(-math.sin(rise), 0.0)
    flat = math.cos(rise)
    ahead = math.cos(turn)
    wide, deep = WIDE * (1 - 0.2 * low ** 1.6), DEEP * (1 - (0.1 if ahead > 0 else 0.22) * low ** 1.4)
    return (CENTRE[0] + (wide + off) * flat * math.sin(turn), CENTRE[1] - (deep + off) * flat * ahead,
            CENTRE[2] + (TALL + off) * math.sin(rise))


def front(x, z, off=0.0):
    """The point of the face at (x, z)."""
    rise = math.asin(min(max((z - CENTRE[2]) / TALL, -0.98), 0.98))
    low = max(-math.sin(rise), 0.0)
    share = x / (WIDE * (1 - 0.2 * low ** 1.6) * max(math.cos(rise), 0.05))
    return point(math.asin(min(max(share, -0.97), 0.97)), rise, off)


def rows(sides=48, count=26):
    made = []
    for j in range(count + 1):
        rise = -math.pi / 2 * 0.99 + math.pi * 0.99 * j / count
        made.append([point(2 * math.pi * k / sides, rise) for k in range(sides)])
    return made


def patch(limits, thickness, sides=56):
    """A closed sheet of hair. limits(turn) -> (lowest rise, highest rise). thickness(turn, share) in metres, share 0 at the rim."""
    inner, outer = [], []
    for k in range(sides):
        turn = 2 * math.pi * k / sides
        low, high = limits(turn)
        shares = [j / 12 for j in range(13)]
        outer.append([point(turn, low + (high - low) * s, thickness(turn, s)) for s in shares])
        inner.append(point(turn, low, -0.004))
    rings = [inner] + [[column[j] for column in outer] for j in range(13)]
    return rings
