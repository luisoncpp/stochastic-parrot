"""The landing outside the hall's side door, at the top of the university's tower. Public interface: build(), Outside, and the places in it.

The floor is z = 0. The window wall's inner face is y = 0 and the city is toward +Y. He comes in through the door at y = DOOR.
"""

from .Private import chairs, shell, square, tower

__all__ = ["APEX", "CEILING", "DOOR", "EDGE", "GROUND", "HALF", "SILL", "SQUARE", "Outside", "build"]

HALF, SILL, EDGE = shell.HALF, shell.SILL, shell.EDGE  # of the open window: half its width, its sill's top, y where the ledge ends
DOOR, CEILING = shell.DOOR, shell.CEILING
APEX = tower.APEX        # the tip of the tower's roof
GROUND = -62.0         # of the street
SQUARE = GROUND + 1.2  # of the square at the tower foot. Any lower and the street shows through it from the window


def build():
    """Everything in it. Returns (lamps of the hall's light through the door, lamps of the city's through the window)."""
    shell.build()
    chairs.scatter()
    return shell.spill(), shell.neon()


class Outside:
    """The tower the landing is at the top of, and the square at its foot."""

    def __init__(self):
        self._tower = tower.Tower(SQUARE)
        square.build(SQUARE)

    def show(self, dark=0.0, flash=0.0):
        """dark: how much of the light in the tower has gone out, from the street up. flash: how much brighter it is for a moment."""
        self._tower.show(dark, flash)
