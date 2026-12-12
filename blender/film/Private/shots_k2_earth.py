"""Chorus 3: "Watch a mimic bring down every nation!". The world is brought down: its meridians stand up and are the cage's bars, and it sets into the pit like a sun. Who is left in there is the professor."""

import math

import bpy
from mathutils import Vector

from . import finish, kit, meridians, people, planet, room, throne
from .arena import plan
from .build import Build
from .clock import lin, mix, path, seg
from .registry import shot
from .shaders import Graph, set_value
from .tempo5 import BRING, K2, K3, NATION, throb

RISE = (BRING - 0.06, BRING + 0.3)                       # the meridians stand up out of the ground
STRAIGHT = (BRING + 0.16, NATION - 0.1)                  # and become bars
SINK = (BRING + 0.22, NATION + 0.02)                      # the world goes down
AWAY = math.radians(-90)                                 # the lens goes back along this, midway between two meridians
# the lens: (from the axis, height, how high it looks at the axis, millimetres)
WAY = ((K2, (1.12, 0.3, 0.26, 24)), (BRING, (1.17, 0.3, 0.26, 24)), (BRING + 0.42, (1.85, 0.4, 0.22, 24)), (NATION, (2.8, 0.58, 0.28, 28)), (K3, (2.9, 0.6, 0.3, 29)))
FACES = 78.0                                             # the longitude that faces the lens
GOLD = "#FFB640"
PIT, SEAT = plan.PIT[1], (0, 0, 0.84 + throne.SEAT)


def lens(t):
    """(where the lens is, what it looks at, its millimetres)."""
    out, high, aim, length = path(t, WAY)
    ahead = Vector((math.cos(AWAY), math.sin(AWAY), 0))
    axis = Vector((*meridians.AXIS, 0))
    return axis + ahead * out + Vector((0, 0, high)), axis + Vector((0, 0, aim)), length


def fallen(t):
    """How far the world has come down, in metres: it lets go, and falls faster and faster."""
    return 2.2 * lin(t, *SINK) ** 1.8


class World:
    """H2's planet, small enough for the cage, every light gold and on the beat."""

    def __init__(self, s):
        earth = planet.Earth(s)
        self._skin, self._share = earth.skin, meridians.GLOBE / planet.RADIUS
        self._parts = [bpy.data.objects[name] for name in ("planet", "planet_air")]
        self._stars = bpy.data.objects["stars"]
        for part in self._parts:
            part.scale = [meridians.GLOBE] * 3
            part.rotation_euler = (0, 0, AWAY - math.radians(FACES))
            part.visible_shadow = False
        self._stars.scale, self._stars.location = [0.0045] * 3, (*meridians.AXIS, 0)
        self._shine()
        self.lamp = kit.lamp("POINT", ((*meridians.AXIS, 0), (0, 0, 0)), (0, GOLD, 0.5))
        moon = kit.lamp("SUN", ((-4, -8, 5), (0, -3.2, 0)), (1.6, "#FFD9A0", 4))
        moon.data.use_shadow = False
        moon.light_linking.receiver_collection = bpy.data.collections.new("world")
        moon.light_linking.receiver_collection.objects.link(self._parts[0])

    def _shine(self):
        graph = Graph(self._skin)
        socket = graph.shader.inputs["Emission Strength"]
        before = socket.links[0].from_socket
        graph.feed(socket, graph.math("MULTIPLY", before, graph.value("shine", 1.0)))
        graph.shader.inputs["Emission Color"].default_value = (*kit.rgb(GOLD), 1)

    def show(self, t):
        down, beat_ = fallen(t), throb(t)
        for part in self._parts:
            part.location = (*meridians.AXIS, meridians.MIDDLE - down)
            part.hide_render = down > 2.19
        self._stars.hide_render = t > BRING + 0.5
        set_value(self._skin, "shine", 0.55 + 1.5 * beat_)
        self.lamp.location = (meridians.AXIS[0] + 0.3, meridians.AXIS[1] - 0.75, meridians.MIDDLE - min(down, 1.0) - 0.15)
        self.lamp.data.energy = (22 + 30 * beat_) * seg(t, BRING - 0.1, BRING + 0.2) * (1 - seg(t, NATION, NATION + 0.35))


