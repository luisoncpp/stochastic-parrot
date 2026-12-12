"""Arms in two pieces and hands with fingers. Each piece hangs along -Z from its joint; a hand points along -Y, palm down."""

import math

from mathutils import Matrix, Vector

from ... import finish

UPPER, FORE = 0.285, 0.262   # shoulder to elbow, elbow to wrist
# radians each knuckle bends, per finger from index to little, then the thumb's spread and bend, then how far it drops under
# the palm and how long it is
HANDS = {"relaxed": ((0.3, 0.35, 0.4, 0.45), (0.5, 0.3)), "flat": ((0.03, 0.02, 0.02, 0.04), (0.7, 0.05)),
         "fist": ((1.35, 1.38, 1.4, 1.42), (0.35, 0.95)), "point": ((0.03, 1.35, 1.38, 1.4), (0.35, 0.9)),
         "grip": ((0.95, 1.0, 1.05, 1.1), (0.3, 0.7)), "pinch": ((0.8, 0.95, 1.05, 1.15), (0.25, 0.75)),
         "clap": ((0.02, 0.02, 0.02, 0.03), (0.5, 0.0), 0.0), "hold": ((0.05, 0.04, 0.04, 0.06), (0.3, 0.05), 0.72),
         "clutch": ((0.04, 0.03, 0.03, 0.05), (0.2, 0.0), 1.5)}
HANDS["board"] = ((0.02, 0.02, 0.02, 0.03), (0.2, -0.8), 0.9)  # the edge of something a centimetre thick, between thumb and fingers
BEAKS = 25  # shapes of the hand that mimes a beak, "beak0" shut to "beak24" wide open
HANDS |= {f"beak{k}": ((0.27 - 0.0156 * k,) * 4, (-0.28, 0.05), 0.2 + 0.0625 * k, 1.5) for k in range(BEAKS)}
FINGERS = ((0.03, -0.082, 0.031), (0.01, -0.087, 0.034), (-0.01, -0.084, 0.032), (-0.029, -0.076, 0.025))  # x, y of the root, bone length


def shoulder(look, side):
    """side: -1 its right, 1 its left."""
    return Vector((side * 0.188 * look.broad, 0.002, 1.315))


def add_upper(shape, look):
    shape.tube([(0, 0, 0.0), (0, 0, -0.12), (0, 0, -UPPER)], [0.07, 0.06, 0.053], finish.cloth(look.jacket), round=True, sides=24)


def add_fore(shape, look):
    shape.tube([(0, 0, 0), (0, 0, -0.14), (0, 0, -FORE + 0.02)], [0.055, 0.05, 0.044], finish.cloth(look.jacket), round=True, sides=24)
    shape.tube([(0, 0, -FORE + 0.03), (0, 0, -FORE - 0.016)], [0.037, 0.038], finish.cloth("#EFE8DA", 420.0), sides=24)
    shape.ball((0, 0, -FORE - 0.004), (0.0345, 0.0345, 0.036), finish.skin(look.skin))


def _palm(shape, flesh, flip):
    rows = []
    for k in range(13):
        u = k / 12
        wide = 0.026 + 0.017 * math.sin(math.pi / 2 * min(u * 1.5, 1)) - 0.005 * u
        tall = 0.02 - 0.005 * u + 0.004 * math.sin(math.pi * u)
        if k in (0, 12):
            wide, tall = wide * 0.75, tall * 0.5
        ring = []
        for i in range(20):
            c, s = math.cos(2 * math.pi * i / 20), math.sin(2 * math.pi * i / 20)
            ring.append((flip * (wide * math.copysign(abs(c) ** 0.8, c) + 0.001), 0.012 - 0.1 * u, tall * math.copysign(abs(s) ** 0.8, s)))
        rows.append(ring)
    shape.shut(rows, (flesh, True))


def _finger(root, bone, bends):
    """Joints of a finger that curls down. bends: (per knuckle, sideways lean)."""
    spots, angle = [Vector(root)], 0.0
    for share in (1.0, 0.75, 0.6):
        angle += bends[0]
        spots.append(spots[-1] + Vector((bends[1], -math.cos(angle), -math.sin(angle))).normalized() * bone * share)
    return spots


def add_hand(shape, look, how):
    """how: (side, shape name)."""
    side, name = how
    flesh, (curls, (spread, bend), *thumb) = finish.skin(look.skin), HANDS[name]
    flip = -side  # the thumb is toward the body's middle: +X on the right hand
    _palm(shape, flesh, flip)
    for (x, y, bone), curl in zip(FINGERS, curls):
        joints = _finger((flip * x, y, 0.0), bone, (curl, flip * x * 1.2))
        shape.tube(joints, [0.0125, 0.0118, 0.0108, 0.0092], flesh, round=True, sides=14)
    way = Vector((flip * math.sin(spread), -math.cos(spread), -thumb[0] if thumb else -0.25)).normalized()
    start = Vector((flip * 0.026, -0.018, -0.004))
    long = thumb[1] if len(thumb) > 1 else 1.0
    middle = start + way * 0.042 * long
    tip = middle + (way + Vector((-flip * bend, -0.4, -0.3 * bend))).normalized() * 0.036 * long
    shape.tube([start, middle, tip], [0.016, 0.0135, 0.011], flesh, round=True, sides=14)


def solve(start, target, pole):
    """Elbow and wrist of an arm from `start` that reaches for `target` with its elbow toward `pole`. Never stretches."""
    reach = target - start
    far = min(max(reach.length, 0.08), (UPPER + FORE) * 0.999)
    way = reach.normalized()
    along = (UPPER ** 2 - FORE ** 2 + far ** 2) / (2 * far)
    out = math.sqrt(max(UPPER ** 2 - along ** 2, 0.0))
    side = (pole - way * pole.dot(way)).normalized()
    elbow = start + way * along + side * out
    return elbow, start + way * far


def hang(way):
    """The turn that points a piece hanging along -Z along `way`."""
    return Vector((0, 0, -1)).rotation_difference(way.normalized())


def aim(way, palm):
    """The turn of a hand whose fingers point along `way` and whose palm faces `palm`."""
    ahead = way.normalized()
    down = (palm - ahead * palm.dot(ahead)).normalized()
    side = (-ahead).cross(-down)
    rows = ((side.x, -ahead.x, -down.x), (side.y, -ahead.y, -down.y), (side.z, -ahead.z, -down.z))
    return Matrix(rows).to_quaternion()
