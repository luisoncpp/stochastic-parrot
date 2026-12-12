"""The other desks, behind the trader and to the sides: nobody at them, their screens off."""

from ... import finish, kit
from ...build import Build
from .furniture import TOP

# the middle of a desk, its length, where along it its screens stand
STATIONS = (((2.75, 4.35), 1.7, (-0.36, 0.36)), ((-2.7, 4.2), 1.7, (-0.4, 0.32)))


def _monitor(shape, spot, turn):
    (x, y), case, glass = spot, kit.mat("#14161F", rough=0.35), kit.mat("#0B0F24", rough=0.12)
    shape.box((x, y, TOP + 0.31), (0.6, 0.035, 0.36), case, turn=turn)
    shape.box((x, y, TOP + 0.31), (0.56, 0.038, 0.32), glass, turn=turn)
    shape.rod(((x, y + 0.03, TOP), (x, y + 0.03, TOP + 0.2)), 0.02, case).box((x, y + 0.03, TOP + 0.006), (0.22, 0.16, 0.012), case)


def _chair(shape, spot):
    (x, y), leather, steel = spot, finish.cloth("#5A3038", 120.0), kit.mat("#8A90A0", rough=0.25, metal=1.0)
    shape.box((x, y, 0.4), (0.48, 0.44, 0.08), leather).box((x, y + 0.26, 0.75), (0.44, 0.06, 0.46), leather)
    shape.rod(((x, y + 0.2, 0.4), (x, y + 0.26, 0.6)), 0.024, steel).rod(((x, y, 0.03), (x, y, 0.4)), 0.03, steel)
    shape.rod(((x, y, 0.0), (x, y, 0.03)), 0.27, steel)


def _station(spec):
    (x, y), long, places = spec
    oak, steel, shape = kit.wood("#7A5236"), kit.mat("#31364A", rough=0.4, metal=0.7), Build()
    shape.box((x, y, TOP - 0.02), (long, 0.7, 0.04), oak).box((x, y - 0.3, 0.5), (long - 0.16, 0.02, 0.4), steel)
    for side in (-1, 1):
        for depth in (-1, 1):
            shape.box((x + side * (long / 2 - 0.07), y + depth * 0.29, TOP / 2 - 0.02), (0.06, 0.06, TOP - 0.04), steel)
    for k, along in enumerate(places):
        _monitor(shape, (x + along, y - 0.05), 0.16 * (1 - 2 * k))
    _chair(shape, (x + 0.1, y + 0.52))
    shape.box((x - 0.1, y + 0.2, TOP + 0.01), (0.4, 0.14, 0.02), kit.mat("#20222E", rough=0.5))
    shape.obj("station")


def build():
    for spec in STATIONS:
        _station(spec)
