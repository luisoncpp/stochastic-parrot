"""What is on L3's pane: chalk (it exists only where the tip has been), the fog of his breath, the professor's reflection."""

import os

import bpy

from . import kit, l3_plan as plan, pictures, shaders
from .build import Build

FOLDER = ("finale", "l3")
WIDE = 0.0032                      # half of a stroke's width


def _sheet(name, y, material):
    (x, z), r = plan.CENTRE, plan.REACH
    return Build().poly([(x - r, y, z - r), (x + r, y, z - r), (x + r, y, z + r), (x - r, y, z + r)], material).obj(name)


def _clear(name):
    material = bpy.data.materials.new(name)
    material.surface_render_method = "BLENDED"
    return material, shaders.Graph(material)


def _noise(graph, scale):
    node = graph.tree.nodes.new("ShaderNodeTexNoise")
    graph.tree.links.new(graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"], node.inputs["Vector"])
    node.inputs["Scale"].default_value, node.inputs["Detail"].default_value = scale, 4.0
    return node.outputs[0]


def _stroke(graph, spot, k):
    """1 where stroke k is. Its end is the value node 'end<k>', along the way it is drawn."""
    (x0, z0), (x1, z1) = plan.corner(k), plan.corner(k + 1)
    flat = k % 2 == 0
    along, across = (spot[0], spot[2]) if flat else (spot[2], spot[0])
    sign = 1 if (x1 - x0 if flat else z1 - z0) > 0 else -1
    start, level = (x0, z0) if flat else (z0, x0)
    run = graph.math("MULTIPLY", graph.math("SUBTRACT", along, start), sign)
    before = graph.math("GREATER_THAN", run, -WIDE)
    after = graph.math("LESS_THAN", run, graph.value(f"end{k}", -1.0))
    near = graph.math("LESS_THAN", graph.math("ABSOLUTE", graph.math("SUBTRACT", across, level)), WIDE)
    return graph.math("MULTIPLY", graph.math("MULTIPLY", before, after), near)


def _chalk():
    material, graph = _clear("l3_chalk")
    spot = graph.split(graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"])
    mask = _stroke(graph, spot, 0)
    for k in (1, 2, 3):
        mask = graph.math("MAXIMUM", mask, _stroke(graph, spot, k))
    grain = graph.math("MULTIPLY", graph.math("SUBTRACT", _noise(graph, 900.0), 0.33), 5.0)
    graph.feed(graph.shader.inputs["Alpha"], graph.math("MULTIPLY", mask, graph.math("MINIMUM", graph.math("MAXIMUM", grain, 0.12), 0.95)))
    graph.shader.inputs["Base Color"].default_value = (*kit.rgb("#F6F2E6"), 1)
    graph.shader.inputs["Emission Color"].default_value = (*kit.rgb("#F6EEDC"), 1)
    graph.shader.inputs["Emission Strength"].default_value = 0.5
    return material


def _fog():
    material, graph = _clear("l3_fog")
    x, _, z = graph.split(graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"])
    sides = [graph.math("POWER", graph.math("ABSOLUTE", graph.math("SUBTRACT", v, c)), 2.0) for v, c in ((x, plan.CENTRE[0] - 0.02), (z, plan.CENTRE[1] + 0.005))]
    far = graph.math("DIVIDE", graph.math("SQRT", graph.math("ADD", *sides)), 0.115)
    rough = graph.math("MULTIPLY", graph.math("SUBTRACT", _noise(graph, 26.0), 0.5), 0.5)
    body = graph.math("SUBTRACT", graph.math("SUBTRACT", graph.value("edge", 0.0), far), rough)
    mask = graph.math("MINIMUM", graph.math("MAXIMUM", graph.math("MULTIPLY", body, 2.2), 0.0), 1.0)
    graph.feed(graph.shader.inputs["Alpha"], graph.math("MULTIPLY", mask, graph.value("thick", 0.0)))
    graph.shader.inputs["Base Color"].default_value = (*kit.rgb("#AEB8CC"), 1)
    graph.shader.inputs["Emission Color"].default_value = (*kit.rgb("#AEB8CC"), 1)
    graph.shader.inputs["Emission Strength"].default_value = 0.16
    return material


def _ghost():
    """Adds the picture to what is behind the glass. Returns (material, Picture)."""
    material, graph = _clear("l3_ghost")
    span = ((-plan.CENTRE[0] - plan.REACH, plan.CENTRE[1] - plan.REACH), (2 * plan.REACH,) * 2, (~0, 2))
    picture = pictures.sequence(graph, FOLDER, (span, plan.LAST))
    nodes = graph.tree.nodes
    light, clear, both = nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeBsdfTransparent"), nodes.new("ShaderNodeAddShader")
    graph.feed(light.inputs["Color"], picture.colour)
    graph.feed(light.inputs["Strength"], graph.value("power", 0.0))
    for socket, shader in zip(both.inputs, (light, clear)):
        graph.tree.links.new(shader.outputs[0], socket)
    output = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
    graph.tree.links.new(both.outputs[0], output.inputs["Surface"])
    return material, picture


class Glass:
    def __init__(self):
        self._chalk, self._fog, self._picture = _chalk(), _fog(), None
        _sheet("l3_chalk", plan.FACE + 0.0004, self._chalk)
        _sheet("l3_fog", plan.FACE + 0.0002, self._fog)
        if os.path.exists(pictures.path_of(*FOLDER, "00.png")):
            self._ghost, self._picture = _ghost()
            _sheet("l3_ghost", plan.FACE - 0.014, self._ghost)

    def ends(self):
        """How far along each stroke the chalk reaches now, in metres, as the material has it."""
        return [self._chalk.node_tree.nodes[f"end{k}"].outputs[0].default_value for k in range(4)]

    def show(self, t):
        for k, share in enumerate(plan.drawn(t)):
            (x0, z0), (x1, z1) = plan.corner(k), plan.corner(k + 1)
            long = abs(x1 - x0) + abs(z1 - z0)
            self._chalk.node_tree.nodes[f"end{k}"].outputs[0].default_value = share * long if share > 0 else -1.0
        thick, gone = plan.fogged(t)
        self._fog.node_tree.nodes["thick"].outputs[0].default_value = 0.62 * thick
        self._fog.node_tree.nodes["edge"].outputs[0].default_value = (0.35 + 0.75 * thick) * (1 - gone) - 0.4 * gone
        if self._picture:
            self._picture.show(plan.number(t))
            self._ghost.node_tree.nodes["power"].outputs[0].default_value = 0.25 + 1.1 * gone - 0.15 * thick * (1 - gone)
