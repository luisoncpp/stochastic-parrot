"""The dais and the carved desk he stands on."""

from ... import finish, kit
from ...build import Build

TOP = 0.96                # the height of the desk's top
WIDE, DEEP = 1.9, 0.9
DAIS = 0.18


def dais():
    """A carpeted step under the desk."""
    red, gold = finish.cloth("#7A2430", 140.0), kit.brass()
    shape = Build().box((0, 0, DAIS / 2), (3.6, 2.6, DAIS), red)
    for y in (-1.31, 1.31):
        shape.box((0, y, DAIS - 0.015), (3.6, 0.02, 0.03), gold)
    return shape.obj("dais")


def desk():
    oak, dark = kit.wood("#6A3B22"), kit.wood("#44240F")
    shape = Build().box((0, 0, TOP - 0.03), (WIDE, DEEP, 0.06), oak)
    shape.box((0, 0, (DAIS + TOP) / 2 - 0.03), (WIDE - 0.2, DEEP - 0.16, TOP - DAIS - 0.06), dark)
    for x in (-0.56, 0.0, 0.56):
        for y in (-1, 1):
            shape.box((x, y * (DEEP / 2 - 0.075), 0.56), (0.46, 0.02, 0.54), oak)
    shape.box((0, 0, DAIS + 0.04), (WIDE - 0.1, DEEP - 0.08, 0.08), oak)
    return shape.obj("table_rostrum")
