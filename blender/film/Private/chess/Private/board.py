"""The board, the table it lies on, the clock, and where every piece stands."""

import math

from mathutils import Vector

from ... import finish, kit
from ...build import Build
from . import pieces, rules

CELL, BORDER, THICK = 0.032, 0.011, 0.012
EDGE = 4 * CELL + BORDER
TOP, SIZE = 0.74, (0.96, 0.62)        # the table: its top, along X and along Y
CLOCK = (0.26, -0.1)                  # beside the h-file


def spot(name):
    """The point of the board a square's middle is at."""
    at = rules.square(name)
    return Vector(((at % 8 - 3.5) * CELL, (at // 8 - 3.5) * CELL, TOP + THICK))


def _board():
    pale, dark, rim = (finish.new(code, name, rough=0.55) for code, name in (("#D9BE92", "chess_pale"), ("#4A2C20", "chess_dark"), ("#33190F", "chess_rim")))
    for (_, graph), code in ((pale, "#D9BE92"), (dark, "#4A2C20"), (rim, "#33190F")):
        if graph:
            finish._paint(graph, code, finish._grain(graph))
    shape, z = Build(), TOP + THICK
    shape.box((0, 0, TOP + THICK / 2 - 0.0004), (2 * EDGE, 2 * EDGE, THICK - 0.0008), rim[0])
    for k in range(64):
        x, y, _ = spot("abcdefgh"[k % 8] + str(k // 8 + 1))
        shape.box((x, y, z - 0.0006), (CELL, CELL, 0.0012), pale[0] if (k % 8 + k // 8) % 2 else dark[0])
    shape.obj("chessboard")


def _table():
    oak, dark, (wide, long) = kit.wood("#6B3F22"), kit.wood("#3E2416"), SIZE
    shape = Build().box((0, 0, TOP - 0.016), (wide, long, 0.032), oak).box((0, 0, TOP - 0.07), (wide - 0.1, long - 0.1, 0.076), dark)
    for x in (-1, 1):
        for y in (-1, 1):
            at = (x * (wide / 2 - 0.07), y * (long / 2 - 0.07))
            shape.tube([(*at, TOP - 0.04), (*at, 0.3), (*at, 0.0)], [0.032, 0.026, 0.021], dark)
    shape.obj("table")


def _clock():
    (x, y), wood, shape = CLOCK, kit.wood("#4A2C1A"), Build()
    shape.box((x, y, TOP + 0.052), (0.055, 0.16, 0.09), wood).box((x, y, TOP + 0.005), (0.07, 0.175, 0.01), wood)
    for side, (hours, minutes) in ((-1, (0.5, 5.5)), (1, (0.3, 2.2))):
        front, middle = x - 0.0275, (y + side * 0.036, TOP + 0.054)
        for thick, radius, finish_of in ((0.004, 0.031, kit.brass()), (0.0048, 0.028, kit.mat("#EFE6D0", rough=0.5))):
            shape.tube([(front, *middle), (front - thick, *middle)], radius, finish_of, sides=32)
        for turn, long in ((hours, 0.014), (minutes, 0.023)):
            tip = (middle[0] + long * math.sin(turn), middle[1] + long * math.cos(turn))
            shape.rod(((front - 0.0056, *middle), (front - 0.0056, *tip)), 0.0012, kit.mat("#1A1410"))
        shape.tube([(x, y + side * 0.05, TOP + 0.094), (x, y + side * 0.05, TOP + (0.112 if side > 0 else 0.104))], 0.008, kit.brass())
    shape.obj("clock")


def facing(kind, white):
    """Which way a piece looks: knights a little to the side, the way people leave them."""
    return (math.pi if white else 0) + (0.9 if kind == "n" else 0)


class Table:
    """things: {square name at the start of G1: (object, kind)}."""

    def __init__(self):
        _table()
        _board()
        _clock()
        position = rules.START
        for move in rules.GAME[:rules.PLAYED]:
            position = rules.play(position, rules.ends(move))
        ivory, ebony = kit.mat("#E9D8B4", rough=0.24), kit.mat("#1B1416", rough=0.2)
        made, self.things = {}, {}
        for at, letter in enumerate(position):
            if letter == ".":
                continue
            kind, white = letter.lower(), letter.isupper()
            if letter not in made:
                made[letter] = pieces.mesh(kind, ivory if white else ebony, f"chess_{'white' if white else 'black'}_{kind}")
            name = "abcdefgh"[at % 8] + str(at // 8 + 1)
            thing = kit.add(made[letter], spot(name))
            thing.name = f"piece_{name}"
            thing.rotation_euler = (0, 0, facing(kind, white))
            self.things[name] = (thing, kind)
