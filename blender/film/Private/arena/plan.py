"""Where things are in the hall from J2 to L4: numbers only, no Blender. Floor z = 0, board y = +5, rows toward -Y, throne at the origin facing -Y."""

import math

PIT = ((0.0, -3.2, -1.8), 1.32)                    # middle of its floor, radius
CAGE = ((0.0, -3.2, -1.8), 1.2, 3.4, math.pi)      # where it stands, radius, height, yaw (its door toward the throne)
RIM = (0.0, -1.75, 0.0)                            # where he stands to look into the pit: 13 cm back from its edge (y = -1.88). The dais' edge is at y = -1.7
DISC = 4.8                                         # radius of the turning floor

# the dais. A ring: (radius, its top when down, its top when up)
STEP = 0.14
RINGS = tuple((1.7 - 0.17 * k, (0.16, 0.16, 0.16, 0.32, 0.32, 0.32)[k], STEP * (k + 1)) for k in range(6))
LOW, HIGH = RINGS[-1][1], RINGS[-1][2]             # the throne's floor
CUSHION = 0.78                                     # the cushion's top over the throne's floor
SEAT = (0.0, 0.05, HIGH + CUSHION)                 # middle of the cushion's top, dais up


def top(ring, rise=1.0):
    """How high a ring's top is. rise: 0 to 1."""
    _, low, high = RINGS[ring]
    return low + (high - low) * rise


# the rig: a round truss hung from the ceiling (z = 14)
TRUSS = ((0.0, -1.6, 8.6), 4.6, 0.36)              # its middle, its radius, the side of its square section
HANG = 0.62                                        # a lamp's pivot under the truss's middle
THROAT = 0.3                                       # from the pivot to the lens, along its aim
LENS = 0.15                                        # radius of a lens


def _pivot(k):
    angle = math.radians(270 + 22.5 * k)
    (x, y, z), radius, _ = TRUSS
    return (x + radius * math.cos(angle), y + radius * math.sin(angle), z - HANG)


def _aim(k):
    """The front lamps light the throne, the back ones the rows behind it, 2 and 14 the pit, 4 and 12 the board."""
    if k in (0, 1, 15, 3, 13):
        return (0.0, 0.0, 1.5)
    if k in (2, 14):
        return (0.0, -2.6, 0.0)
    if k in (4, 12):
        return (3.2 if k == 12 else -3.2, 5.0, 3.0)
    x, y, _ = _pivot(k)
    reach = math.radians(270 + (-58, -40, -24, -8, 0, 8, 24, 40, 58)[k - 4])
    return (10.5 * math.cos(reach), 10.5 * math.sin(reach), 2.2)


# a lamp: (its pivot, what it points at). 0 is the front centre one, the others follow counterclockwise seen from above; 8 is over the board's side
SPOTS = tuple((_pivot(k), _aim(k)) for k in range(16))


def lens(k):
    """(middle of lamp k's lens, the way it shines, its radius)."""
    pivot, aim = SPOTS[k]
    way = [b - a for a, b in zip(pivot, aim)]
    long = math.sqrt(sum(v * v for v in way))
    way = tuple(v / long for v in way)
    return tuple(p + THROAT * v for p, v in zip(pivot, way)), way, LENS


# the cranes: (foot on the floor, height of the fulcrum, where the camera is, what it films). The rows begin 7 m from the middle
CAMS = (
    ((-5.9, -1.1, 0.0), 1.5, (-3.4, -0.7, 1.9), (0.0, 0.0, 1.9)),
    ((5.9, -1.1, 0.0), 1.5, (3.4, -0.5, 1.7), (0.0, 0.0, 1.9)),
    ((-4.0, -4.6, 0.0), 1.7, (-2.5, -2.6, 2.2), (0.0, 0.0, 1.8)),
    ((4.3, -4.4, 0.0), 1.7, (2.9, -2.2, 2.4), (0.0, 0.0, 1.8)),
    ((-5.3, 3.2, 0.0), 1.9, (-2.9, 2.2, 2.9), (0.0, -0.4, 1.8)),
    ((5.3, 3.2, 0.0), 1.9, (2.9, 2.4, 2.6), (0.0, -0.4, 1.8)),
)
# the broadcast monitor, facing the rows: (middle of the picture, (width, height), yaw; 0 faces -Y)
MONITOR = ((2.35, -4.05, 1.72), (1.6, 0.9), 0.28)
