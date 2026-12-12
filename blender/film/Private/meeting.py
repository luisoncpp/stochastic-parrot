"""The tag's meeting: the table, chairs, the Chief's swivel chair, the lamp. What is drawn behind them is in rescale.py."""

import math

from mathutils import Matrix, Vector

from . import kit, pictures
from .build import Build

TOP, SEAT = 0.8, 0.39                        # heights of the table and of the seats
LONG, DEEP = 3.7, 1.15
HERE = Matrix.Translation((-0.75, 2.0, 0)) @ Matrix.Rotation(0.2, 4, "Z")
PLACES = [(x, 1) for x in (-1.42, 0.06, 1.42)] + [(x, -1) for x in (-1.4, -0.3, 0.8)]  # along the table; 1 is its far side
HINGE = Vector((1.85, 0.4, 0))               # of the swivel chair
SHELL = ((0.62, 0.2), (0.75, 0.25), (1.0, 0.25), (1.12, 0.19))  # its back: height, half width


def seat_of(place):
    """(floor spot, yaw) of somebody at the table."""
    x, side = place
    return HERE @ Vector((x, side * (DEEP / 2 + 0.3), 0)), 0.2 + (0 if side > 0 else math.pi)


def table():
    oak, dark, shape = kit.wood("#7A4A24"), kit.wood("#4E2E18"), Build()
    shape.box((0, 0, TOP - 0.02), (LONG, DEEP, 0.04), oak).box((0, 0, TOP - 0.08), (LONG - 0.2, DEEP - 0.2, 0.08), dark)
    for x in (-1, 1):
        for y in (-1, 1):
            foot = (x * (LONG / 2 - 0.14), y * (DEEP / 2 - 0.12))
            shape.tube([(*foot, TOP - 0.05), (*foot, 0.35), (*foot, 0.0)], [0.045, 0.036, 0.028], dark)
    shape.obj("table").matrix_world = HERE
    for k, (x, side) in enumerate(PLACES):
        page = Build().box((0, 0, 0), (0.21, 0.297, 0.002), pictures.printed(f"paper{k % 4}", (0.21, 0.297))).obj("page")
        turn = (math.pi if side > 0 else 0) + 0.1 * (k - 2)
        page.matrix_world = HERE @ Matrix.Translation((x + 0.03, side * 0.22, TOP + 0.001)) @ Matrix.Rotation(turn, 4, "Z")


def chair(place):
    oak, dark, shape = kit.wood("#6B4526"), kit.wood("#3E2818"), Build()
    shape.box((0, -0.02, SEAT - 0.02), (0.44, 0.44, 0.04), oak)
    for x in (-0.19, 0.19):
        shape.tube([(x, -0.2, SEAT - 0.02), (x, -0.2, 0)], [0.02, 0.016], dark)
        shape.tube([(x, 0.2, SEAT + 0.48), (x, 0.18, SEAT), (x, 0.2, 0)], [0.018, 0.02, 0.016], dark)
    for z in (0.2, 0.32, 0.44):
        shape.box((0, 0.2, SEAT + z), (0.38, 0.018, 0.06), oak)
    spot, yaw = seat_of(place)
    shape.obj("chair", spot).rotation_euler = (0, 0, yaw)


def _edge(height, half, face):
    """One side of the back's shell, across."""
    return [(half * u, 0.25 + 0.025 * face - 0.07 * u * u, height) for u in (k / 8 - 1 for k in range(17))]


def swivel():
    """A padded shell and seat on a column and five feet. It turns about its column. Returns the part that turns."""
    hide, steel, shape = kit.mat("#A03A3C", rough=0.35), kit.mat("#8A8C90", metal=1.0, rough=0.3), Build()
    shape.ball((0, 0, 0.47), (0.27, 0.26, 0.06), hide)
    shape.tube([(0, 0.16, 0.46), (0, 0.27, 0.56), (0, 0.27, 0.68)], 0.022, steel)
    shape.shut([_edge(z, w, -1) + _edge(z, w, 1)[::-1] for z, w in SHELL], (hide, True))
    top = shape.obj("swivel", HINGE)
    base = Build().rod(((0, 0, 0.1), (0, 0, 0.42)), 0.028, steel)
    for k in range(5):
        a = 2 * math.pi * k / 5
        foot = (0.28 * math.cos(a), 0.28 * math.sin(a))
        base.tube([(0, 0, 0.12), (*foot, 0.07)], [0.026, 0.016], steel)
        base.ball((*foot, 0.03), (0.03, 0.03, 0.03), kit.mat("#1A1A1E"))
    base.obj("base_swivel", HINGE)
    return top


def grip(turn):
    """The back's edge his hand is on, when the chair has turned so."""
    return HINGE + Matrix.Rotation(turn, 3, "Z") @ Vector((0.245, 0.195, 1.0))


def lamp():
    """Hangs over the table. Returns its light."""
    at, shape = HERE @ Vector((-0.75, 0, 0)), Build()
    shape.rod(((0, 0, 2.5), (0, 0, 13.9)), 0.008, kit.mat("#17130F"))
    rings = ((0.04, 2.52), (0.09, 2.5), (0.27, 2.34), (0.265, 2.34), (0.08, 2.48))
    rows = [[(r * math.cos(a), r * math.sin(a), z) for a in (2 * math.pi * k / 32 for k in range(33))] for r, z in rings]
    shape.grid(rows, (kit.mat("#274438", rough=0.3), True))
    shape.ball((0, 0, 2.4), (0.05, 0.05, 0.05), kit.mat("#FFD39A", glow=6, key="tag")).obj("pendant", (at.x, at.y, 0))
    return kit.lamp("SPOT", ((at.x, at.y, 2.33), (at.x, at.y, 0)), (260, "#FFD39A", 140))
