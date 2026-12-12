"""What stands: bars, rings, collars, dome, crown and the ring it hangs from."""

import math

from ... import kit
from ...build import Build
from . import plan


def _ends(shape, around, z):
    """The collar where a bar meets a ring: a sleeve on the bar with a lip above and below."""
    x, y, _ = plan.round_at(plan.RADIUS, around, 0)
    thick, tall = plan.BAR, plan.RING
    shape.tube([(x, y, z + dz) for dz in (-tall - 0.016, -tall - 0.012, -tall, tall, tall + 0.012, tall + 0.016)],
               [thick * k for k in (1.0, 1.4, 1.75, 1.75, 1.4, 1.0)], kit.brass(), sides=12)


def _bars(shape):
    gold = kit.brass()
    for place in plan.places():
        around = plan.angle(place)
        post = plan.BAR * (1.35 if abs(place) in (plan.GAP, plan.COUNT - plan.GAP) else 1.0)
        shape.tube([plan.round_at(plan.RADIUS, around, plan.BASE[1][1] - 0.01), *plan.dome(around)], post, gold, sides=12)
        shape.tube([plan.round_at(plan.RADIUS, around, z) for z in (0.06, 0.1, 0.112, 0.128)],
                   [post * k for k in (2.0, 2.0, 1.5, 1.0)], gold, sides=12)
        for z in (plan.BELT, plan.LINTEL, plan.SPRING):
            _ends(shape, around, z)
    for place in range(1 - plan.GAP, plan.GAP):
        _over_the_door(shape, place)


def _over_the_door(shape, place):
    """A short bar: down from the dome, in to the lintel, which is straight and lies behind the circle."""
    around = plan.angle(place)
    x, y, _ = plan.round_at(plan.RADIUS, around, 0)
    down = [(x, y + (plan.POST[1] - y) * (1 - math.cos(math.pi * k / 10)) / 2, plan.SPRING - 0.08 - (plan.SPRING - 0.16 - plan.LINTEL) * k / 10)
            for k in range(11)]
    shape.tube([(x, plan.POST[1], plan.LINTEL), *down[::-1], *plan.dome(around)], plan.BAR, kit.brass(), sides=12)
    shape.tube([(x, plan.POST[1], plan.LINTEL + dz) for dz in (0.0, 0.034, 0.05)], [plan.BAR * 1.75, plan.BAR * 1.75, plan.BAR], kit.brass(), sides=12)
    _ends(shape, around, plan.SPRING)


def _hoop(shape, z, open_at_door):
    """A ring in four arcs, sleeves over the joints."""
    first = -math.pi / 2 + (plan.POST_ANGLE if open_at_door else 0.0)
    sweep = 2 * math.pi - (2 * plan.POST_ANGLE if open_at_door else 0.0)
    shape.tube([plan.round_at(plan.RADIUS, first + sweep * k / 96, z) for k in range(97)], plan.RING, kit.brass())
    for k in range(4):
        middle = first + sweep * (k + 0.5) / 4
        middle = plan.angle(round((middle + math.pi / 2) / (2 * math.pi) * plan.COUNT - 0.5) + 0.5)
        spots = [plan.round_at(plan.RADIUS, middle + turn, z) for turn in (-0.05, -0.04, 0.04, 0.05)]
        shape.tube(spots, [plan.RING * 1.08, plan.RING * 1.32, plan.RING * 1.32, plan.RING * 1.08], kit.brass())


def _crown(shape):
    """Hub where the bars meet, finial, and the ring it hangs from."""
    gold, (_, _, top) = kit.brass(), plan.HANG
    profile = ((-0.06, 0.05), (-0.05, 0.11), (0.0, 0.125), (0.02, 0.1), (0.035, 0.05), (0.06, 0.04), (0.075, 0.062), (0.1, 0.066), (0.125, 0.04), (0.135, 0.026))
    shape.tube([(0, 0, plan.HEIGHT + z) for z, _ in profile], [r for _, r in profile], gold, sides=32)
    middle, size = top - 0.085, 0.085
    shape.tube([(size * math.cos(a), 0, middle + size * math.sin(a)) for a in (2 * math.pi * k / 40 for k in range(41))], 0.018, gold)


def _base(shape):
    gold, ((inner, outer), (low, high)) = kit.brass(), plan.BASE
    shape.arc((0, 360), ((inner, outer), (low, high - 0.012)), gold)
    shape.arc((0, 360), ((inner + 0.012, outer - 0.012), (high - 0.012, high)), gold)
    for k in range(8):  # plates over its joints, two bolts each
        x, y, _ = plan.round_at(plan.RADIUS, plan.angle(4 * k + 2.5), 0)
        shape.box((outer * x / plan.RADIUS, outer * y / plan.RADIUS, 0.029), (0.012, 0.15, 0.04), gold, turn=plan.angle(4 * k + 2.5))
        for side in (-1, 1):
            around = plan.angle(4 * k + 2.5) + side * 0.042
            shape.tube([plan.round_at(outer + out, around, 0.029) for out in (0.0, 0.014)], 0.011, gold, sides=6)


def build():
    """(bars, rings): the two meshes of the frame."""
    bars, rings = Build(), Build()
    _bars(bars)
    _base(rings)
    for z, gap in ((plan.BELT, True), (plan.LINTEL, True), (plan.SPRING, False)):
        _hoop(rings, z, gap)
    x, y = plan.POST
    rings.rod(((-x, y, plan.LINTEL), (x, y, plan.LINTEL)), plan.RING * 0.9, kit.brass())
    _crown(rings)
    return bars.obj("cage_bars"), rings.obj("cage_rings")
