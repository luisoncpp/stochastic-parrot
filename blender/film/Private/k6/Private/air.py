"""Dawn: the sky, and the air between the lens and the paper, which is the sky's own colour at the horizon. That is why no edge of the ground shows."""

import math

import bpy

from ... import finish, kit
from ...shaders import Graph

SUN = (0.0, math.cos(math.radians(8.8)), math.sin(math.radians(8.8)))   # where its disc is: dead ahead
HORIZON, ZENITH, GLOW, CORE = "#A88BA8", "#1B2358", "#FF9A62", "#FFE0A0"
DEPTH = 1150.0


def _scaled(graph, what, factor):
    """A vector or a fixed one, times a number."""
    node = graph.tree.nodes.new("ShaderNodeVectorMath")
    node.operation = "SCALE"
    graph.feed(node.inputs[0], what)
    graph.feed(next(i for i in node.inputs if i.identifier == "Scale"), factor)
    return node.outputs[0]


def _sum(graph, a, b):
    node = graph.tree.nodes.new("ShaderNodeVectorMath")
    node.operation = "ADD"
    graph.feed(node.inputs[0], a)
    graph.feed(node.inputs[1], b)
    return node.outputs[0]


def _colour(graph, terms):
    """The weighted sum of colours. terms: (code, factor)."""
    total = None
    for code, factor in terms:
        part = _scaled(graph, kit.rgb(code), factor)
        total = _sum(graph, total, part) if total else part
    return total


def _toward(graph, way):
    node = graph.node("ShaderNodeVectorMath")
    node.operation = "DOT_PRODUCT"
    graph.feed(node.inputs[0], way)
    node.inputs[1].default_value = SUN
    return graph.math("MAXIMUM", node.outputs["Value"], 0.0)


def _sky(graph, way, high):
    """The colour of the air in a direction. high: the direction's height, 0 at the horizon."""
    up = graph.math("POWER", high, 0.55)
    down = graph.math("SUBTRACT", 1.0, up)
    near = _toward(graph, way)
    wide, tight = graph.math("POWER", near, 7.0), graph.math("POWER", near, 90.0)
    return _colour(graph, ((HORIZON, graph.math("MULTIPLY", down, 0.55)), (ZENITH, up), (GLOW, graph.math("MULTIPLY", wide, 0.55)), (CORE, graph.math("MULTIPLY", tight, 0.7)))), near


def sky(world):
    """Fills the world: the gradient, the glow and the sun's disc."""
    graph = Graph.__new__(Graph)
    graph.tree = world.node_tree
    background = next(n for n in graph.tree.nodes if n.type == "BACKGROUND")
    way = graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Generated"]
    colour, near = _sky(graph, way, graph.math("MAXIMUM", graph.split(way)[2], 0.0))
    disc = graph.node("ShaderNodeMapRange", Value=near, **{"From Min": math.cos(math.radians(2.5)), "From Max": math.cos(math.radians(2.35))})
    disc = _colour(graph, ((CORE, graph.math("MULTIPLY", disc.outputs[0], 9.0)),))
    graph.feed(background.inputs[0], _sum(graph, colour, disc))
    background.inputs[1].default_value = 1.0
    world.sun_threshold = 0.0


def hazed(material, graph):
    """Puts the air in front of a material."""
    tree = graph.tree
    end = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
    incoming = tree.nodes.new("ShaderNodeNewGeometry").outputs["Incoming"]
    colour, _ = _sky(graph, _scaled(graph, incoming, -1.0), 0.0)
    far = tree.nodes.new("ShaderNodeCameraData").outputs["View Distance"]
    left = graph.math("EXPONENT", graph.math("MULTIPLY", -1.0, graph.math("POWER", graph.math("DIVIDE", far, DEPTH), 1.5)))
    glow, blend = graph.node("ShaderNodeEmission", Color=colour), tree.nodes.new("ShaderNodeMixShader")
    graph.feed(blend.inputs[0], graph.math("SUBTRACT", 1.0, left))
    tree.links.new(graph.shader.outputs[0], blend.inputs[1])
    tree.links.new(glow.outputs[0], blend.inputs[2])
    tree.links.new(blend.outputs[0], end.inputs["Surface"])
    return material


def paper():
    """Paper by the ton: each box its own tone (a mesh attribute); seen from near, the edges of its sheets."""
    material, graph = finish.new("#FFFFFF", "k6_paper", rough=0.9)
    if not graph:
        return material
    tone = graph.tree.nodes.new("ShaderNodeAttribute")
    tone.attribute_name = "tone"
    spot = graph.split(graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"])
    lines = graph.noise(graph.join(*(graph.math("MULTIPLY", axis, by) for axis, by in zip(spot, (0.3, 0.3, 26.0)))), 1.0, 3.0)
    far = graph.tree.nodes.new("ShaderNodeCameraData").outputs["View Distance"]
    seen = graph.node("ShaderNodeMapRange", Value=far, **{"From Min": 220.0, "From Max": 30.0}).outputs[0]
    shade = graph.math("SUBTRACT", 1.0, graph.math("MULTIPLY", seen, graph.math("MULTIPLY", lines, 0.75)))
    graph.feed(graph.shader.inputs["Base Color"], _scaled(graph, tone.outputs["Color"], shade))
    return hazed(material, graph)


def ground():
    material, graph = finish.new("#343C6C", "k6_ground", rough=0.95)
    return hazed(material, graph) if graph else material


def light(scene):
    sky(scene.world)
    for way, look in (((0.55, 0.8, 0.27), (4.5, "#FFC08A", 1.5)), ((-0.4, -0.8, 0.8), (0.75, "#B9B4FF", 25))):
        kit.lamp("SUN", ((way[0] * 100, way[1] * 100, way[2] * 100), (0, 0, 0)), look)
    for thing in bpy.data.lights:
        if thing.energy < 1:
            thing.use_shadow = False
