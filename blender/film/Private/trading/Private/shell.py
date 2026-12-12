"""The room itself: floor, walls, ceiling with strip lights, the gallery's railing the camera comes down past."""

from ... import finish, kit
from ...build import Build

HALF, BACK, FRONT, HIGH = 6.5, 5.7, -7.0, 5.2


def build():
    wall, trim, deep, middle = finish.plaster("#5A6494"), kit.wood("#6A4630"), BACK - FRONT, (BACK + FRONT) / 2
    Build().box((0, middle, -0.05), (2 * HALF, deep, 0.1), finish.cloth("#424A74", 60.0)).obj("floor")
    shape = Build().box((0, BACK + 0.1, HIGH / 2), (2 * HALF, 0.2, HIGH), wall).box((0, FRONT - 0.1, HIGH / 2), (2 * HALF, 0.2, HIGH), wall)
    for x in (-HALF - 0.1, HALF + 0.1):
        shape.box((x, middle, HIGH / 2), (0.2, deep, HIGH), wall)
    shape.box((0, BACK - 0.02, 0.4), (2 * HALF, 0.05, 0.8), trim)
    shape.box((0, middle, HIGH + 0.05), (2 * HALF, deep, 0.1), finish.plaster("#4A5482")).obj("walls")
    _fittings()


def _fittings():
    lit, case, stone = kit.mat("#C9D6FF", glow=2.2), kit.mat("#20243A", rough=0.5), kit.mat("#59648F", rough=0.6)
    shape = Build()
    for x in (-3.6, 0, 3.6):
        shape.box((x, 1.6, HIGH - 0.04), (0.3, 5.0, 0.08), case).box((x, 1.6, HIGH - 0.085), (0.2, 4.8, 0.012), lit)
    for x in (-5.8, 5.8):
        shape.box((x, BACK - 0.2, HIGH / 2), (0.5, 0.4, HIGH), stone)
    shape.obj("fittings")


def railing():
    """The gallery's edge, in front of the camera when it starts up there."""
    metal, shape = kit.mat("#A98A4C", rough=0.3, metal=1.0), Build()
    for z in (2.5, 2.9):
        shape.rod(((-HALF, -1.2, z), (HALF, -1.2, z)), 0.022, metal)
    for k in range(14):
        x = -HALF + 0.5 + k
        shape.rod(((x, -1.2, 1.95), (x, -1.2, 2.9)), 0.014, metal)
    shape.box((0, -1.25, 1.87), (2 * HALF, 0.25, 0.16), kit.wood("#3A2A24")).obj("gallery")
