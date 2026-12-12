"""L1 and L2's hall: the arena after K8, every eye open, the throne dark but for what the shot puts on it."""

from mathutils import Vector

from . import kit, room, throne
from .build import Build

FLOOR = 0.84                             # the throne's, on the raised rings
LEVEL = 0.16                             # of the hall's lamps after K8


def _rings():
    """The dais as the arena leaves it, until the arena is there."""
    shape = Build()
    for k in range(6):
        shape.arc((0, 360), ((0.001, 1.7 - 0.17 * k), (0.0, 0.14 * (k + 1))), kit.wood("#3A2A24"))
        shape.arc((0, 360), ((1.67 - 0.17 * k, 1.715 - 0.17 * k), (0.14 * k + 0.105, 0.14 * k + 0.143)), kit.brass())
    return shape.obj("dais")


def build(s):
    """Returns the throne, its ream pressed as he sits on it."""
    try:
        from . import arena
        chair = arena.Arena(s, crowd=True, rise=1.0).throne
    except (ImportError, AttributeError):
        room.hall(s, "throne")
        _rings()
        chair = throne.Throne((0, 0, FLOOR), 0.0)
    dim()
    return chair


def dim(share=LEVEL):
    """Turns every lamp there is down: the night after the last word."""
    import bpy
    for thing in bpy.data.objects:
        if thing.type == "LIGHT":
            thing.data.energy *= share


def seat(chair):
    """Where his root is when he sits."""
    return Vector((0, 0, FLOOR + chair.press(1.0) + 0.0015))
