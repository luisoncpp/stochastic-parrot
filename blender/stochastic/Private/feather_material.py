"""The plumage shader: daylight-to-ink colour, shaded roots, a pale shaft, fine barbs and gold edges when dark."""

import bpy

from . import palette

DARK = "feathers_dark"  # the value node that carries Pose.dark


class Graph:
    """A few node-building shorthands. Arguments may be numbers or sockets."""

    def __init__(self, material):
        self.tree = material.node_tree
        self.shader = next(n for n in self.tree.nodes if n.type == "BSDF_PRINCIPLED")

    def _plug(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = value

    def math(self, operation, *values):
        node = self.tree.nodes.new("ShaderNodeMath")
        node.operation = operation
        for socket, value in zip(node.inputs, values):
            self._plug(socket, value)
        return node.outputs[0]

    def ramp(self, value, start, end):
        """0 at start, 1 at end, smooth between."""
        node = self.tree.nodes.new("ShaderNodeMapRange")
        node.interpolation_type = "SMOOTHSTEP"
        for socket, number in zip(node.inputs, (value, start, end)):
            self._plug(socket, number)
        return node.outputs[0]

    def mix(self, factor, a, b):
        node = self.tree.nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"
        sockets = [s for s in node.inputs if s.enabled]
        for socket, value in zip(sockets, (factor, a, b)):
            self._plug(socket, value)
        return next(s for s in node.outputs if s.enabled)

    def attribute(self, name):
        node = self.tree.nodes.new("ShaderNodeAttribute")
        node.attribute_name = name
        return node.outputs

    def darkness(self):
        node = self.tree.nodes.new("ShaderNodeValue")
        node.name = node.label = DARK
        return node.outputs[0]

    def set(self, name, value):
        self._plug(self.shader.inputs[name], value)

    def bump(self, height, strength):
        node = self.tree.nodes.new("ShaderNodeBump")
        self._plug(node.inputs["Strength"], strength)
        self._plug(node.inputs["Distance"], 0.002)
        self._plug(node.inputs["Height"], height)
        self.set("Normal", node.outputs[0])


def _colour(graph, coordinates):
    share, t, gold_share, dark, pale = coordinates
    base = graph.mix(dark, graph.attribute("early")["Color"], graph.attribute("late")["Color"])
    root_shade = graph.math("MULTIPLY", graph.math("SUBTRACT", 1.0, graph.ramp(t, 0.05, 0.75)), 0.62)
    shaded = graph.mix(root_shade, base, (0.004, 0.008, 0.014, 1))
    shaft = graph.math("MULTIPLY", graph.math("SUBTRACT", 1.0, graph.ramp(share, 0.02, 0.07)), 0.13)
    lit = graph.mix(shaft, shaded, (0.75, 0.72, 0.6, 1))
    lit = graph.mix(pale, lit, (*palette.linear(palette.EDGE), 1))
    return graph.mix(gold_share, lit, (*palette.linear(palette.GOLD), 1))


def make():
    material = bpy.data.materials.new("plumage")
    graph = Graph(material)
    split = graph.tree.nodes.new("ShaderNodeSeparateXYZ")
    graph.tree.links.new(graph.attribute("UVMap")["Vector"], split.inputs[0])
    share, t = graph.math("ABSOLUTE", split.outputs[0]), split.outputs[1]
    dark = graph.darkness()
    rim = graph.math("MAXIMUM", graph.ramp(share, 0.8, 0.9), graph.ramp(t, 0.96, 0.985))
    rim = graph.math("MULTIPLY", rim, graph.ramp(t, 0.5, 0.85))
    gold = graph.math("MULTIPLY", graph.math("MULTIPLY", rim, dark), graph.attribute("gold")["Fac"])
    day = graph.math("SUBTRACT", 1.0, dark)
    soft = graph.math("MULTIPLY", graph.math("MAXIMUM", graph.ramp(share, 0.45, 1.0), graph.ramp(t, 0.72, 1.0)), 0.5)
    pale = graph.math("MULTIPLY", graph.math("MULTIPLY", soft, day), graph.attribute("pale")["Fac"])
    graph.set("Base Color", _colour(graph, (share, t, gold, dark, pale)))
    run = graph.math("SUBTRACT", graph.attribute("run")["Fac"], graph.math("MULTIPLY", share, 0.03))
    barbs = graph.math("SINE", graph.math("MULTIPLY", run, 2600.0))
    graph.bump(barbs, 0.16)
    graph.set("Metallic", gold)
    graph.set("Roughness", graph.math("SUBTRACT", 0.52, graph.math("MULTIPLY", gold, 0.22)))
    graph.set("Sheen Weight", 0.15)
    return material
