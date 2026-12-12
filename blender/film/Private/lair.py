"""The bridge's set: H1's hall and throne, the floor that turns, the door. Everybody in it is placed on the disc's own axes."""

import math

import bpy
import stochastic
from mathutils import Vector

from . import kit, parked, revolve, room, throne
from .clock import seg
from .entrance import Entrance
from .tempo_bridge import BURSTS

FLOOR, YAW = 0.32, math.pi                         # the dais, the way he faces (toward the Chief)
SEAT = FLOOR + throne.SEAT - 0.26 * throne.CUSHION  # what he sits on
KING = {"base": "upright", "posture": 0.85, "dark": 0.97, "brow": 1.0, "crest": 0.35, "eye": 0.7, "sit": 1.0, "tail_lift": -0.1, "head_pitch": 0.04}


def swung(t):
    """How far the door is open: it hits the wall on the downbeat and comes back a little."""
    late = max(t - BURSTS, 0.0)
    hit = min(max((t - BURSTS + 0.2) / 0.2, 0.0), 1.0) ** 2
    return hit - 0.16 * math.exp(-2.2 * late) * abs(math.sin(5.0 * late)) if late else hit


class Lair:
    def __init__(self, s, docked=False, door=True):
        """docked: after the flip, in the hall's axes: he faces the rows. door: False leaves the hall's wall as it was."""
        self.s, self.docked = s, docked
        room.hall(s, "throne", written=("scribble", "box"))
        self._dim()
        _, _, _, _, _, _, _, wood, wall = room.HALL["throne"]
        self.drones = parked.Parked()
        self.door = Entrance(wall, wood) if door else None
        bpy.context.view_layer.update()
        self.hall = revolve.Turning([o for o in bpy.data.objects if o is not s.camera])
        self.floor = revolve.Revolve(wood, docked)
        self.floor.round.parent = self.hall.root
        throne.dais()
        self.throne = throne.Throne((0, 0, FLOOR), 0.0 if docked else YAW)
        self.throne.press(1.0)
        self.lamps()

    def _dim(self):
        """The hall's own lamps at half: what he sits in is darker than what he was crowned king of."""
        for thing in [o for o in bpy.data.objects if o.type == "LIGHT"]:
            thing.data.energy *= 0.5
        shutters = next(m for m in bpy.data.materials if "outside" in m.name)
        kit.glow_level(shutters, 0.12)
        back = next(n for n in self.s.scene.world.node_tree.nodes if n.type == "BACKGROUND")
        back.inputs[1].default_value *= 0.6

    def lamps(self):
        """On the disc: the throne's warm spot from over his head, and a cold rim."""
        way = -1 if self.docked else 1
        self.key = kit.lamp("SPOT", ((-0.9 * way, 1.9 * way, 6.5), (0, 0, 1.3)), (1500, "#FFD9A8", 26))
        self.rim = kit.lamp("AREA", ((1.7 * way, -1.5 * way, 3.0), (0, 0, 1.5)), (110, "#7F8CFF", 0.8))

    def eyes(self, tilt=0.0, wide=0.5):
        """Every drone's slit eye, open by wide and tipped as his head is by tilt."""
        self.drones.show([wide] * parked.RANKS, 1.0)
        for _, eye in self.drones.eyes:
            eye.rotation_euler.y = tilt

    def king(self, t, **how):
        """Him on his throne."""
        yaw = 0.0 if self.docked else YAW
        pose = KING | {"at": (0, 0, SEAT + 0.0015), "yaw": yaw, "breath": 0.5 + 0.4 * math.sin(2.1 * t)} | how
        return self.s.bird(t, **pose)

    def open_door(self, t):
        self.door.show(swung(t), 1.0)


def head_at(pose, yaw=YAW):
    """Where his head's middle is for a pose on the throne, in the world."""
    fields = {k: v for k, v in KING.items() if k != "base"} | pose
    part = next(p for p in stochastic.anatomy(stochastic.Pose(**fields))[1] if p.name == "skull")
    spot = Vector(part.centre) * stochastic.SCALE
    return Vector((spot.x * math.cos(yaw) - spot.y * math.sin(yaw), spot.x * math.sin(yaw) + spot.y * math.cos(yaw), spot.z + SEAT))


def stumble(t, when):
    """A small loss of balance that dies out: -1 to 1."""
    late = max(t - when, 0.0)
    return math.exp(-3.5 * late) * math.sin(11 * late) * seg(t, when, when + 0.08)


def fill(set_):
    """Two lamps for a two-shot at the throne: the Chief's face and the bird's side turned to the lens."""
    kit.lamp("AREA", ((1.5, 1.7, 2.4), (0, 0.3, 1.6)), (34, "#FFD9A8", 0.7))
    kit.lamp("AREA", ((-1.4, 1.3, 2.6), (0, 0.2, 1.6)), (40, "#7F8CFF", 0.6))
