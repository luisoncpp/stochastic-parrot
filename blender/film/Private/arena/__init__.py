"""The hall from J2 to L4. Public interface: Arena, and plan (where things are, no Blender)."""

import importlib

import bpy
from mathutils import Vector

from .. import kit, parked, revolve, room, throne
from . import plan
from .Private import cranes, dais, litter, monitor, night, rig

__all__ = ["Arena", "plan"]

WOOD = room.HALL["throne"][7]
CROWD_ROWS = 6     # rows with experts in them, from the front; the drones keep the others


class House:
    """The hall's own light: everything that was lit before the rig came on."""

    def __init__(self, s):
        self._back = next(n for n in s.scene.world.node_tree.nodes if n.type == "BACKGROUND")
        self._air = self._back.inputs[1].default_value
        self._lamps = [(o.data, o.data.energy) for o in bpy.data.objects if o.type == "LIGHT"]

    def show(self, share):
        self._back.inputs[1].default_value = self._air * share
        for data, power in self._lamps:
            data.energy = power * share


def _optional(name):
    """A module another hand writes: missing or broken, the set opens without it."""
    try:
        return importlib.import_module(name, __package__)
    except Exception as fault:
        print("ARENA without", name, repr(fault), flush=True)
        return None


class _Nobody:
    def act(self, **_):
        pass


def _crowd():
    module = _optional(".Private.crowd")
    if not module or not hasattr(module, "Crowd"):
        return _Nobody(), 0
    try:
        return module.Crowd(range(CROWD_ROWS)), CROWD_ROWS
    except Exception as fault:
        print("ARENA without its crowd", repr(fault), flush=True)
        return _Nobody(), 0


def _clear(drones, rows):
    """Takes the parked drones of the first rows away: the experts sit there."""
    kept = []
    for (row, _, _), pair in zip(parked.places(), drones.eyes):
        if row >= rows:
            kept.append(pair)
            continue
        root = pair[1].parent
        for thing in (*root.children, root):
            bpy.data.objects.remove(thing)
    drones.eyes = kept


class Arena:
    """s: the Stage. The shot places bird, professor and camera. Public parts: throne, cage (None until it exists), spots, cams, monitor, crowd, drones, house."""

    def __init__(self, s, crowd=True, rise=1.0, pit=True):
        room.hall(s, "throne")
        night.windows()
        self.floor = revolve.Revolve(WOOD, docked=True)
        self.floor.sink(1.0 if pit else 0.0)
        self._dais, self.throne = dais.Dais(), throne.Throne((0, 0, 0), 0)
        self.drones, self.crowd = parked.Parked(), _Nobody()
        self.house = House(s)
        self.house.show(0.45)
        self.spots, self.cams, self.monitor = rig.Rig(), cranes.Cranes(), monitor.Monitor()
        if crowd:
            self.crowd, rows = _crowd()
            _clear(self.drones, rows)
        self.drones.show([1.0] * parked.RANKS, 1.0)
        maker = _optional("..cage") if pit else None
        self.cage = maker.Cage(plan.CAGE[0], plan.CAGE[3]) if maker and hasattr(maker, "Cage") else None
        if pit:
            litter.pages()
        self.rise(rise)

    def chief(self, person, yaw=3.14159265, at=(0.0, 0.0)):
        """Stands a Person on the pit's floor. at: off its middle. yaw pi looks at the throne."""
        (x, y, z), _ = plan.PIT
        return person.put((x + at[0], y + at[1], z), yaw)

    def rise(self, share):
        """Telescopes the dais: 0 as H1 left it, 1 up. Returns the height of the throne's floor."""
        high = self._dais.rise(share)
        self.throne.root.location.z = high
        return high

    def seat(self):
        """(world point in the middle of the cushion's top, its height), as pressed and as risen."""
        high = self.throne.root.location.z + throne.SEAT - throne.CUSHION * (1 - self.throne.cushion.scale.z)
        return Vector((0, sum(throne.DEEP) / 2, high)), high
