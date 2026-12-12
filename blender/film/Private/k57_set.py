"""The hall K5 and K7 play in: the arena when it exists, otherwise a stand-in with its numbers. And a dimmer for everything that lights it."""

import math

import bpy

from . import kit, people, props, throne
from .room import hall

FLOOR = 0.84                # the throne's floor, with the dais up
CAGE, PIT = (0.0, -3.2), -1.8


class StandIn:
    def __init__(self, s):
        hall(s, "throne")
        for obj in [o for o in bpy.data.objects if o.name == "floor"]:
            obj.hide_render = True
        throne.Throne((0, 0, FLOOR), 0)
        throne.dais(tuple((1.7 - 0.17 * k, 0.14 * (k + 1)) for k in range(6)))
        cage, _ = props.cage(1.2, 3.4, 26)
        cage.location = (*CAGE, PIT)

    def chief(self, person):
        return person.put((*CAGE, PIT), math.pi)


def build(s):
    """Returns (set, the professor in the cage)."""
    try:
        from .arena import Arena
        place = Arena(s, crowd=True, rise=1.0, pit=True)
    except Exception as missing:
        print("k57_set: no arena yet:", missing)
        place = StandIn(s)
    chief = people.Person("chief")
    place.chief(chief)
    return place, chief


class Dimmer:
    """Remembers everything that lights the set as built. Lamps made later don't belong to it."""

    def __init__(self, s):
        self._lamps = [(o.data, o.data.energy) for o in bpy.data.objects if o.type == "LIGHT"]
        self._air = next(n for n in s.scene.world.node_tree.nodes if n.type == "BACKGROUND").inputs[1]
        self._strength = self._air.default_value
        shaders = [kit.shader_of(m) for m in bpy.data.materials if m.node_tree and any(n.type == "BSDF_PRINCIPLED" for n in m.node_tree.nodes)]
        self._glows = [(x.inputs["Emission Strength"], x.inputs["Emission Strength"].default_value) for x in shaders if x.inputs["Emission Strength"].default_value > 0]

    def level(self, lamps, air, glows):
        """Shares of what each was when the set was built."""
        for data, watts in self._lamps:
            data.energy = watts * lamps
        self._air.default_value = self._strength * air
        for socket, strength in self._glows:
            socket.default_value = strength * glows
