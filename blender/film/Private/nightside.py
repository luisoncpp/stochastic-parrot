"""F3's Earth at night: town lights strung along coasts and roads, which go out block by block until one is left."""

import math
import random

from mathutils import Vector

from . import kit
from .build import Build
from .shaders import Graph, set_value

RADIUS, CENTRE = 60.0, Vector((8, 88, -42))
BLOCK = 0.1            # a grid block, in planet radii
REACH = 0.95           # blocks at least this far from the last light go first
TURN = CENTRE.to_track_quat("Y", "Z")


def local(spot):
    """A world point in the globe's own units (radius 1, -Y toward the craft)."""
    return TURN.inverted() @ (Vector(spot) - CENTRE) / RADIUS


def hit(eye, way):
    """Where a ray first meets the globe, in world space."""
    way, back = Vector(way).normalized(), Vector(eye) - CENTRE
    b = back.dot(way)
    return Vector(eye) + way * (-b - math.sqrt(b * b - back.length_squared + RADIUS ** 2))


def _fade(graph, value, span):
    """1 at 0, 0 from `span` on."""
    return graph.math("MAXIMUM", graph.math("SUBTRACT", 1.0, graph.math("DIVIDE", value, span)), 0.0)


def _over(graph, value, look):
    """How far a value is over a threshold, scaled. look: (threshold, gain)."""
    return graph.math("MAXIMUM", graph.math("MULTIPLY", graph.math("SUBTRACT", value, look[0]), look[1]), 0.0)


def _edge(graph, spot, look):
    """1 on the lines between Voronoi cells. look: (scale, width)."""
    node = graph.node("ShaderNodeTexVoronoi", Vector=spot, Scale=look[0])
    node.feature = "DISTANCE_TO_EDGE"
    return _fade(graph, node.outputs["Distance"], look[1])


def _blocks(graph, spot, last):
    """1 where the block still has power. 'dark' goes from 0 (all lit) to 1 (none)."""
    x, _, z = graph.split(spot)
    cell = [graph.math("FLOOR", graph.math("DIVIDE", axis, BLOCK)) for axis in (x, z)]
    luck = graph.dice(graph.join(*cell, 3.0))
    off = [graph.math("SUBTRACT", graph.math("MULTIPLY", graph.math("ADD", c, 0.5), BLOCK), p) for c, p in zip(cell, (last[0], last[2]))]
    far = graph.math("SQRT", graph.math("ADD", *(graph.math("MULTIPLY", p, p) for p in off)))
    share = graph.math("MINIMUM", graph.math("DIVIDE", far, REACH), 1.0)
    rank = graph.math("SUBTRACT", 1.0, graph.math("ADD", share, graph.math("MULTIPLY", luck, 0.16)))
    level = graph.math("SUBTRACT", graph.math("MULTIPLY", graph.value("dark", 0.0), 1.22), 0.2)
    return graph.math("GREATER_THAN", rank, level)


def _bent(graph, spot, look):
    """The spot, pushed about by noise: what is drawn on it wanders. look: (scale, how far)."""
    node = graph.node("ShaderNodeTexNoise", Vector=spot, Scale=look[0], Detail=4.0)
    moved = graph.tree.nodes.new("ShaderNodeVectorMath")
    moved.operation = "MULTIPLY_ADD"
    graph.feed(moved.inputs[0], node.outputs["Color"])
    moved.inputs[1].default_value = (look[1],) * 3
    graph.feed(moved.inputs[2], spot)
    return moved.outputs[0]


def _points(graph, spot, look):
    """Single lights, no two of the same strength, lit where `crowd` is above their luck. look: (scale, size, crowd)."""
    node = graph.node("ShaderNodeTexVoronoi", Vector=spot, Scale=look[0])
    luck = graph.dice(node.outputs["Color"])
    there = graph.math("GREATER_THAN", look[2], luck)
    glow = graph.math("ADD", 0.3, graph.math("MULTIPLY", graph.math("POWER", graph.math("FRACT", graph.math("MULTIPLY", luck, 91.0)), 4.0), 1.4))
    return graph.math("MULTIPLY", graph.math("MULTIPLY", _fade(graph, node.outputs["Distance"], look[1]), there), glow)


def _towns(graph, spot, height):
    """How brightly each place is lit: ragged clusters of points, thickest along the coast, with thin strands between them."""
    land = graph.math("GREATER_THAN", height, 0.5)
    coast = _fade(graph, graph.math("SUBTRACT", height, 0.5), 0.02)
    region = _over(graph, graph.noise(spot, 9.0, 3.0), (0.45, 3.0))
    ragged = _over(graph, graph.noise(_bent(graph, spot, (20.0, 0.06)), 34.0, 6.0), (0.5, 4.5))
    shore = graph.math("MULTIPLY", coast, _over(graph, graph.noise(spot, 24.0, 5.0), (0.42, 4.0)))
    crowd = graph.math("ADD", graph.math("MULTIPLY", region, ragged), graph.math("MULTIPLY", shore, 0.6))
    fine = _points(graph, spot, (330.0, 0.42, crowd))
    bright = graph.math("MULTIPLY", _points(graph, spot, (150.0, 0.2, graph.math("MULTIPLY", crowd, 0.4))), 1.6)
    strand = _edge(graph, _bent(graph, spot, (16.0, 0.07)), (15.0, 0.009))
    strand = graph.math("MULTIPLY", strand, _over(graph, graph.noise(spot, 420.0, 2.0), (0.46, 5.0)))
    strand = graph.math("MULTIPLY", strand, graph.math("MULTIPLY", graph.math("MINIMUM", region, 1.0), 0.13))
    glow = graph.math("MULTIPLY", graph.math("MINIMUM", crowd, 1.0), 0.035)
    return graph.math("MULTIPLY", land, graph.math("ADD", graph.math("ADD", fine, bright), graph.math("ADD", strand, glow)))


