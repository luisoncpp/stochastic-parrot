"""The trading floor of F1-F2: a wall of screens, the trader's desk and chair, a cup in its saucer, a gallery with a railing.

Public interface: Room. The screens hang on the wall at +Y; the trader sits facing -Y, with his back to them.
"""

from .. import kit
from .Private import china, furniture, screens, shell, stations

__all__ = ["Room"]


class Room:
    def __init__(self, stage, gallery=False):
        """gallery: with the railing the camera of F1 comes down past."""
        stage.air("#4A5488", 0.8)
        shell.build()
        if gallery:
            shell.railing()
        furniture.desk()
        furniture.chair()
        stations.build()
        self.floor, self.desk_top = 0.0, furniture.TOP
        self.seat_at = (*furniture.SEAT, self.floor)  # the floor under whoever sits there
        self.cup = china.Cup((0.42, 1.97, furniture.TOP))
        self._screens = [screens.Screen(name, spot) for name, spot in screens.PLACES]
        kit.lamp("AREA", ((-0.5, 3.4, 4.4), (0, 2, 0.5)), (150, "#9AA8FF", 2.5))
        kit.lamp("AREA", ((-3.0, 1.5, 4.9), (-2.0, 5.7, 2.2)), (170, "#B8C4FF", 2.0))
        kit.lamp("AREA", ((3.4, -0.6, 3.4), (0.9, 2.6, 1.0)), (150, "#FFC27A", 1.2))
        kit.lamp("AREA", ((-3.2, -2.6, 3.6), (0.5, 1.5, 0.7)), (200, "#FFD8B0", 1.6))

    def show(self, t):
        """The screens' pictures at a song second."""
        for screen in self._screens:
            screen.show(t)
