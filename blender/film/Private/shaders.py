"""Node shaders that are functions of a keyed value: lit windows with a blackout, and the planet's night side."""

import bpy

from . import kit


class Graph:
    """Small arithmetic over shader nodes."""

    def __init__(self, material):
        self.tree = material.node_tree
        self.shader = kit.shader_of(material)

    def node(self, kind, **inputs):
        node = self.tree.nodes.new(kind)
        for name, value in inputs.items():
            self.feed(node.inputs[name], value)
        return node

    def feed(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = value

    def math(self, operation, a, b=0.0):
        node = self.tree.nodes.new("ShaderNodeMath")
        node.operation = operation
        self.feed(node.inputs[0], a)
        self.feed(node.inputs[1], b)
        return node.outputs[0]

    def split(self, vector):
        node = self.tree.nodes.new("ShaderNodeSeparateXYZ")
        self.feed(node.inputs[0], vector)
        return node.outputs

    def join(self, x, y, z=0.0):
        node = self.tree.nodes.new("ShaderNodeCombineXYZ")
        for socket, value in zip(node.inputs, (x, y, z)):
            self.feed(socket, value)
        return node.outputs[0]

    def value(self, name, start):
        node = self.tree.nodes.new("ShaderNodeValue")
        node.name, node.outputs[0].default_value = name, start
        return node.outputs[0]

    def ramp(self, factor, stops):
        node = self.tree.nodes.new("ShaderNodeValToRGB")
        self.feed(node.inputs[0], factor)
        node.color_ramp.interpolation = "CONSTANT"
        while len(node.color_ramp.elements) < len(stops):
            node.color_ramp.elements.new(0.5)
        for element, (place, code) in zip(node.color_ramp.elements, stops):
            element.position, element.color = place, (*kit.rgb(code), 1)
        return node.outputs[0]

    def noise(self, vector, scale, detail=4.0):
        return self.node("ShaderNodeTexNoise", Vector=vector, Scale=scale, Detail=detail).outputs[0]

    def dice(self, vector):
        return self.node("ShaderNodeTexWhiteNoise", Vector=vector).outputs["Value"]


def set_value(material, name, number):
    material.node_tree.nodes[name].outputs[0].default_value = number


def _feathered_dark(graph, spot):
    """1 where the blackout has not reached. Its edge is scalloped like primaries."""
    x, y, _ = spot
    reach = graph.math("SQRT", graph.math("ADD", graph.math("POWER", x, 2.0), graph.math("POWER", graph.math("ABSOLUTE", y), 2.0)))
    angle = graph.math("ARCTAN2", y, x)
    lobe = graph.math("ABSOLUTE", graph.math("SINE", graph.math("MULTIPLY", angle, 9.0)))
    edge = graph.math("ADD", 0.72, graph.math("MULTIPLY", graph.math("POWER", lobe, 0.6), 0.28))
    return graph.math("GREATER_THAN", reach, graph.math("MULTIPLY", graph.value("blackout", 0.0), edge))


def windows():
    """Tower material: a grid of lit panes. 'blackout' is a radius round the origin, 'power' a multiplier."""
    material = kit.mat("#10132B", rough=0.5, key="windows")
    graph = Graph(material)
    place = graph.tree.nodes.new("ShaderNodeNewGeometry")
    spot, normal = graph.split(place.outputs["Position"]), graph.split(place.outputs["Normal"])
    across, up = graph.math("DIVIDE", graph.math("ADD", spot[0], spot[1]), 1.9), graph.math("DIVIDE", spot[2], 3.1)
    cell = graph.join(graph.math("FLOOR", across), graph.math("FLOOR", up), graph.math("ROUND", normal[0]))
    luck = graph.dice(cell)
    pane = graph.math("MULTIPLY", graph.math("LESS_THAN", graph.math("FRACT", across), 0.62),
                      graph.math("LESS_THAN", graph.math("FRACT", up), 0.55))
    wall = graph.math("LESS_THAN", graph.math("ABSOLUTE", normal[2]), 0.5)
    lit = graph.math("MULTIPLY", graph.math("GREATER_THAN", luck, 0.56), _feathered_dark(graph, spot))
    level = graph.math("MULTIPLY", graph.math("MULTIPLY", pane, wall), graph.math("MULTIPLY", lit, graph.value("power", 1.6)))
    hue = graph.ramp(graph.math("FRACT", graph.math("MULTIPLY", luck, 37.0)),
                     [(0.0, "#FFB25E"), (0.45, "#FFD9A0"), (0.62, "#7B8CFF"), (0.78, "#B07CE8"), (0.9, "#FF7A96")])
    graph.tree.links.new(hue, graph.shader.inputs["Emission Color"])
    graph.tree.links.new(level, graph.shader.inputs["Emission Strength"])
    return material


def _wing(graph, spot):
    """1 outside his open wings, drawn in the object's XZ plane. 'wing' is how far they have opened."""
    share = graph.math("ABSOLUTE", graph.math("DIVIDE", spot[0], 0.95))
    top = graph.math("ADD", 0.06, graph.math("MULTIPLY", graph.math("SINE", graph.math("MULTIPLY", share, 2.2)), 0.42))
    teeth = graph.math("MULTIPLY", graph.math("ABSOLUTE", graph.math("SINE", graph.math("MULTIPLY", share, 21.0))), 0.17)
    bottom = graph.math("SUBTRACT", graph.math("SUBTRACT", graph.math("MULTIPLY", share, 0.3), 0.14), teeth)
    inside = graph.math("MULTIPLY", graph.math("LESS_THAN", spot[2], top), graph.math("GREATER_THAN", spot[2], bottom))
    inside = graph.math("MULTIPLY", inside, graph.math("LESS_THAN", share, graph.value("wing", 0.0)))
    trunk = graph.math("LESS_THAN", share, graph.math("SUBTRACT", 0.13, graph.math("MULTIPLY", graph.math("ABSOLUTE", spot[2]), 0.1)))
    trunk = graph.math("MULTIPLY", trunk, graph.math("LESS_THAN", graph.math("ABSOLUTE", graph.math("ADD", spot[2], 0.14)), 0.5))
    trunk = graph.math("MULTIPLY", trunk, graph.math("GREATER_THAN", graph.tree.nodes["wing"].outputs[0], 0.02))
    return graph.math("SUBTRACT", 1.0, graph.math("MAXIMUM", inside, trunk))


def planet(gold=False):
    """Night side of a unit sphere. 'wing' opens the blackout, 'power' the lights' level, 'fade' the whole planet."""
    material = kit.mat("#0A1230", rough=0.7, key="planet")
    graph = Graph(material)
    spot = graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    land = graph.math("GREATER_THAN", graph.noise(spot, 2.3, 7.0), 0.43)
    ground = graph.node("ShaderNodeMix")
    ground.data_type = "RGBA"
    graph.tree.links.new(land, ground.inputs[0])
    ground.inputs[6].default_value, ground.inputs[7].default_value = (0.006, 0.016, 0.07, 1), (0.035, 0.05, 0.06, 1)
    graph.tree.links.new(ground.outputs[2], graph.shader.inputs["Base Color"])
    crowded = graph.math("GREATER_THAN", graph.noise(spot, 9.0, 3.0), 0.4)
    dots = graph.node("ShaderNodeTexVoronoi", Vector=spot, Scale=85.0)
    dot = graph.math("LESS_THAN", dots.outputs["Distance"], 0.36)
    lights = graph.math("MULTIPLY", graph.math("MULTIPLY", land, crowded), dot)
    level = graph.math("MULTIPLY", graph.math("MULTIPLY", lights, _wing(graph, graph.split(spot))), graph.value("power", 5.0))
    graph.tree.links.new(level, graph.shader.inputs["Emission Strength"])
    graph.shader.inputs["Emission Color"].default_value = (*kit.rgb("#E8B93C" if gold else "#FFC580"), 1)
    material.surface_render_method = "DITHERED"
    graph.tree.links.new(graph.value("fade", 1.0), graph.shader.inputs["Alpha"])
    return material


def air_glow():
    """The thin blue limb: emission only at grazing angles."""
    material = kit.mat("#5A86FF", alpha=0.5, key="limb")
    graph = Graph(material)
    facing = graph.node("ShaderNodeLayerWeight", Blend=0.5).outputs["Facing"]
    rim = graph.math("MULTIPLY", graph.math("POWER", facing, 5.0), 0.9)
    graph.tree.links.new(rim, graph.shader.inputs["Alpha"])
    graph.tree.links.new(graph.math("MULTIPLY", rim, 0.8), graph.shader.inputs["Emission Strength"])
    return material
