"""F3's satellite. The dish pans on a turntable and tips on a trunnion: both joints are modelled, and everything touches."""

import math

from . import kit
from .build import Build

DISH, HUB, BODY = 1.2, 0.55, -2.25   # the dish's radius, its vertex's distance from the joint, the body's height


def _looks():
    return {"white": kit.mat("#C9CCD6", rough=0.45), "grey": kit.mat("#8A8F9E", rough=0.5), "dark": kit.mat("#2A2D38", rough=0.4, metal=0.6),
            "gold": kit.mat("#D9A441", rough=0.3, metal=1.0), "strut": kit.mat("#AEB4C4", rough=0.4, metal=0.5)}


def _circle(r, shift):
    return [(r * math.cos(a), shift - HUB - 0.35 * r * r, r * math.sin(a)) for a in (math.tau * k / 128 for k in range(128))]


def _reflector(shape, looks):
    """A closed shell: a front, a back, a lip round them, and no hole at the vertex."""
    radii = [0.02 + (DISH - 0.02) * k / 24 for k in range(25)]
    for shift, look in ((0.0, looks["white"]), (0.05, looks["grey"])):
        rows = [_circle(r, shift) for r in radii]
        shape.grid(rows, (look, True)).poly(rows[0], look)
    lip = _circle(DISH, 0.02)
    shape.tube([*lip, lip[0]], 0.035, looks["grey"], sides=10)
    for r in (0.45, 0.85):
        seam = _circle(r, -0.002)
        shape.tube([*seam, seam[0]], 0.006, looks["grey"], sides=6)


def _head(looks):
    """Reflector, and the feed on its three struts."""
    shape = Build()
    _reflector(shape, looks)
    for a in (math.pi / 2 + k * math.tau / 3 for k in range(3)):
        foot = (0.95 * math.cos(a), 0.01 - HUB - 0.35 * 0.95 ** 2, 0.95 * math.sin(a))
        shape.rod((foot, (0.08 * math.cos(a), -HUB - 1.07, 0.08 * math.sin(a))), 0.02, looks["dark"])
    shape.tube([(0, -HUB - 1.21, 0), (0, -HUB - 1.05, 0), (0, -HUB - 0.93, 0)], [0.1, 0.12, 0.06], looks["gold"])
    return shape.obj("dish")


def _hub(looks):
    """What carries the dish: the cone bolted to its back, and the trunnion through it, which turns in the fork's arms."""
    shape = Build()
    shape.tube([(0, 0.18, 0), (0, 0.0, 0), (0, -HUB - 0.02, 0)], [0.1, 0.17, 0.3], looks["dark"], sides=32)
    shape.rod(((-0.36, 0, 0), (0.36, 0, 0)), 0.07, looks["grey"])
    return shape.obj("hub")


def _turntable(looks):
    """Turns on the collar of the body's post. Carries the fork."""
    shape = Build().tube([(0, 0, -0.62), (0, 0, -0.5)], 0.3, looks["gold"], sides=40)
    shape.box((0, 0, -0.44), (0.72, 0.26, 0.14), looks["dark"])
    for a in (math.tau * k / 8 for k in range(8)):
        shape.box((0.3 * math.cos(a), 0.3 * math.sin(a), -0.56), (0.05, 0.05, 0.08), looks["dark"], turn=a)
    return shape.obj("turntable")


def _fork(looks):
    """The two arms that hold the trunnion."""
    shape = Build()
    for x in (-0.31, 0.31):
        shape.box((x, 0, -0.15), (0.09, 0.22, 0.6), looks["grey"])
        shape.tube([(x - 0.07, 0, 0), (x + 0.07, 0, 0)], 0.13, looks["gold"], sides=32)
    return shape.obj("fork")


def _panel(shape, x, looks):
    blue = kit.mat("#16245E", metal=0.5, rough=0.22)
    shape.box((x, 0, BODY), (1.08, 0.05, 1.0), looks["strut"])
    for i in range(4):
        for j in range(3):
            shape.box((x - 0.39 + i * 0.26, 0, BODY - 0.31 + j * 0.31), (0.235, 0.058, 0.285), blue)


def _wing(shape, side, looks):
    """Three panels on a boom that starts inside the body, hinged to each other."""
    shape.rod(((side * 0.45, 0, BODY), (side * 1.25, 0, BODY)), 0.045, looks["strut"])
    shape.rod(((side * 1.2, 0, BODY - 0.5), (side * 1.2, 0, BODY + 0.5)), 0.03, looks["strut"])
    for k in range(3):
        x = side * (1.74 + k * 1.12)
        _panel(shape, x, looks)
        for z in (-0.3, 0.3):
            shape.box((x + side * 0.56 * (1 if k < 2 else 0), 0, BODY + z), (0.08, 0.045, 0.08), looks["strut"])


def _bus(looks):
    foil, shape = kit.mat("#C89040", metal=0.35, rough=0.42), Build()
    shape.box((0, 0, BODY), (1.0, 1.0, 1.1), foil)
    for x in (-0.5, 0.5):
        for y in (-0.5, 0.5):
            shape.box((x, y, BODY), (0.06, 0.06, 1.14), looks["dark"])
    for z in (-0.55, 0.0, 0.55):
        shape.box((0, 0, BODY + z), (1.04, 1.04, 0.05), looks["dark"])
    shape.box((0, 0, BODY + 0.6), (0.7, 0.7, 0.1), looks["dark"])
    shape.tube([(0, 0, BODY + 0.6), (0, 0, -1.1), (0, 0, -0.6)], [0.24, 0.16, 0.16], looks["strut"], sides=32)
    shape.tube([(0, 0, -0.68), (0, 0, -0.615)], 0.3, looks["dark"], sides=40)
    shape.tube([(0, -0.5, BODY), (0, -0.62, BODY)], [0.1, 0.16], looks["dark"], sides=24)
    shape.rod(((0.34, 0.34, BODY + 0.5), (0.34, 0.34, BODY + 0.72)), 0.012, looks["dark"])
    for side in (-1, 1):
        _wing(shape, side, looks)
    return shape.obj("bus")


class Satellite:
    """At the origin, dish toward -Y until it is turned."""

    def __init__(self):
        looks = _looks()
        _, table, fork, hub, dish = self.parts = [make(looks) for make in (_bus, _turntable, _fork, _hub, _head)]
        fork.parent, hub.parent, dish.parent = table, table, hub

    def aim(self, pan, tip):
        """Radians. pan about the turntable, tip about the trunnion (positive looks down)."""
        _, table, _, hub, _ = self.parts
        table.rotation_euler, hub.rotation_euler = (0, 0, pan), (tip, 0, 0)