def _last(graph, spot, last):
    """The one light nobody switched off: a point with a small halo, out of the dark blocks' reach."""
    node = graph.tree.nodes.new("ShaderNodeVectorMath")
    node.operation = "DISTANCE"
    graph.feed(node.inputs[0], spot)
    node.inputs[1].default_value = last
    away = node.outputs["Value"]
    core = graph.math("MULTIPLY", graph.math("LESS_THAN", away, 0.005), 30.0)
    halo = graph.math("MULTIPLY", graph.math("POWER", _fade(graph, away, 0.022), 3.0), 1.2)
    halo = graph.math("MULTIPLY", halo, graph.tree.nodes["dark"].outputs[0])  # it only stands out as the rest goes
    return graph.math("ADD", core, halo)


def _ground(graph, spot, height):
    """Sea, land and cloud, as moonlight shows them."""
    cloud = _over(graph, graph.noise(spot, 5.5, 8.0), (0.54, 2.0))
    land = graph.math("MULTIPLY", graph.math("GREATER_THAN", height, 0.5), 0.3)
    mix = graph.node("ShaderNodeMix")
    mix.data_type = "RGBA"
    graph.feed(mix.inputs[0], graph.math("MINIMUM", graph.math("ADD", land, cloud), 1.0))
    mix.inputs[6].default_value, mix.inputs[7].default_value = (0.012, 0.03, 0.11, 1), (0.16, 0.19, 0.27, 1)
    graph.feed(graph.shader.inputs["Base Color"], mix.outputs[2])


def _surface(last):
    material = kit.mat("#0A1230", rough=0.75, key="nightside")
    graph = Graph(material)
    spot = graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    height = graph.noise(spot, 2.6, 9.0)
    _ground(graph, spot, height)
    lit = graph.math("MULTIPLY", graph.math("MULTIPLY", _towns(graph, spot, height), 21.0), _blocks(graph, spot, last))
    graph.feed(graph.shader.inputs["Emission Strength"], graph.math("ADD", lit, _last(graph, spot, last)))
    graph.shader.inputs["Emission Color"].default_value = (*kit.rgb("#FFB866"), 1)
    return material


def _air():
    """The limb: brightest on the planet's edge, gone at the shell's own edge, thin over the disc."""
    material = kit.mat("#4F86FF", glow=0.7, alpha=0.5, key="night air")
    graph = Graph(material)
    place = graph.tree.nodes.new("ShaderNodeNewGeometry")
    node = graph.tree.nodes.new("ShaderNodeVectorMath")
    node.operation = "DOT_PRODUCT"
    graph.feed(node.inputs[0], place.outputs["Normal"])
    graph.feed(node.inputs[1], place.outputs["Incoming"])
    facing = graph.math("MAXIMUM", node.outputs["Value"], 0.0)
    rise = graph.math("POWER", graph.math("MINIMUM", graph.math("DIVIDE", facing, 0.23), 1.0), 2.2)
    inner = graph.math("MAXIMUM", graph.math("SUBTRACT", facing, 0.23), 0.0)
    sink = graph.math("POWER", _fade(graph, inner, 0.6), 4.0)
    glow = graph.math("MULTIPLY", graph.math("MULTIPLY", rise, sink), 0.85)
    graph.feed(graph.shader.inputs["Alpha"], glow)
    material.use_backface_culling = True
    return material


def _stars():
    dice, shape = random.Random(2), Build()
    looks = [kit.mat(code, glow=level) for code, level in (("#C8D0FF", 2.5), ("#FFE6C8", 1.6), ("#A8B8FF", 0.9))]
    for _ in range(1500):
        way = Vector((dice.gauss(0, 1), dice.gauss(0, 1), dice.gauss(0, 1))).normalized() * 1400
        size = dice.uniform(0.7, 2.2) ** 1.3
        shape.box(tuple(way), (size,) * 3, dice.choice(looks))
    shape.obj("stars").visible_shadow = False  # a star is a box 1.4 km away: its shadow fell on the planet as a black diamond


def earth(s, last):
    """last: the world point where one light stays. Returns (globe, dim): dim(0) is all lit, dim(1) leaves that light only."""
    s.air("#060A1C", 1.0)
    skin = _surface(tuple(local(last)))
    globe = Build().ball((0, 0, 0), (1, 1, 1), skin, sides=256).obj("earth")
    rim = Build().ball((0, 0, 0), (1.025,) * 3, _air(), sides=192).obj("air_shell")
    for thing in (globe, rim):
        thing.rotation_mode = "QUATERNION"
        thing.location, thing.rotation_quaternion, thing.scale = CENTRE, TURN, [RADIUS] * 3
    _stars()

    def dim(x):
        set_value(skin, "dark", x)
    return globe, dim
