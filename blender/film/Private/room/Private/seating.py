"""The bowl of rows: steps, desks with panelled fronts, benches, and what lies on the desks."""

import math
import random

from ... import kit
from ...build import Build
from ...stage import polar

ROWS, FIRST, DEPTH, RISE = 8, 7.0, 1.25, 0.5
ARC = (188, 352)
TOP = 0.8          # of a desk above its row's floor
SEAT = 0.47        # of a bench
CLEAR = (279, 290)  # degrees of the front row's desk that carry no litter: the Chief Professor's place
SIT_AT = 0.97      # how far into the row someone's hips are
PROUD = 0.015      # how far a step's nosing stands out from its riser: in the riser's plane, the two woods z-fight


def floor_of(row):
    return 0.45 + RISE * row


def row_spot(row, degrees):
    """Where someone sits, on the row's floor. Row 0 is the front."""
    return polar(FIRST + DEPTH * row + SIT_AT, degrees, floor_of(row))


def desk_spot(row, degrees, ahead=0.0):
    """A point on a desk's top. ahead: metres from the sitter's edge toward the stage."""
    return polar(FIRST + DEPTH * row + 0.54 - ahead, degrees, floor_of(row) + TOP)


def facing(spot):
    """The yaw that turns a person at `spot` toward the floor's centre."""
    return math.atan2(-spot[0], spot[1])


def _row(shape, i, woods):
    (body, dark), r, z = woods, FIRST + DEPTH * i, floor_of(i)
    shape.arc(ARC, ((r, r + DEPTH), (z - RISE - 0.1, z)), body)
    shape.arc(ARC, ((r - PROUD, r + 0.03), (z - 0.04, z + 0.012)), dark)           # nosing
    shape.arc(ARC, ((r + 0.1, r + 0.14), (z, z + TOP - 0.04)), body)               # desk front
    shape.arc(ARC, ((r + 0.08, r + 0.1), (z + 0.02, z + 0.1)), dark)               # skirting
    shape.arc(ARC, ((r + 0.08, r + 0.1), (z + TOP - 0.14, z + TOP - 0.06)), dark)  # rail
    shape.arc(ARC, ((r + 0.06, r + 0.56), (z + TOP - 0.04, z + TOP)), body)        # top
    shape.arc(ARC, ((r + 0.045, r + 0.06), (z + TOP - 0.05, z + TOP + 0.006)), dark)
    shape.arc(ARC, ((r + 0.82, r + 1.16), (z + SEAT - 0.05, z + SEAT)), dark)      # bench
    shape.arc(ARC, ((r + 0.96, r + 1.0), (z, z + SEAT - 0.05)), body)
    shape.arc(ARC, ((r + 1.15, r + 1.19), (z + 0.3, z + 0.95)), body)              # its back
    for degrees in range(ARC[0], ARC[1] + 1, 6):
        x, y, _ = polar(r + 0.087, degrees)
        shape.box((x, y, z + TOP / 2 - 0.02), (0.04, 0.08, TOP - 0.06), dark, turn=math.radians(degrees))


def bowl(wood):
    """One object. Rotates about the floor's centre."""
    shape = Build()
    for i in range(ROWS):
        _row(shape, i, (kit.wood(wood), kit.wood(_darker(wood))))
    return shape.obj("bowl")


def _darker(code):
    return "#" + "".join("%02X" % int(int(code[i:i + 2], 16) * 0.62) for i in (1, 3, 5))


def litter(rows=range(ROWS)):
    """Papers, books and pens on the desks."""
    dice, shape = random.Random(21), Build()
    papers = [kit.mat(code, rough=0.9) for code in ("#EDE3D0", "#E2D6BF", "#F4EDE0")]
    covers = [kit.mat(code, rough=0.6) for code in ("#6A2F2A", "#2F4658", "#4B5A3A", "#7A5A30")]
    for row in rows:
        for degrees in range(194, 347, 5):
            if dice.random() < 0.35 or row == 0 and CLEAR[0] < degrees < CLEAR[1]:
                continue
            x, y, z = desk_spot(row, degrees + dice.uniform(-1, 1), dice.uniform(0.12, 0.2))
            turn = facing((x, y)) + dice.uniform(-0.25, 0.25)
            if dice.random() < 0.3:
                shape.box((x, y, z + 0.016), (0.15, 0.22, 0.03), dice.choice(covers), turn=turn)
                continue
            for k in range(dice.randrange(1, 4)):
                shape.box((x + 0.006 * k, y, z + 0.0012 + 0.0016 * k), (0.21, 0.297, 0.0012), dice.choice(papers), turn=turn + 0.07 * k)
    return shape.obj("desk_litter")
