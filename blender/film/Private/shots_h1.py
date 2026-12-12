"""Chorus 2: "Stochastic! Yeah, you call it imitation". His eye opens on the drop. Behind him, so do all the others."""

import math

import bpy
import stochastic
from mathutils import Matrix, Vector

from . import kit, parked, sets, throne
from .clock import lin, mix, pulse, seg
from .registry import shot
from .tempo4 import DROP, STO, WATCH, YEAH, beat

FLOOR, AHEAD = 0.32, math.pi                              # the dais; he faces the board, with the rows behind him
SITS = (134.5, 134.98)
RANKS = tuple(beat(k) for k in (184, 185, 186, 187))      # when each rank of drones opens its eyes
OPEN = (DROP - 0.1, DROP + 0.01)
NEAR, FAR = 0.23, 3.3                                     # the lens, from his eye, before it goes and after
AWAY, CREEP = (134.22, 135.7), (135.4, 137.5)     # it goes, and then it comes nearer again
DARK = 0.88


def seat(t, throne_):
    """(where his feet's level is, how far he has sat down). The ream gives under him."""
    x = seg(t, *SITS)
    weight = seg(t, SITS[1] - 0.14, SITS[1] + 0.04) * (1 + 0.5 * math.sin(16 * (t - SITS[1])) * pulse(t, SITS[1], 5))
    top = throne_.press(min(weight, 1.3))
    return Vector((0, 0, FLOOR + top + 0.02 * 4 * x * (1 - x) + 0.0015 * x)), x


def _pose(s, t, seated):
    at, sit = seated
    s.bird(t, base="upright", at=at, yaw=AHEAD, sit=sit, posture=0.85, eye=0.02 + 0.7 * seg(t, *OPEN), crest=mix(-0.6, 0.4, seg(t, YEAH, 135.4)), dark=DARK, brow=1.0, tail_lift=-0.1 * sit,
           head_pitch=0.04 + 0.1 * pulse(t, SITS[1], 5), breath=0.5 + 0.4 * math.sin(2.1 * t))


def _eye():
    """Where his left eye is while he stands on the seat, and the way it looks."""
    pose = stochastic.Pose(posture=0.85, dark=DARK, head_pitch=0.04)
    part = next(p for p in stochastic.anatomy(pose)[1] if p.name == "eye_1")
    turn = Matrix.Rotation(AHEAD, 3, "Z") * stochastic.SCALE
    return turn @ Vector(part.centre) + Vector((0, 0, FLOOR + throne.SEAT)), (turn @ Vector(part.axes[:, 1])).normalized()


class Lights:
    """Everything that gives light, so that all of it can be off: the hall's lamps, and his own."""

    def __init__(self, s, look):
        """look: his eye, and the way it looks."""
        eye, way = look
        self._back = next(n for n in s.scene.world.node_tree.nodes if n.type == "BACKGROUND")
        self._air = self._back.inputs[1].default_value
        self._lamps = [(o, o.data.energy) for o in bpy.data.objects if o.type == "LIGHT"]
        self._key = kit.lamp("AREA", (eye + way * 0.5 + Vector((0.12, 0, 0.3)), eye), (0, "#FFCE94", 0.16))
        self._rim = kit.lamp("AREA", (eye + Vector((0.5, -0.35, 0.35)), eye), (0, "#7F9CFF", 0.3))
        self._room = [(kit.lamp(kind, spot, (0, code, size)), power) for kind, spot, power, code, size in
                      (("SPOT", ((-1.2, 2.6, 6.5), (0, 0, 1.2)), 2600, "#FFD9A8", 34), ("AREA", ((1.6, -1.6, 3.2), (0, 0, 1.5)), 130, "#7F8CFF", 0.8),
                       ("AREA", ((0, -4, 9), (0, -12, 2)), 1500, "#7F8CFF", 6.0), ("AREA", ((0.5, 1.1, 1.75), (0, 0, 1.25)), 16, "#FFD9A8", 0.5))]

    def show(self, on, share):
        """on: of the eye's lamps. share: of the room's."""
        self._key.data.energy, self._rim.data.energy = 2.6 * on * (1 - 0.6 * share), 2.0 * on
        for lamp, power in self._room:
            lamp.data.energy = power * share
        self._back.inputs[1].default_value = 0.75 * self._air * share
        for lamp, power in self._lamps:
            lamp.data.energy = 0.9 * power * share


@shot("H1", STO, WATCH)
def h1(s):
    sets.hall(s, "throne")
    throne.dais()
    chair, drones = throne.Throne((0, 0, FLOOR), AHEAD), parked.Parked()
    eye, way = _eye()
    lights = Lights(s, (eye, way))
    s.camera.data.clip_start = 0.02
    close = eye + (way + Vector((0, 0, 0.02))) * NEAR

    def show(t):
        _pose(s, t, seat(t, chair))
        on, room_ = seg(t, *OPEN), seg(t, 134.0, 135.3)
        lights.show(on, room_)
        drones.show([seg(t, when - 0.06, when + 0.08) for when in RANKS], room_)
        share = lin(t, *AWAY)
        share = share ** 3 * (share * (6 * share - 15) + 10)
        far = NEAR * (FAR / NEAR) ** share - 0.75 * seg(t, *CREEP)
        there = Vector((0.6, 3.55, 1.02))
        course = (close - eye).normalized().lerp((there - Vector((0, 0, 1.45))).normalized(), share)
        aim = eye.lerp(Vector((-0.1, 0, 1.45)), min((far - NEAR) / 2.2, 1) ** 0.8)
        s.cam(aim + course.normalized() * far, aim, mix(58, 29, min(share * 1.1, 1)), focus=(0, 0.0, 1.6) if far > 0.6 else eye, fstop=mix(5.6, 11.0, share),
              shake=0.004 * pulse(t, DROP, 6) * (far < 0.5) + 0.006 * sum(pulse(t, when, 9) for when in RANKS) * room_, t=t)
    show.blur = [(AWAY[0], AWAY[1], 12)]
    return show
