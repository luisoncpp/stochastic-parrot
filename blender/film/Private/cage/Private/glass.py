"""The pane's glass: clear straight on, mirrors at a slant, a real reflection when the pane has a mirror (a planar probe)."""

import bpy

from ... import kit


def material():
    glass = bpy.data.materials.get("cage_glass")
    if glass:
        return glass
    glass = bpy.data.materials.new("cage_glass")
    tree = glass.node_tree
    tree.nodes.clear()
    clear, shine, mix, out, rim = (tree.nodes.new(kind) for kind in (
        "ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeMixShader", "ShaderNodeOutputMaterial", "ShaderNodeFresnel"))
    clear.inputs[0].default_value = (0.94, 0.97, 0.96, 1)
    shine.inputs["Roughness"].default_value = 0.02
    rim.inputs["IOR"].default_value = 1.5
    for start, end in ((rim.outputs[0], mix.inputs[0]), (clear.outputs[0], mix.inputs[1]), (shine.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])):
        tree.links.new(start, end)
    glass.surface_render_method = "BLENDED"
    return glass


def probe(size):
    """A planar probe of a pane facing -Y, so that it mirrors what stands before it."""
    data = bpy.data.lightprobes.new("cage_mirror", "PLANE")
    data.influence_distance = 0.1
    thing = kit.add(data)
    thing.scale, thing.rotation_euler = (size[0] / 2, size[1] / 2, 1), (1.5707963, 0, 0)
    return thing
