"""The tag's board, rubbed clean in the middle: the chalk curve that has left it, and the projected chart that is rescaled behind it.

Both are Remotion's pictures (video/src/verse2/Tag.tsx) in the materials of the slate, its frame and the wall, so they can't slide on them.
"""

import bpy

from . import drawing, kit, pictures
from .shaders import Graph

SCALE = 2.1                               # metres to one of the chart picture's units (it is 2.2 by 1.3)
CHART = ((-1.88, 1.5), (2.2 * SCALE, 1.3 * SCALE))  # low corner (x, z) and size of what the projector throws
CURVE = ((CHART[0][0] + 0.2 * SCALE, CHART[0][1] + 0.2 * SCALE), (3.6, 4.8))  # of the chalk curve: it starts over the chart's foot
# parts of the slate rubbed clean for it: low x, z, high x, z. They stop short of the network, the hours and "do not erase"
WIPED = ((-1.82, 1.5, 3.17, 4.4), (-1.82, 0.8, 2.75, 1.6), (3.0, 3.02, 3.36, 3.42))
LAST, LANDS = 162, 149                    # the chart's last picture, and the one where its new axis is in place
GLARE = 1.5


def _span(what, name):
    """Where a picture is in an object's own space."""
    (x, z), size = what
    (cx, cz) = drawing.CENTRE if name == "slate" else (0, 0)
    return (x - cx, z - cz), size, (0, 2)


def _chalk(name):
    """Lays the curve over a surface's colour, only on the board's wall."""
    graph = Graph(bpy.data.objects[name].data.materials[0])
    mask = pictures.laid(graph, pictures.path_of("board", "tagcurve.png"), _span(CURVE, name))
    mask.image.colorspace_settings.name = "Non-Color"
    place = graph.tree.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    front = graph.math("GREATER_THAN", graph.split(place)[1], 4.8)
    grain = graph.math("ADD", 0.5, graph.math("MULTIPLY", graph.noise(place, 420.0, 3.0), 0.7))
    share = graph.math("MINIMUM", graph.math("MULTIPLY", graph.math("MULTIPLY", mask.outputs[0], front), grain), 1.0)
    paint, node = graph.shader.inputs["Base Color"], graph.tree.nodes.new("ShaderNodeMix")
    node.data_type = "RGBA"
    old = paint.links[0].from_socket if paint.links else tuple(paint.default_value)
    for socket, value in zip((node.inputs[0], node.inputs[6], node.inputs[7]), (share, old, (*kit.rgb("#F6F2E6"), 1))):
        graph.feed(socket, value)
    graph.tree.links.new(node.outputs[2], paint)


def _inside(graph, spot, part):
    """1 inside a rectangle of the slate, with an edge as an eraser leaves it."""
    low_x, low_z, high_x, high_z = part
    rub = graph.math("MULTIPLY", graph.math("SUBTRACT", graph.noise(graph.join(*spot), 9.0, 3.0), 0.5), 0.1)
    sides = [graph.math("SUBTRACT", a, b) for a, b in ((spot[0], low_x), (high_x, spot[0]), (spot[1], low_z), (high_z, spot[1]))]
    depth = graph.math("MINIMUM", graph.math("MINIMUM", *sides[:2]), graph.math("MINIMUM", *sides[2:]))
    share = graph.math("DIVIDE", graph.math("ADD", depth, rub), 0.04)
    return graph.math("MAXIMUM", graph.math("MINIMUM", share, 1.0), 0.0)


def _wipe():
    """Rubs out the proof where the chart is thrown: the writing's own pictures are multiplied by what is left of it."""
    graph = Graph(bpy.data.objects["slate"].data.materials[0])
    written = [node for node in graph.tree.nodes if node.type == "TEX_IMAGE"]
    place = graph.split(graph.tree.nodes.new("ShaderNodeNewGeometry").outputs["Position"])
    parts = [_inside(graph, (place[0], place[2]), part) for part in WIPED]
    rubbed = graph.math("MAXIMUM", graph.math("MAXIMUM", *parts[:2]), parts[2])
    left = graph.math("SUBTRACT", 1.0, rubbed)
    for node in written:
        used = [link.to_socket for link in node.outputs[0].links]
        rest = graph.math("MULTIPLY", node.outputs[0], left)
        for socket in used:
            graph.tree.links.new(rest, socket)


def drawn():
    """The curve on the slate, its frame and the wall; the chart on the slate. Returns the chart, a Picture to show()."""
    _wipe()
    for name in ("slate", "shell_board_frame", "shell_front"):
        _chalk(name)
    graph = Graph(bpy.data.objects["slate"].data.materials[0])
    chart = pictures.sequence(graph, ("light", "tagchart"), (_span(CHART, "slate"), LAST))
    graph.tree.links.new(chart.colour, graph.shader.inputs["Emission Color"])
    graph.shader.inputs["Emission Strength"].default_value = GLARE
    return chart
