"""The board: a slate whose writing is a picture in its surface, rendered by Remotion, and what hangs round it."""

from dataclasses import dataclass

from ... import drawing, finish, kit, lights, pictures, scribble
from ...build import Build

LAST_CHART = 83
GLARE = 1.15  # strength of what the projector throws
(CX, CZ), (WIDE, TALL) = drawing.CENTRE, drawing.SIZE


def _chalk(graph, mask):
    """Chalk catches on the slate's grain: the mask decides how much, the grain where."""
    spot = graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    grain = graph.math("ADD", graph.math("MULTIPLY", graph.noise(spot, 620.0, 3.0), 0.75), graph.math("MULTIPLY", graph.noise(spot, 90.0, 2.0), 0.35))
    wanted = graph.math("SUBTRACT", graph.math("MULTIPLY", mask, 0.69), grain)
    solid = graph.math("MINIMUM", graph.math("MAXIMUM", graph.math("MULTIPLY", wanted, 7.0), 0.0), 1.0)
    film = graph.math("MULTIPLY", mask, 0.34)
    return graph.math("MAXIMUM", solid, film), grain


def _surface(material, graph, mask):
    spot = graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    chalk, grain = _chalk(graph, mask)
    haze = graph.math("MULTIPLY", graph.math("MAXIMUM", graph.math("SUBTRACT", graph.noise(spot, 0.8, 6.0), 0.42), 0.0), 0.3)
    node = graph.tree.nodes.new("ShaderNodeMix")
    node.data_type = "RGBA"
    node.inputs[6].default_value, node.inputs[7].default_value = (*kit.rgb("#22392F"), 1), (*kit.rgb("#EFEADB"), 1)
    graph.tree.links.new(graph.math("MINIMUM", graph.math("ADD", chalk, haze), 1.0), node.inputs[0])
    graph.tree.links.new(node.outputs[2], graph.shader.inputs["Base Color"])
    bump = graph.node("ShaderNodeBump", Strength=0.12, Distance=0.001, Height=grain)
    graph.tree.links.new(bump.outputs[0], graph.shader.inputs["Normal"])
    material.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.82


def _mask(graph, names, span):
    """A chalk mask over part of the slate, which can change. names: its folder, then the number of its last picture."""
    *folder, last = names
    (x, z), size = span
    part = pictures.sequence(graph, ("board", *folder), (((x - CX, z - CZ), size, (0, 2)), last))
    part.colour.node.image.colorspace_settings.name = "Non-Color"
    return part


@dataclass(frozen=True)
class Chalked:
    """A board that carries only this picture instead of the proof. low: its bottom left corner (x, z), size: (width, height), in metres."""
    path: str
    low: tuple
    size: tuple


def _picture(graph, chalked):
    (x, z), size = chalked.low, chalked.size
    node = pictures.laid(graph, chalked.path, ((x - CX, z - CZ), size, (0, 2)))
    node.image.colorspace_settings.name = "Non-Color"
    return node.outputs[0]


class Slate:
    def __init__(self, written):
        """written: False leaves the board wiped. A tuple adds layers to the proof: "scribble", "bars", "box". A Chalked is its own picture."""
        layers = written if isinstance(written, tuple) else ()
        material, graph = finish.new("#22392F", f"slate{written}", rough=0.82)
        self._chart, self._layers, self._written = None, {}, written
        self._shader = graph and graph.shader
        if graph:
            mask = self._chalk(graph, layers) if written else 0.0
            _surface(material, graph, mask)
            self._light(graph, layers)
        shape = Build().box((0, 0, 0), (WIDE, 0.08, TALL), material)
        shape.obj("slate", (CX, drawing.FACE + 0.04, CZ))
        _frame()

    def _chalk(self, graph, layers):
        if isinstance(self._written, Chalked):
            return _picture(graph, self._written)
        whole = pictures.laid(graph, pictures.path_of("board", "board.png"), ((-WIDE / 2, -TALL / 2), (WIDE, TALL), (0, 2)))
        whole.image.colorspace_settings.name = "Non-Color"
        self._chart = _mask(graph, ("chart", LAST_CHART), drawing.PATCH)
        self._chart.show(LAST_CHART)
        mask = graph.math("MAXIMUM", whole.outputs[0], self._chart.colour)
        if "scribble" in layers:
            part = _mask(graph, ("scribble", scribble.LAST - scribble.START), scribble.PATCH)
            self._layers["scribble"] = (part, scribble.START)
            part.show(scribble.LAST - scribble.START)
            mask = graph.math("MAXIMUM", mask, part.colour)
        return mask

    def _light(self, graph, layers):
        """What is projected adds to whatever the slate shows."""
        for name, what in (("bars", lights.BARS), ("box", lights.BOX_LIGHT)):
            if name not in layers:
                continue
            first, last = lights.spans()[name]
            (x, z), size = what["low"], tuple(v * what.get("scale", 1.0) for v in what["size"])
            part = pictures.sequence(graph, ("light", name), (((x - CX, z - CZ), size, (0, 2)), last - first))
            self._layers[name] = (part, first)
            graph.tree.links.new(part.colour, graph.shader.inputs["Emission Color"])
            graph.shader.inputs["Emission Strength"].default_value = GLARE

    def chart(self, frame):
        """Shows the chart as it is at a film frame."""
        self._chart.show(frame)

    def at(self, frame):
        """Shows every other layer as it is at a film frame."""
        for part, first in self._layers.values():
            part.show(frame - first)

    def projector(self, share):
        """How much the projector throws, 0 (out) to 1. Its light is emission, blind to lamps and shadows: a shot that darkens the hall turns it out."""
        self._shader.inputs["Emission Strength"].default_value = GLARE * share


def _frame():
    oak, dark, white = kit.wood("#6B4526"), kit.wood("#3E2818"), kit.mat("#F6F2E6", rough=1.0)
    shape, y = Build(), drawing.FACE
    for z in (CZ - TALL / 2 - 0.07, CZ + TALL / 2 + 0.07):
        shape.box((0, y + 0.03, z), (WIDE + 0.3, 0.16, 0.14), oak)
    for x in (-WIDE / 2 - 0.07, WIDE / 2 + 0.07):
        shape.box((x, y + 0.03, CZ), (0.14, 0.16, TALL), oak)
    shape.box((0, y - 0.07, CZ - TALL / 2 - 0.02), (WIDE, 0.12, 0.025), dark)            # tray
    shape.box((0, y - 0.125, CZ - TALL / 2 + 0.005), (WIDE, 0.012, 0.04), dark)
    for x, long in ((-3.2, 0.07), (-3.05, 0.04), (0.4, 0.08), (0.52, 0.05), (2.6, 0.06), (3.4, 0.075)):
        z = CZ - TALL / 2 + 0.004
        shape.tube([(x, y - 0.06, z), (x + long, y - 0.052, z)], 0.0115, white)
    for x in (-2.4, 1.7):
        shape.box((x, y - 0.06, CZ - TALL / 2 + 0.018), (0.16, 0.06, 0.05), kit.mat("#4A3A30", rough=0.9))
        shape.box((x, y - 0.06, CZ - TALL / 2 + 0.047), (0.16, 0.05, 0.012), oak)
    shape.obj("shell_board_frame")
