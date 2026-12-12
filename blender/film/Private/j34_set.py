"""J3 and J4's set: the arena, or a stand-in with the same numbers while the arena doesn't open. And its light, dimmed as one."""

import bpy
from mathutils import Vector

from . import kit, room, throne
from .arena import plan
from .build import Build

HERE = Vector((0.0, 0.0, plan.HIGH))


class _Spots:
    """Stand-in lamps on a round bar."""

    def __init__(self):
        (x, y, z), radius, side = plan.TRUSS
        Build().arc((0, 360), ((radius - side / 2, radius + side / 2), (z - side / 2, z + side / 2)), kit.mat("#1A1A20", rough=0.4)).obj("truss", (x, y, 0))
        self._made = [self._lamp(k) for k in range(16)]

    def _lamp(self, k):
        (spot, way, size), (pivot, aim) = plan.lens(k), plan.SPOTS[k]
        glow = kit.mat("#FFE8C0", glow=0.01, key=f"lens{k}")
        shape, spot, way = Build(), Vector(spot), Vector(way)
        shape.rod((spot - way * 0.5, spot - way * 0.004), size + 0.02, kit.mat("#14141C", rough=0.4))
        shape.rod((spot - way * 0.003, spot), size, glow).rod((Vector(pivot), Vector(pivot) + Vector((0, 0, 0.62))), 0.03, kit.mat("#14141C", rough=0.4)).obj("spot_head")
        return glow, kit.lamp("SPOT", (spot + way * 0.02, aim), (0, "#FFD8A0", 40))

    def show(self, levels):
        for (glow, lamp), level in zip(self._made, levels):
            kit.glow_level(glow, 30 * level)
            lamp.data.energy = 2600 * level

    def lens(self, k):
        return plan.lens(k)


class _Crowd:
    def act(self, **_):
        return self


class _StandIn:
    def __init__(self, s):
        room.hall(s, "throne")
        shape, low = Build(), 0.0
        for radius, _, high in plan.RINGS:
            shape.arc((0, 360), ((0.001, radius), (low, high)), kit.wood("#4A3326"))
            shape.arc((0, 360), ((radius - 0.02, radius + 0.004), (high - 0.02, high + 0.001)), kit.brass())
            low = high
        shape.obj("ring")
        self.throne, self.spots, self.crowd = throne.Throne(HERE, 0), _Spots(), _Crowd()


def build(s):
    """The arena with its dais up and every hand in the air."""
    try:
        from .arena import Arena
    except ImportError:
        return _StandIn(s)
    try:
        place = Arena(s)
    except TypeError:  # the crowd is still being written
        place = Arena(s, crowd=False)
        return _raised(place)
    place.crowd.act(hands=lambda row, degrees: 1.0)
    return _raised(place)


def _raised(place):
    place.rise(1.0)
    return place


class Gloom:
    """The hall's own light, turned down together so that the lamps of the rig are what one sees by."""

    def __init__(self, s):
        self._back = next(n for n in s.scene.world.node_tree.nodes if n.type == "BACKGROUND").inputs[1]
        self._air = self._back.default_value
        self._lamps = [(o.data, o.data.energy) for o in bpy.data.objects if o.type == "LIGHT" and o.data.type in ("AREA", "SUN") and o.data.energy > 100]

    def show(self, share):
        self._back.default_value = self._air * share
        for lamp, power in self._lamps:
            lamp.energy = power * share


def walls(radius):
    """How high the dais is at a distance from its axis."""
    return max((high for far, _, high in plan.RINGS if radius <= far), default=0.0)
