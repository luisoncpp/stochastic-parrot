"""K1's and K8's set: the arena, or while it is not there the bare hall with a raised dais. One interface for both."""

import traceback

import bpy

from . import kit, people, room, throne
from .arena import plan

HIGH = plan.HIGH


class _Bare:
    """Stands in for arena.Arena."""

    def __init__(self, s):
        room.hall(s, "throne")
        throne.dais(tuple((radius, high) for radius, _, high in plan.RINGS))
        self.throne = throne.Throne((0, 0, HIGH), 0)
        self._lamps = [kit.lamp("SPOT", spec, (0, "#FFD9A8", 30)) for spec in plan.SPOTS]

    def levels(self, values):
        for lamp, value in zip(self._lamps, values):
            lamp.data.energy = 1500 * value

    def tallies(self, power):
        pass

    def chief(self, person):
        (x, y, z), _ = plan.PIT
        return person.put((x, y, z), 3.14159)


class _Real:
    def __init__(self, s):
        from . import arena
        self.arena = arena.Arena(s)
        self.throne = self.arena.throne

    def levels(self, values):
        self.arena.spots.show(list(values))

    def tallies(self, power):
        self.arena.cams.show(power)

    def chief(self, person):
        return self.arena.chief(person)


def court(s):
    before = set(bpy.data.objects)
    try:
        return _Real(s)
    except Exception:                                   # while the arena is being written; goes when it stands
        traceback.print_exc()
    for thing in set(bpy.data.objects) - before:
        bpy.data.objects.remove(thing)
    return _Bare(s)


def chief():
    return people.Person("chief")
