"""The command room of F5-F6: behind thick glass a console with the red switch; on our side the desk its cable runs over, cut.

Public interface: Officer (a general: 0, 1 or 2), Bunker, with where its touchable things are, in world metres. The generals face -Y.
"""

import bpy
from mathutils import Vector

from .. import kit
from .Private import console, desk, officers, walls

__all__ = ["Bunker", "CUT", "Officer", "TRAVEL"]

Officer, TRAVEL = officers.Officer, console.TRAVEL
CUT = Vector(desk.CUT)


class Bunker:
    def __init__(self):
        walls.room()
        walls.window()
        console.add()
        console.stations()
        self._cap = console.cap()
        desk.add()
        desk.cable()
        desk.feathers()
        _lamps()
        self.top = Vector(console.SWITCH)      # the released switch's top
        self.counter = console.TOP             # the console's height

    def press(self, depth):
        """depth: metres the switch is down, 0 to TRAVEL."""
        self._cap.location.z = self.top.z - depth


def _lamps():
    kit.lamp("AREA", ((0.3, 2.3, 3.0), (0.2, 1.8, 1)), (130, "#FFE2BC", 1.4))
    for x, watts in ((-0.35, 15), (1.35, 11)):
        _spare_glass(kit.lamp("AREA", ((x, 0.85, 1.9), (x + 0.35, 1.8, 1.5)), (watts, "#FFDDB0", 0.6)))
    kit.lamp("AREA", ((0.3, 5.6, 3.0), (0.2, 5.6, 0)), (260, "#CFE0F0", 2.2))
    kit.lamp("AREA", ((1.0, 8.2, 2.9), (1.4, 9, 1)), (70, "#FFD8A0", 0.8))
    desk_lamp = kit.lamp("SPOT", ((0.9, -0.95, 2.1), (-0.05, -0.62, 0.92)), (75, "#FFE6C8", 62))
    desk_lamp.data.shadow_soft_size, desk_lamp.data.spot_blend = 0.03, 0.9
    kit.lamp("AREA", ((-1.9, -1.5, 2.0), (0, -0.5, 0.9)), (34, "#8FB4E0", 0.8))


def _spare_glass(lamp):
    """A lamp this near the pane draws a beam in it: light everything but the glass."""
    spared = bpy.data.collections.get("pane") or bpy.data.collections.new("pane")
    for thing in bpy.data.objects:
        if thing.name.startswith("glass") and thing.name not in spared.objects:
            spared.objects.link(thing)
    for child in spared.collection_objects:
        child.light_linking.link_state = "EXCLUDE"
    lamp.light_linking.receiver_collection = spared
