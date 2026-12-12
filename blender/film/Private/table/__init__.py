"""The small table in the window's light in B5: a locked chest, a game of go, a cup of tea, the stool the grandmaster has just left.

Public interface: Table, with where everything on it and by it is, in world metres, and LOCK. Its long side runs along Y.
"""

from mathutils import Vector

from .. import kit
from ..build import Build
from .Private import goban, lock, tea

__all__ = ["HIGH", "LOCK", "Table"]

HIGH, SIZE = 0.72, (0.92, 1.3)
LOCK = 1.22  # which way the chest's lock faces: turned from -Y toward +X, where he stands


def _table(shape, oak, dark):
    (wide, long) = SIZE
    shape.box((0, 0, HIGH - 0.018), (wide, long, 0.036), oak).box((0, 0, HIGH - 0.075), (wide - 0.1, long - 0.1, 0.08), dark)
    for x in (-1, 1):
        for y in (-1, 1):
            spot = (x * (wide / 2 - 0.08), y * (long / 2 - 0.08))
            shape.tube([(*spot, HIGH - 0.05), (*spot, 0.3), (*spot, 0.0)], [0.034, 0.028, 0.022], dark)


class Table:
    def __init__(self, spot):
        """spot: the floor under its middle."""
        x, y, z = spot
        shape = Build()
        _table(shape, kit.wood("#7A4A24"), kit.wood("#4E2E18"))
        shape.obj("table", spot)
        self.top = z + HIGH
        self.goban = goban.Goban((x + 0.02, y + 0.05, self.top))
        self.chest = lock.Chest((x + 0.04, y - 0.42, self.top), LOCK)
        self.cup = tea.Cup((x - 0.37, y - 0.08, self.top))
        self.stool = tea.stool((x - 1.12, y + 0.34, z))  # pushed back: he got up from it

    @property
    def bowl(self):
        """Where the next stone waits."""
        return Vector(self.goban.bowl)
