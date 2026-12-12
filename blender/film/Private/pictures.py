"""Remotion's pictures in Blender's materials: laid on a surface by its own coordinates, so they can't slide on it."""

import os

import bpy

from . import finish, kit

TEXTURES = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "textures"))


def path_of(*names):
    return os.path.join(TEXTURES, *names)


class Picture:
    """An image node. show(number) swaps in another picture of its folder."""

    def __init__(self, node, folder, last):
        self._node, self._folder, self._last = node, folder, last
        self.colour = node.outputs[0]

    def show(self, number):
        path = path_of(*self._folder, f"{min(max(int(number), 0), self._last):0{len(str(self._last))}d}.png")
        image = self._node.image
        if os.path.normpath(image.filepath) != path:
            image.filepath = path
            image.reload()


def laid(graph, path, span):
    """The image node of a picture laid over part of a surface.

    span: (low corner, (width, height), the two object axes it lies in), in metres. A negative axis is mirrored: ~axis.
    """
    (low, size, axes) = span
    spot = graph.split(graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"])
    place = []
    for axis, start, wide in zip(axes, low, size):
        value = spot[axis] if axis >= 0 else graph.math("MULTIPLY", spot[~axis], -1.0)
        place.append(graph.math("DIVIDE", graph.math("SUBTRACT", value, start), wide))
    node = graph.node("ShaderNodeTexImage", Vector=graph.join(*place))
    node.image = bpy.data.images.load(path, check_existing=False)
    node.extension = "CLIP"
    return node


def sequence(graph, folder, how):
    """A Picture that can change. how: (span, the number of its last picture)."""
    span, last = how
    node = laid(graph, path_of(*folder, f"{0:0{len(str(last))}d}.png"), span)
    return Picture(node, folder, last)


def _blend(graph, share, colours):
    (a, b), node = colours, graph.tree.nodes.new("ShaderNodeMix")
    node.data_type = "RGBA"
    for socket, value in ((node.inputs[0], share), (node.inputs[6], a), (node.inputs[7], b)):
        graph.feed(socket, value)
    return node.outputs[2]


def printed(name, size, axes=(0, 1)):
    """Paper with textures/print/<name>.png on it, centred on the origin. Its other side shows the ink through."""
    material, graph = finish.new("#F6F0E2", f"print_{name}", rough=0.85)
    if graph:
        low = (-size[0] / 2, -size[1] / 2)
        node = laid(graph, path_of("print", f"{name}.png"), (low, size, axes))
        back = graph.tree.nodes.new("ShaderNodeNewGeometry").outputs["Backfacing"]
        paper = (*kit.rgb("#F1E9D8"), 1)
        ink = graph.math("SUBTRACT", 1.0, graph.math("MULTIPLY", back, 0.86))
        colour = _blend(graph, ink, (paper, node.outputs[0]))
        graph.tree.links.new(colour, graph.shader.inputs["Base Color"])
        graph.shader.inputs["Subsurface Weight"].default_value = 0.0
    return material
