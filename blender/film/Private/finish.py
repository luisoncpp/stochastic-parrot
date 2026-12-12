"""Surfaces with real texture: wood, planks, plaster, cloth, skin, hair. All procedural, in object space."""

from . import kit
from .shaders import Graph


def _tinted(graph, code, factor):
    """The colour, darkened where factor is low."""
    node = graph.tree.nodes.new("ShaderNodeMix")
    node.data_type = "RGBA"
    node.inputs[6].default_value = (*(c * 0.42 for c in kit.rgb(code)), 1)
    node.inputs[7].default_value = (*(min(c * 1.18, 1) for c in kit.rgb(code)), 1)
    graph.tree.links.new(factor, node.inputs[0])
    return node.outputs[2]


def _paint(graph, code, factor):
    graph.tree.links.new(_tinted(graph, code, factor), graph.shader.inputs["Base Color"])


def _bump(graph, height, size):
    """size: (strength, depth in metres)."""
    node = graph.node("ShaderNodeBump", Strength=size[0], Distance=size[1], Height=height)
    graph.tree.links.new(node.outputs[0], graph.shader.inputs["Normal"])


def _polish(graph, factor, span):
    """Roughness between span[0] and span[1]."""
    rough = graph.math("ADD", span[0], graph.math("MULTIPLY", factor, span[1] - span[0]))
    graph.tree.links.new(rough, graph.shader.inputs["Roughness"])


def _spot(graph):
    return graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"]


def _stretched(graph, factors):
    spot = graph.split(_spot(graph))
    return graph.join(*(graph.math("MULTIPLY", axis, factor) for axis, factor in zip(spot, factors)))


def new(code, name, **finish):
    """(material, its graph), or (material, None) when it was already made."""
    material = kit.mat(code, key=name, **finish)
    if material.node_tree.nodes.get("finished"):
        return material, None
    material.node_tree.nodes.new("NodeFrame").name = "finished"
    return material, Graph(material)


def _grain(graph):
    """Level lines on upright faces, streaks on flat ones."""
    upright, flat = (graph.noise(_stretched(graph, f), 1.0, 5.0) for f in ((0.9, 0.9, 26.0), (1.6, 30.0, 1.0)))
    normal = graph.split(graph.tree.nodes.new("ShaderNodeNewGeometry").outputs["Normal"])
    lying = graph.math("GREATER_THAN", graph.math("ABSOLUTE", normal[2]), 0.7)
    lines = graph.math("ADD", graph.math("MULTIPLY", flat, lying), graph.math("MULTIPLY", upright, graph.math("SUBTRACT", 1.0, lying)))
    return graph.math("ADD", graph.math("MULTIPLY", lines, 0.7), graph.math("MULTIPLY", graph.noise(_spot(graph), 0.7, 2.0), 0.35))


def wood(code):
    material, graph = new(code, "wood", rough=0.45)
    if graph:
        grain = _grain(graph)
        _paint(graph, code, grain)
        _polish(graph, grain, (0.3, 0.55))
        _bump(graph, grain, (0.25, 0.004))
    return material


def planks(code):
    """A floor: boards in XY, each its own shade, with fine dark joints."""
    material, graph = new(code, "planks", rough=0.4)
    if not graph:
        return material
    boards = graph.node("ShaderNodeTexBrick", Vector=_spot(graph), Scale=1.0)
    for name, shade in (("Color1", 0.95), ("Color2", 0.55), ("Mortar", 0.0)):
        boards.inputs[name].default_value = (shade, shade, shade, 1)
    for name, value in (("Brick Width", 2.2), ("Row Height", 0.16), ("Mortar Size", 0.0022), ("Bias", 0.1)):
        boards.inputs[name].default_value = value
    grain = graph.noise(_stretched(graph, (1.4, 34.0, 0.0)), 1.0, 5.0)
    _paint(graph, code, graph.math("MULTIPLY", boards.outputs[0], graph.math("ADD", 0.45, graph.math("MULTIPLY", grain, 0.75))))
    _polish(graph, graph.noise(_spot(graph), 2.2, 4.0), (0.16, 0.5))
    _bump(graph, graph.math("ADD", graph.math("MULTIPLY", grain, 0.25), boards.outputs[0]), (0.3, 0.003))
    return material


def plaster(code):
    material, graph = new(code, "plaster", rough=0.9)
    if graph:
        _paint(graph, code, graph.math("ADD", 0.35, graph.math("MULTIPLY", graph.noise(_spot(graph), 0.5, 6.0), 0.75)))
        _bump(graph, graph.noise(_spot(graph), 24.0, 6.0), (0.35, 0.006))
    return material


def cloth(code, weave=260.0):
    material, graph = new(code, f"cloth{weave}", rough=0.95)
    if graph:
        fold = graph.math("ADD", 0.45, graph.math("MULTIPLY", graph.noise(_spot(graph), 7.0, 3.0), 0.7))
        thread = graph.noise(_spot(graph), weave * 3, 1.0)
        _paint(graph, code, graph.math("ADD", graph.math("MULTIPLY", fold, 0.85), graph.math("MULTIPLY", thread, 0.2)))
        graph.shader.inputs["Sheen Weight"].default_value = 0.06
        _bump(graph, graph.math("ADD", graph.math("MULTIPLY", fold, 2.2), graph.math("MULTIPLY", thread, 0.35)), (0.3, 0.003))
    return material


def skin(code):
    material, graph = new(code, "skin", rough=0.5)
    if graph:
        _paint(graph, code, graph.math("ADD", 0.5, graph.math("MULTIPLY", graph.noise(_spot(graph), 9.0, 4.0), 0.6)))
        graph.shader.inputs["Subsurface Weight"].default_value = 0.12
        graph.shader.inputs["Subsurface Radius"].default_value = (0.02, 0.008, 0.005)
        _polish(graph, graph.noise(_spot(graph), 40.0, 3.0), (0.36, 0.6))
        _bump(graph, graph.noise(_spot(graph), 160.0, 3.0), (0.12, 0.002))
    return material


def hair(code):
    material, graph = new(code, "hair", rough=0.6)
    if graph:
        strand = graph.noise(_stretched(graph, (200.0, 22.0, 44.0)), 1.0, 4.0)
        _paint(graph, code, strand)
        _bump(graph, strand, (0.7, 0.006))
    return material
