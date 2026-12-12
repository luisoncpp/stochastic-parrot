"""The door: stiles, rails, pane in its bead, hinges round a pin. Its space: the hinge's axis is x = y = 0, z is the cage's."""

from ... import kit
from ...build import Build
from . import glass, plan

LEAF = 0.018   # a leaf's half height beyond its knuckle


def _frame(shape):
    gold, left, right = kit.brass(), plan.FIRST, plan.FIRST + plan.WIDE
    for x in (left, right):
        shape.tube([(x, 0, plan.LOW), (x, 0, plan.TOP)], plan.STILE, gold, round=True)
    for z in (plan.LOW, plan.TOP):
        shape.rod(((left, 0, z), (right, 0, z)), plan.STILE, gold)
    for x in (left, right):
        for z in (plan.LOW, plan.TOP):
            shape.ball((x, 0, z), (plan.STILE * 1.35,) * 3, gold, sides=16)


def _bead(shape):
    """Both sides of the pane's edge, so that the glass is held."""
    gold, (middle, _, height) = kit.brass(), plan.PANE
    wide, tall = size()
    for y in (-1, 1):
        for x in (-1, 1):
            shape.box((middle + x * wide / 2, y * (plan.PLY / 2 + 0.003), height), (0.016, 0.006, tall), gold)
        for z in (-1, 1):
            shape.box((middle, y * (plan.PLY / 2 + 0.003), height + z * tall / 2), (wide, 0.006, 0.016), gold)


def _knuckles(shape, on_door):
    """Three knuckles a hinge: the middle one is the door's, the others the post's."""
    gold = kit.brass()
    for z in plan.HINGES:
        for dz, mine in ((-0.042, False), (0.0, True), (0.042, False)):
            if mine == on_door:
                shape.tube([(0, 0, z + dz - 0.0205), (0, 0, z + dz + 0.0205)], 0.013, gold)
                end = (plan.FIRST, 0.0) if on_door else (-plan.POST[0] - plan.PIN[0], plan.POST[1] - plan.PIN[1])
                _leaf(shape, end, z + dz)


def _leaf(shape, end, z):
    """A strap from the knuckle to what it holds, and the collar round that."""
    gold = kit.brass()
    shape.tube([(0, 0, z), (*end, z)], 0.009, gold)
    thick = plan.STILE * 1.2 if end[1] == 0 else plan.BAR * 1.35 * 1.2
    shape.tube([(*end, z - LEAF), (*end, z + LEAF)], thick, gold)


def size():
    """(width, height) of the pane."""
    return plan.WIDE - plan.STILE, plan.TOP - plan.LOW - plan.STILE


def build():
    """(door, pane, what the post carries of the hinges)."""
    shape, pin = Build(), Build()
    _frame(shape)
    _bead(shape)
    _knuckles(shape, on_door=True)
    _knuckles(pin, on_door=False)
    for z in plan.HINGES:
        pin.tube([(0, 0, z - 0.07), (0, 0, z + 0.072)], 0.007, kit.brass(), round=True)
        pin.ball((0, 0, z + 0.074), (0.013, 0.013, 0.01), kit.brass(), sides=16)
    wide, tall = size()
    pane = Build().box(plan.PANE, (wide, plan.PLY, tall), glass.material()).obj("cage_pane")
    return shape.obj("cage_door", (*plan.PIN, 0)), pane, pin.obj("cage_hinges", (*plan.PIN, 0))
