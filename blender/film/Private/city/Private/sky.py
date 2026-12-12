"""The night sky over the city, lit from below, and the same haze over everything far away."""

from ... import kit
from ...shaders import Graph
from . import blackout

HORIZON, HALO, ZENITH = "#A2608E", "#3E3880", "#101538"
DEPTH = 460.0   # metres after which two thirds of a thing is haze
THICKEST = 0.93


def build(stage):
    """A gradient in the world's background: bright where the city's light hangs in the air."""
    tree = stage.scene.world.node_tree
    background = next(n for n in tree.nodes if n.type == "BACKGROUND")
    place = tree.nodes.new("ShaderNodeTexCoord").outputs["Generated"]
    apart = tree.nodes.new("ShaderNodeSeparateXYZ")
    tree.links.new(place, apart.inputs[0])
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    tree.links.new(apart.outputs[2], ramp.inputs[0])
    stops = ((0.0, HORIZON), (0.07, "#71498A"), (0.2, HALO), (0.6, ZENITH))
    while len(ramp.color_ramp.elements) < len(stops):
        ramp.color_ramp.elements.new(0.5)
    for element, (at, code) in zip(ramp.color_ramp.elements, stops):
        element.position, element.color = at, (*kit.rgb(code), 1)
    tree.links.new(ramp.outputs[0], background.inputs[0])
    background.inputs[1].default_value = 1.0


def hazed(material):
    """Mixes a material toward the horizon's colour with distance. Over a dark city there is less light in the air."""
    graph = Graph(material)
    out = next(n for n in graph.tree.nodes if n.type == "OUTPUT_MATERIAL")
    far = graph.tree.nodes.new("ShaderNodeCameraData").outputs["View Distance"]
    clear = graph.math("POWER", 2.718, graph.math("DIVIDE", far, -DEPTH))
    air = graph.tree.nodes.new("ShaderNodeEmission")
    air.inputs[0].default_value = (*kit.rgb("#7A4C88"), 1)
    x, y, _ = blackout.spot_of(graph)
    graph.feed(air.inputs[1], graph.math("ADD", 0.1, graph.math("MULTIPLY", blackout.lit(graph, x, y), 0.7)))
    mix = graph.tree.nodes.new("ShaderNodeMixShader")
    graph.feed(mix.inputs[0], graph.math("MULTIPLY", graph.math("SUBTRACT", 1.0, clear), THICKEST))
    graph.tree.links.new(graph.shader.outputs[0], mix.inputs[1])
    graph.tree.links.new(air.outputs[0], mix.inputs[2])
    graph.tree.links.new(mix.outputs[0], out.inputs["Surface"])
    return material


def lamp_material(code, glow):
    """An emitter that also fades into the haze."""
    made = kit.mat(code, glow=glow, key="city_lamp")
    if not made.node_tree.nodes.get("finished"):
        made.node_tree.nodes.new("NodeFrame").name = "finished"
        graph = Graph(made)
        x, y, _ = blackout.spot_of(graph)
        graph.feed(graph.shader.inputs["Emission Strength"], graph.math("MULTIPLY", blackout.lit(graph, x, y), glow))
        hazed(made)
    return made


def plain(code, rough=0.8):
    """A surface that fades into the haze."""
    made = kit.mat(code, rough=rough, key="city_plain")
    if not made.node_tree.nodes.get("finished"):
        made.node_tree.nodes.new("NodeFrame").name = "finished"
        hazed(made)
    return made
