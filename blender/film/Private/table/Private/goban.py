"""A go board in the middle of a game, its bowl, and the stone that is about to be played."""

import math

from mathutils import Vector

from ... import finish, kit
from ...build import Build

LINES, PITCH, THICK = 13, 0.033, 0.05
STONE = (0.0152, 0.0048)             # radius and half thickness
BLACK = ((2, 3), (3, 2), (3, 3), (4, 2), (2, 5), (5, 3), (9, 2), (10, 3), (10, 5), (9, 6), (3, 9), (2, 9), (4, 10), (10, 11), (9, 11))
WHITE = ((1, 3), (2, 2), (4, 3), (5, 2), (3, 5), (6, 3), (9, 3), (10, 2), (11, 4), (10, 6), (3, 10), (2, 10), (4, 9), (9, 10), (10, 10))
MOVE = (10, 8)                       # the impossible point: in the open, touching nothing
BOWL = (0.305, -0.11)


class Goban:
    def __init__(self, spot):
        """spot: on the table, under its middle."""
        self._middle = Vector(spot) + Vector((0, 0, THICK))
        self._board(spot)
        dark, pale = kit.mat("#15120F", rough=0.28), kit.mat("#F1EDE2", rough=0.2)
        stones = Build()
        for points, tone in ((BLACK, dark), (WHITE, pale)):
            for point in points:
                stones.ball(self.point(point), (STONE[0], STONE[0], STONE[1]), tone, sides=20)
        stones.obj("stones")
        self.move = MOVE
        self.stone = Build().ball((0, 0, 0), (STONE[0], STONE[0], STONE[1]), dark, sides=24).obj("stone_move")
        self.bowl = self._bowl(Vector(spot), dark)

    def point(self, place):
        """The middle of a stone that lies on a crossing."""
        x, y = ((c - (LINES - 1) / 2) * PITCH for c in place)
        return self._middle + Vector((x, y, STONE[1] + 0.0003))

    def _board(self, spot):
        wood, ink, half = finish.wood("#D2A25C"), kit.mat("#2A1C10", rough=0.8), (LINES - 1) / 2 * PITCH
        shape, wide = Build(), LINES * PITCH + 0.02
        shape.box((0, 0, THICK / 2), (wide, wide, THICK), wood)
        for k in range(LINES):
            o = (k - (LINES - 1) / 2) * PITCH
            shape.box((o, 0, THICK), (0.0011, 2 * half, 0.0004), ink).box((0, o, THICK), (2 * half, 0.0011, 0.0004), ink)
        for x in (3, 6, 9):
            for y in (3, 6, 9):
                at = ((x - 6) * PITCH, (y - 6) * PITCH, THICK)
                shape.tube([at, (at[0], at[1], at[2] + 0.0003)], 0.0026, ink, sides=10)
        shape.obj("goban", spot)

    def _bowl(self, spot, dark):
        """A wooden bowl of dark stones. Returns where the top stone lies."""
        wood, at, shape = finish.wood("#6A3B22"), spot + Vector((*BOWL, 0)), Build()
        profile = ((0.03, 0.0), (0.06, 0.004), (0.076, 0.026), (0.074, 0.042), (0.07, 0.042), (0.071, 0.026), (0.056, 0.011), (0.004, 0.01))
        shape.shut([[(r * math.cos(a), r * math.sin(a), z) for a in (2 * math.pi * k / 40 for k in range(40))] for r, z in profile], (wood, True))
        for k in range(22):
            r, a = 0.01 + 0.043 * ((k * 0.618) % 1), k * 2.4
            shape.ball((r * math.cos(a), r * math.sin(a), 0.018 + 0.004 * (k % 4)), (STONE[0], STONE[0], STONE[1]), dark, sides=16)
        shape.obj("stone_bowl", at)
        return at + Vector((0, 0, 0.041))
