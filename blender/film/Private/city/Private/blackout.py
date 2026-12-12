"""When the dark gets to each place of the city, and the two eyes the windows can draw.

The dark's shape is a picture over the streets: each pixel holds when the dark gets there, so any blackout is one picture and one clock.
"""

import math

import bpy
import numpy as np

LOW, SPAN, CELL = (-720.0, 0.0), (1440.0, 1080.0), 3.0   # metres: the picture's corner, its size, a pixel
NEVER = 1.5                                              # what it holds where the wings don't reach. By 1.7 everything is out
PRIMARIES = 7                                            # feathers of a hand, wide enough for a block of the city
WRIST, ELBOW, SHOULDER = (250.0, 640.0), (120.0, 520.0), (30.0, 590.0)
GAZE = (0.0, -9.8, 89.2)                                 # where one must stand for the eyes to be eyes, in the city's space
EYES, WIDE, TALL = (0.41, -0.17), 0.3, 0.21             # an eye's middle and half sizes, as slopes from there


def _feathers():
    """(root, tip, half width) of one wing, its side the positive x. The way a raised wing is seen from behind."""
    found = []
    for k in range(PRIMARIES):
        share = k / (PRIMARIES - 1)
        a, long = math.radians(60 - 112 * share), 430 - 80 * share
        root = (WRIST[0] - 40 * share, WRIST[1] - 25 * share)
        found.append((root, (root[0] + long * math.cos(a), root[1] + long * math.sin(a) * 0.95), 29))
    for k in range(6):
        share = k / 5
        root = tuple(w + (s - w) * share for w, s in zip((ELBOW[0] + 70, ELBOW[1] + 60), (SHOULDER[0] + 10, SHOULDER[1] - 30)))
        a = math.radians(-64 - 18 * share)
        found.append((root, (root[0] + 330 * math.cos(a), root[1] + (330 - 60 * share) * math.sin(a)), 30))
    return found


def _capsule(place, ends, half):
    """(distance outside a tapering bar, share along it)."""
    (x, y), (a, b) = place, ends
    dx, dy = b[0] - a[0], b[1] - a[1]
    along = np.clip(((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy), 0, 1)
    thick = half * (0.75 + 0.5 * np.sin(math.pi * np.minimum(along * 0.9 + 0.1, 1.0)))
    return np.hypot(x - a[0] - dx * along, y - a[1] - dy * along) - thick, along


def _arrivals():
    """The dark runs up the avenue as his body, then each wing opens feather by feather, leading edge last."""
    wide, tall = int(SPAN[0] / CELL), int(SPAN[1] / CELL)
    x = np.abs(LOW[0] + (np.arange(wide) + 0.5) * CELL)[None, :].repeat(tall, 0)
    y = (LOW[1] + (np.arange(tall) + 0.5) * CELL)[:, None].repeat(wide, 1)
    when = np.full((tall, wide), NEVER)

    def cover(ends, half, times):
        far, along = _capsule((x, y), ends, half)
        when[:] = np.where(far < 0, np.minimum(when, times[0] + (times[1] - times[0]) * along), when)
    cover(((0, 0), (0, 640)), 42, (0.02, 0.4))
    cover(((0, 400), (0, 560)), 95, (0.25, 0.4))
    cover(((0, 735), (0, 765)), 80, (0.4, 0.46))
    for tip in ((0, 960), (95, 920)):
        cover(((0, 790), tip), 22, (0.46, 0.56))
    cover((SHOULDER, ELBOW), 75, (0.4, 0.46))
    cover((ELBOW, WRIST), 85, (0.46, 0.56))
    for k, (root, tip, half) in enumerate(_feathers()):
        start = 0.52 + 0.016 * (PRIMARIES - k) if k < PRIMARIES else 0.4 + 0.02 * (PRIMARIES + 6 - k)
        cover((root, tip), half, (start, start + 0.36))
    return when


def picture():
    """The picture, made once per file."""
    made = bpy.data.images.get("city_dark")
    if made is None:
        when = _arrivals()
        made = bpy.data.images.new("city_dark", when.shape[1], when.shape[0], float_buffer=True, is_data=True)
        pixels = np.ones((*when.shape, 4), dtype=np.float32)
        pixels[..., :3] = when[..., None]
        made.pixels.foreach_set(pixels.ravel())
        made.update()
    return made


def lit(graph, x, y):
    """1 where the city still has light, 0 where the dark has come. 'dark' is the clock, 0 to 1.7."""
    u = graph.math("DIVIDE", graph.math("SUBTRACT", x, LOW[0]), SPAN[0])
    v = graph.math("DIVIDE", graph.math("SUBTRACT", y, LOW[1]), SPAN[1])
    node = graph.node("ShaderNodeTexImage", Vector=graph.join(u, v))
    node.image, node.extension, node.interpolation = picture(), "EXTEND", "Linear"
    left = graph.math("MULTIPLY", graph.math("SUBTRACT", node.outputs[0], graph.value("dark", 0.0)), 30.0)
    return graph.math("MINIMUM", graph.math("MAXIMUM", left, 0.0), 1.0)


def spot_of(graph):
    """The point being shaded, in the city's space."""
    return graph.split(graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"])


def eyes(graph, spot):
    """1 inside the two eyes as seen from GAZE. 'gaze' is how far they have opened, 0 to 1."""
    ahead = graph.math("MAXIMUM", graph.math("SUBTRACT", spot[1], GAZE[1]), 1.0)
    across = graph.math("ABSOLUTE", graph.math("DIVIDE", graph.math("SUBTRACT", spot[0], GAZE[0]), ahead))
    up = graph.math("DIVIDE", graph.math("SUBTRACT", spot[2], GAZE[2]), ahead)
    u = graph.math("DIVIDE", graph.math("SUBTRACT", across, EYES[0]), WIDE)
    v = graph.math("DIVIDE", graph.math("SUBTRACT", up, EYES[1]), TALL)
    gap = graph.math("MAXIMUM", graph.value("gaze", 0.0), 0.0001)
    reach = graph.math("ADD", graph.math("POWER", graph.math("ABSOLUTE", u), 1.5), graph.math("POWER", graph.math("ABSOLUTE", graph.math("DIVIDE", v, gap)), 1.8))
    under_brow = graph.math("LESS_THAN", v, graph.math("ADD", 0.36, graph.math("MULTIPLY", u, 0.6)))
    pupil = graph.math("LESS_THAN", graph.math("ABSOLUTE", u), graph.math("MULTIPLY", 0.17, graph.math("SUBTRACT", 1.0, graph.math("ABSOLUTE", v))))
    white = graph.math("MULTIPLY", graph.math("LESS_THAN", reach, 1.0), under_brow)
    return graph.math("MULTIPLY", white, graph.math("SUBTRACT", 1.0, pupil))


def clocked():
    """Every material of this file that has the dark's clock."""
    return [m for m in bpy.data.materials if m.node_tree and m.node_tree.nodes.get("dark")]