class Room:
    """The hall: not there while the world is all there is, and all at once on "nation"."""

    def __init__(self, s):
        self._back = next(n for n in s.scene.world.node_tree.nodes if n.type == "BACKGROUND")
        before = set(bpy.data.objects)
        room.hall(s, "throne")
        self._air = self._back.inputs[1].default_value
        self._lamps = [(o, o.data.energy) for o in set(bpy.data.objects) - before if o.type == "LIGHT"]
        centre = Vector((*meridians.AXIS, 0))
        self._own = [(kit.lamp("SPOT", (centre + Vector(spot), centre + Vector((0, 0, -0.2))), (0, code, size)), power) for spot, power, code, size in
                     (((-1.6, -2.6, 5.5), 900, "#FFD08A", 34), ((2.6, 2.4, 4.6), 700, "#7F8CFF", 40), ((0.7, -2.4, 2.2), 60, "#FFE0B0", 30), ((-1.0, -0.6, 5.0), 500, "#FFD08A", 26))]

    def show(self, share):
        self._back.inputs[1].default_value = 0.6 * self._air * share
        for lamp, power in self._lamps:
            lamp.data.energy = 0.7 * power * share
        for lamp, power in self._own:
            lamp.data.energy = power * share


def pit():
    """The pit, cut in the floor. Stands in for arena's until that is built."""
    bpy.data.objects.remove(bpy.data.objects["floor"])
    (x, y), wood = meridians.AXIS, finish.planks("#6A4A3A")
    shape, ways = Build(), [2 * math.pi * k / 96 for k in range(96)]

    def ring(radius, z):
        return [(x + radius * math.cos(a), y + radius * math.sin(a), z) for a in ways]
    shape.grid([ring(PIT, 0), ring(15, 0)], (wood, False))
    shape.grid([ring(PIT, 0), ring(PIT, meridians.DEEP)], (wood, False))
    shape.grid([ring(0.01, meridians.DEEP), ring(PIT, meridians.DEEP)], (wood, False))
    shape.obj("floor")


def _gild(bars):
    """The bars' own lamps: the world gives no light outside itself."""
    group = bpy.data.collections.new("bars")
    for thing in bars.things:
        group.objects.link(thing)
    for spot, look in (((-3.2, -6.4, 2.4), (130, "#FFD08A", 1.6)), ((3.4, -4.6, 1.6), (60, "#7F8CFF", 1.2)), ((0, -3.9, 2.4), (14, "#FFD08A", 0.6))):
        lamp = kit.lamp("AREA", (spot, (0, -3.2, 0)), look)
        lamp.light_linking.receiver_collection = group


def _act(chief, t):
    """He watches it go down, and when it has gone looks up, at what stands in front of him."""
    up = seg(t, NATION + 0.12, NATION + 0.5)
    chief.look(0, mix(0.5, -0.1, up)).glance(0, mix(-0.6, 0.2, up)).mood(-0.2 * up, -0.2 * up)


@shot("K2", K2, K3)
def k2(s):
    hall = Room(s)
    s.air("#3A3468", 0.0)
    world = World(s)
    s.air("#3A3468", 0.0)
    bars = meridians.Meridians(kit.brass())
    _gild(bars)
    pit()
    throne.dais()
    throne.Throne((0, 0, 0.84), 0)
    chief = people.Person("chief").put((*meridians.AXIS, meridians.DEEP), 0)
    s.camera.data.clip_start, s.camera.data.clip_end = 0.01, 6000

    def show(t):
        world.show(t)
        hall.show(0.3 * seg(t, BRING + 0.35, NATION - 0.1) + 0.7 * seg(t, NATION - 0.06, NATION + 0.06))
        s.bird(t, base="upright", at=SEAT, yaw=0.0, sit=1.0, posture=0.85, eye=0.7, crest=0.4, dark=1.0, brow=1.0, head_pitch=0.25, breath=0.5 + 0.4 * math.sin(2.1 * t))
        bars.show(seg(t, *RISE), seg(t, *STRAIGHT))
        _act(chief, t)
        eye, aim, length = lens(t)
        s.cam(eye, aim, length)
    show.blur = [(BRING, NATION, 8)]
    return show
