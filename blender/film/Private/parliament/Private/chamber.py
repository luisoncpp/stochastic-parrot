"""The whole room, its members and its light."""

import math

from mathutils import Vector

from ... import kit, room
from . import members, rostrum, shell

WOOD = "#6E3A28"


class Chamber:
    """desk is the rostrum's. members are (root, head) pairs of linked copies, seated, looking at the desk."""

    def __init__(self, stage):
        stage.air("#5A4660", 0.45)
        shell.build()
        self.tiers = room.bowl(WOOD)
        self.tiers.rotation_euler.z = math.pi
        papers = room.litter()
        papers.rotation_euler.z = math.pi
        self.dais, self.desk = rostrum.dais(), rostrum.desk()
        self.members = members.seat()
        self._light()

    def _light(self):
        kit.lamp("AREA", ((-5, -3, 9), (0, 1, 1.2)), (420, "#FFC890", 3.0))
        kit.lamp("AREA", ((7, 3, 10), (0, 0, 1.0)), (420, "#8A92FF", 4.0))
        kit.lamp("AREA", ((0, 3, 13), (0, 11, 3)), (2400, "#FFBE88", 6.0))
        kit.lamp("AREA", ((0, -4, 12), (0, -18, 5)), (900, "#FFBE88", 5.0))

    def light_him(self, at, front):
        """His own two lamps, the same in every shot here: warm on the side the lens is on, cool on the other. front: from him to the lens."""
        ahead = Vector((*front, 0)).normalized()
        side, spot = Vector((-ahead.y, ahead.x, 0)), Vector(at) + Vector((0, 0, 0.2))
        kit.lamp("AREA", (spot + ahead * 1.15 + side * 0.9 + Vector((0, 0, 0.9)), spot), (13, "#FFEBDD", 0.6))
        kit.lamp("AREA", (spot - ahead * 0.8 - side * 0.9 + Vector((0, 0, 0.8)), spot), (16, "#8FA0FF", 0.5))

    def murmur(self, t):
        """Heads that turn a little, each at its own pace."""
        for i, (_, head) in enumerate(self.members):
            head.rotation_euler = (0.06 * math.sin(t * 0.9 + i), 0, 0.3 * math.sin(t * 0.6 + i * 2.4))
