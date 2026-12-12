"""The medal where C1 left it: the disc rolled out of the frame, spun down and lies; the ribbon is where it fell. Both dusty since."""

import math
import random

import stochastic
from mathutils import Matrix, Vector

from . import kit, pictures, prize
from .build import Build
from .shots_b4 import PERCH
from .shots_c import SNIP

SPOT, TURN = Vector((3.86, 3.94, 0.0)), 2.45   # where C1's curve takes it, past C1's lens; the way its 1 reads
DUST = "#B9A88C"


def _dusty(code, name, finish):
    """A surface with a grey film on what faces up, thinner in patches."""
    material = kit.mat(code, key=name, **finish)
    from .shaders import Graph
    graph = Graph(material)
    spot = graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    up = graph.split(graph.tree.nodes.new("ShaderNodeNewGeometry").outputs["Normal"])[2]
    film = graph.math("MULTIPLY", graph.noise(spot, 34.0, 5.0), graph.noise(spot, 420.0, 3.0))
    lies = graph.math("MULTIPLY", graph.math("GREATER_THAN", up, 0.55), graph.math("MULTIPLY", film, 1.3))
    colour = pictures._blend(graph, lies, ((*kit.rgb(code), 1), (*kit.rgb(DUST), 1)))
    graph.tree.links.new(colour, graph.shader.inputs["Base Color"])
    rough = graph.math("ADD", finish["rough"], graph.math("MULTIPLY", lies, 0.75))
    graph.tree.links.new(rough, graph.shader.inputs["Roughness"])
    metal = graph.math("MULTIPLY", finish.get("metal", 0.0), graph.math("SUBTRACT", 1.0, lies))
    graph.tree.links.new(metal, graph.shader.inputs["Metallic"])
    return material


def ribbon():
    pose = stochastic.Pose(**vars(stochastic.POSES["meek"]) | {"wear": ("medal",), "breath": 0.5})
    root = Matrix.Translation(Vector(PERCH)) @ Matrix.Scale(stochastic.SCALE, 4)
    strip = prize.Ribbon(pose, root, (SNIP, 0.0, Vector((0.12, -1, 0)).normalized()))
    strip.build(_dusty("#2F3C7A", "old_ribbon", {"rough": 0.8}))
    strip.show(SNIP + 30)
    return strip.thing


def disc():
    """Flat on the boards, the 1 up, its ring folded under it, so it lies a little tipped."""
    thing = prize.disc(_dusty("#E2A93A", "old_gold", {"rough": 0.2, "metal": 1.0}))
    ring = (prize.THICK + 0.0023 - 0.0027) / (1.66 * prize.RADIUS)
    turn = Matrix.Rotation(TURN, 3, "Z") @ Matrix.Rotation(math.pi / 2 - ring, 3, "X")
    thing.rotation_euler = turn.to_euler()
    thing.location = SPOT - Vector((0, 0, min((turn @ v.co).z for v in thing.data.vertices)))
    return thing


def dust():
    """Grains and lint on the boards round it."""
    dice, shape, grey = random.Random(12), Build(), kit.mat("#A8977C", rough=1.0)
    for _ in range(420):
        far, a = 0.5 * dice.random() ** 0.7, dice.uniform(0, 2 * math.pi)
        size = dice.uniform(0.0002, 0.0007)
        shape.ball((SPOT.x + far * math.cos(a), SPOT.y + far * math.sin(a), size * 0.7), (size, size, size * 0.8), grey, sides=6)
    return shape.obj("floor_dust")
