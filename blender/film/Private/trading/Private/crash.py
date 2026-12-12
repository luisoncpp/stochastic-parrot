"""The crash, drawn by nodes in a screen's own surface, for as long as Remotion's pictures of it don't exist.

A value against time. `zoom` 0 shows the fall alone, from top to bottom; 1 shows years and a wider range, where the same fall is a dip.
"""

from ... import kit

LINE, GRID, PAPER = "#FF7A92", "#31408A", "#101638"
RULE = 0.05  # how wide a grid line is, a share of the spacing


def _lerp(graph, ends, share):
    return graph.math("ADD", ends[0], graph.math("MULTIPLY", share, ends[1] - ends[0]))


def _value(graph, x, third):
    """The market at time x: it climbs until 0, falls until 1, then recovers."""
    past = graph.math("MULTIPLY", graph.math("MINIMUM", x, 0.0), 0.35)
    inside = graph.math("MINIMUM", graph.math("MAXIMUM", x, 0.0), 1.0)
    fall = graph.math("MULTIPLY", graph.math("POWER", inside, 1.7), -0.8)
    after = graph.math("MULTIPLY", graph.math("MAXIMUM", graph.math("SUBTRACT", x, 1.0), 0.0), 1.1)
    jag = graph.math("MULTIPLY", graph.math("SUBTRACT", graph.noise(graph.join(x, third, 0.0), 6.0, 2.0), 0.5), 0.24)
    total = graph.math("ADD", graph.math("ADD", past, fall), graph.math("ADD", after, jag))
    return graph.math("ADD", total, 0.9)


def _lines(graph, data, spacing):
    """1 on every multiple of `spacing`."""
    part = graph.math("FRACT", graph.math("DIVIDE", graph.math("ADD", data, 100.0), spacing))
    return graph.math("LESS_THAN", part, RULE)


def _paint(graph, share, colours):
    node = graph.tree.nodes.new("ShaderNodeMix")
    node.data_type = "RGBA"
    for socket, value in ((node.inputs[0], share), (node.inputs[6], colours[0]), (node.inputs[7], colours[1])):
        graph.feed(socket, value)
    return node.outputs[2]


def _flat(code):
    return (*kit.rgb(code), 1)


class Crash:
    def __init__(self, graph, size, third):
        """third: which screen it is, a number; it only changes the line's jags."""
        x, _, z = graph.split(graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"])
        u, v = (graph.math("ADD", graph.math("DIVIDE", axis, wide), 0.5) for axis, wide in ((x, size[0]), (z, size[1])))
        self._drawn, self._zoom = (graph.tree.nodes.new("ShaderNodeValue") for _ in range(2))
        zoom = self._zoom.outputs[0]
        time = _lerp(graph, (0.0, -7.0), zoom)
        time = graph.math("ADD", time, graph.math("MULTIPLY", u, _lerp(graph, (1.0, 8.9), zoom)))
        low, span = _lerp(graph, (0.0, -7.0), zoom), _lerp(graph, (1.0, 11.5), zoom)
        data = graph.math("ADD", low, graph.math("MULTIPLY", v, span))
        off = graph.math("ABSOLUTE", graph.math("DIVIDE", graph.math("SUBTRACT", data, _value(graph, time, third)), span))
        on = graph.math("MULTIPLY", graph.math("LESS_THAN", off, 0.014), graph.math("LESS_THAN", u, self._drawn.outputs[0]))
        near = graph.math("MULTIPLY", _lines(graph, data, 0.2), graph.math("MAXIMUM", graph.math("SUBTRACT", 1.0, graph.math("MULTIPLY", zoom, 4.0)), 0.0))
        far = graph.math("MULTIPLY", _lines(graph, data, 2.0), zoom)
        paper = _paint(graph, graph.math("MAXIMUM", near, far), (_flat(PAPER), _flat(GRID)))
        self.colour = _paint(graph, on, (paper, _flat(LINE)))

    def show(self, drawn, zoom):
        self._drawn.outputs[0].default_value, self._zoom.outputs[0].default_value = drawn, zoom
