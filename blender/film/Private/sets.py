"""The shared sets: the hall, the night city, the planet. One function per set."""

import math
import random

from . import kit, props, room, shaders
from .build import Build
from .stage import polar  # noqa: F401  shots_j takes it from here



def hall(s, state="day", written=False):
    """The amphitheatre. Returns the bowl."""
    return room.hall(s, state, written)[0]


def spots(watts=1400, code="#FFD08A"):
    """The throne room's warm spot and its cold rim."""
    kit.lamp("SPOT", ((-1.6, -3.0, 8.0), (0, 0.2, 1.1)), (watts * 2.6, code, 40))
    kit.lamp("AREA", ((2.8, 2.8, 4.5), (0, 0, 1.6)), (watts * 0.3, "#7F86FF", 1.4))
    kit.lamp("AREA", ((2.4, -4.5, 2.4), (0, 0, 1.4)), (watts * 0.12, "#FFDCB0", 1.2))


def city(s, seed=3, layout=(7, 34.0)):
    """Towers round the origin, which is left clear. layout: (blocks each way, spacing). Returns the window material."""
    (count, pitch), dice, glass = layout, random.Random(seed), shaders.windows()
    s.air("#1C2460", 0.9)
    shape = Build()
    for i in range(-count, count + 1):
        for j in range(-count, count + 1):
            if i == 0 and j == 0:
                continue
            for k in range(2):
                w, d = dice.uniform(9, 14), dice.uniform(9, 22)
                h = dice.uniform(18, 60) * (1.5 if dice.random() > 0.8 else 1)
                x, y = i * pitch + (k - 0.5) * 13 + dice.uniform(-1, 1), j * pitch + dice.uniform(-3, 3)
                shape.box((x, y, h / 2), (w, d, h), glass)
                shape.box((x, y, h + 1.5), (w * 0.5, d * 0.5, 3), kit.mat("#0C0F22"))
    shape.obj("city")
    Build().disc((0, 0, 0), 900, kit.mat("#0B0D1C", rough=0.18)).obj("street")
    kit.lamp("SUN", ((30, 40, 80), (0, 0, 0)), (0.5, "#8C94FF", 6))
    return glass


def billboard(at, yaw, size):
    """A lit panel with a ring and his silhouette on it. Returns (root, ring, silhouette, screen material)."""
    panel = kit.mat("#E08A5A", glow=0.9, key=str(at))
    dark = kit.mat("#14102A", rough=0.9)
    root = kit.add(None, at)
    root.rotation_euler = (0, 0, yaw)
    shape = Build().box((0, 0.1, 0), (size * 1.6, 0.1, size), panel)
    shape.box((0, 0.25, 0), (size * 1.66, 0.15, size * 1.06), kit.mat("#0A0A14"))
    board = shape.obj("billboard")
    circle, shadow = props.ring(size * 0.3, dark), props.silhouette(size * 0.36, dark)
    for thing in (board, circle, shadow):
        thing.parent = root
    circle.location, shadow.location = (0, -0.02, 0), (0, -0.02, 0)
    return root, circle, shadow, panel


def morph(board, opened):
    """The ring narrows to a slit, then the slit opens as his silhouette. opened 0..1."""
    _, circle, shadow, _ = board
    circle.hide_render, shadow.hide_render = opened > 0.55, opened <= 0.55
    circle.scale = (max(1 - opened * 1.7, 0.1), 1, 1 + opened * 0.4)
    shadow.scale = (max((opened - 0.5) * 2, 0.05), 1, 1)


def planet(s, radius, gold=False):
    """Returns (the globe, its material). Its wing mask is drawn facing -Y."""
    s.air("#02030A", 1.0)
    skin = shaders.planet(gold)
    globe = Build().ball((0, 0, 0), (1, 1, 1), skin, sides=160).obj("planet")
    limb = Build().ball((0, 0, 0), (1.02, 1.02, 1.02), shaders.air_glow(), sides=96).obj("limb")
    limb.parent = globe
    globe.scale = [radius] * 3
    dice, shape, star = random.Random(2), Build(), kit.mat("#C8D0FF", glow=1.5)
    for _ in range(260):
        a, z = dice.uniform(0, 6.28), dice.uniform(-1, 1)
        r, size = math.sqrt(1 - z * z) * radius * 24, radius * dice.uniform(0.01, 0.028)
        shape.box((r * math.cos(a), r * math.sin(a), z * radius * 24), (size, size, size), star)
    shape.obj("stars")
    kit.lamp("SUN", ((-40, 30, 22), (0, 0, 0)), (1.2, "#8FA8FF", 1))
    return globe, skin
