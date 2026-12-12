"""The hall's floor is a stage: a disc that turns, and in it a round lift. Public interface: Revolve, Turning, and where things are.

On the disc's own axes the throne is at the origin and the lift in front of it, at y = AHEAD. Before the flip the hall and the disc agree.
After it the disc is turned half way round in the hall: Revolve(docked=True) puts the pit toward the rows, at y = -AHEAD.
"""

import math

import bpy

from .. import kit
from .Private import floor

__all__ = ["AHEAD", "DEEP", "PIT", "RADIUS", "Revolve", "Turning"]

RADIUS, AHEAD, PIT, DEEP = floor.RADIUS, floor.AHEAD, floor.PIT, floor.DEEP


class Revolve:
    """Takes the place of the hall's floor."""

    def __init__(self, wood, docked=False):
        for thing in [o for o in bpy.data.objects if o.name == "floor"]:
            bpy.data.objects.remove(thing)
        self.round = floor.surround(wood)
        self.root = kit.add(None)
        self.root.name = "revolve"
        parts, self.lift = floor.disc(wood), floor.lift(wood)
        for part in (*parts, self.lift):
            part.parent = self.root
        self.root.rotation_euler.z = math.pi if docked else 0.0

    def sink(self, share):
        """share: 1 is the bottom of the pit. Returns how high the lift's floor is."""
        self.lift.location.z = -DEEP * share
        return -DEEP * share


class Turning:
    """Everything that isn't on the disc, so that it can be turned round it."""

    def __init__(self, things):
        self.root = kit.add(None)
        self.root.name = "hall_turning"
        for thing in things:
            if thing.parent is None and thing is not self.root:
                thing.parent = self.root

    def turn(self, angle):
        self.root.rotation_euler.z = angle
