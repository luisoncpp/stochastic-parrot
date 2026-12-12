"""The coronation happens at night: the windows' sky turns dark navy, the tree tops against it go black, and a few stars come out."""

import bpy

from ... import kit

SKY = ("#1A2350", "#04061A")                     # at the horizon, overhead
TREES = "#020306"
GLOW = 0.9
HORIZON, ZENITH = 1.5, 12.0                      # heights where the sky has its two colours


def _ramp(tree):
    """The sky's colour by height."""
    where = tree.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    split, scale, ramp = (tree.nodes.new(kind) for kind in ("ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeValToRGB"))
    tree.links.new(where, split.inputs[0])
    tree.links.new(split.outputs[2], scale.inputs[0])
    scale.inputs[1].default_value, scale.inputs[2].default_value = HORIZON, ZENITH
    tree.links.new(scale.outputs[0], ramp.inputs[0])
    for stop, code in zip(ramp.color_ramp.elements, SKY):
        stop.color = (*kit.rgb(code), 1)
    return _stars(tree, ramp.outputs[0], where)


def _stars(tree, sky, where):
    """Pin points of light over the sky: the cells of a fine Voronoi whose distance is almost zero."""
    cells, near, add = (tree.nodes.new(kind) for kind in ("ShaderNodeTexVoronoi", "ShaderNodeMapRange", "ShaderNodeMix"))
    cells.inputs["Scale"].default_value = 1.2
    tree.links.new(where, cells.inputs["Vector"])
    tree.links.new(cells.outputs["Distance"], near.inputs[0])
    near.inputs[1].default_value, near.inputs[2].default_value = 0.05, 0.0
    add.data_type, add.blend_type = "RGBA", "ADD"
    few, both = tree.nodes.new("ShaderNodeMath"), tree.nodes.new("ShaderNodeMath")
    few.operation, both.operation = "GREATER_THAN", "MULTIPLY"
    tree.links.new(cells.outputs["Color"], few.inputs[0])
    few.inputs[1].default_value = 0.72                          # one cell in a few has a star
    tree.links.new(near.outputs[0], both.inputs[0])
    tree.links.new(few.outputs[0], both.inputs[1])
    tree.links.new(both.outputs[0], add.inputs[0])
    tree.links.new(sky, add.inputs[6])
    add.inputs[7].default_value = (0.9, 0.92, 1.0, 1)
    return add.outputs[2]


def windows():
    """Repaints what is outside every window of the hall."""
    for material in [m for m in bpy.data.materials if "'outside'" in m.name and m.node_tree]:
        tree = material.node_tree
        layers = [n for n in tree.nodes if n.type == "MIX" and n.data_type == "RGBA"]
        for layer in layers:
            layer.inputs[6].default_value = (*kit.rgb(TREES), 1)
        sky = next((n for n in layers if not n.inputs[7].is_linked), None)
        if sky:
            tree.links.new(_ramp(tree), sky.inputs[7])
        shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
        shader.inputs["Emission Strength"].default_value = GLOW
