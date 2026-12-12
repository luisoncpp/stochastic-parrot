"""L4's eyes: the caged professor reflected in both, and the slits that stay when every light goes out."""

import os

import bpy
import numpy as np
from mathutils import Vector

from . import kit, pictures, shaders

ROWS, COLUMNS = 33, 48                         # of the bird's ball meshes
PART = (range(7, 26), range(3, 22))            # the part of the lens the reflection lies on: rows from the top, columns round the front
LEVEL = 0.42                                   # the slits' own light once everything is out: his eyes' colour the frame before


def _lens(name):
    return next(o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(name))


def _looks():
    material = bpy.data.materials.new("l4_reflection")
    material.surface_render_method = "BLENDED"
    graph = shaders.Graph(material)
    node = graph.tree.nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(pictures.path_of("finale", "l4", "caged.png"), check_existing=True)
    graph.tree.links.new(graph.tree.nodes.new("ShaderNodeUVMap").outputs[0], node.inputs["Vector"])
    graph.tree.links.new(node.outputs["Color"], graph.shader.inputs["Base Color"])
    graph.tree.links.new(node.outputs["Alpha"], graph.shader.inputs["Alpha"])
    graph.shader.inputs["Roughness"].default_value = 0.1
    return material


def _patch(material):
    rows, columns = len(PART[0]), len(PART[1])
    faces = [(r * columns + c, (r + 1) * columns + c, (r + 1) * columns + c + 1, r * columns + c + 1) for r in range(rows - 1) for c in range(columns - 1)]
    mesh = bpy.data.meshes.new("l4_reflection")
    mesh.from_pydata([(0, 0, 0)] * (rows * columns), [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        r, c = divmod(loop.vertex_index, columns)
        across, high = np.cos(2 * np.pi * PART[1][c] / COLUMNS), np.cos(np.pi * PART[0][r] / (ROWS - 1))
        layer.data[loop.index].uv = (0.5 + 0.5 * across / 0.93, 0.5 + 0.5 * high / 0.8)
    mesh.materials.append(material)
    return kit.add(mesh)


class Eyes:
    def __init__(self):
        """Once the bird exists."""
        self.lenses = [_lens("eye_1"), _lens("eye_-1")]
        self.patches = []
        if os.path.exists(pictures.path_of("finale", "l4", "caged.png")):
            material = _looks()
            self.patches = [_patch(material) for _ in self.lenses]
        self._shader = kit.shader_of(self.lenses[0].material_slots[0].material)
        self._shader.inputs["Emission Color"].default_value = (*kit.rgb("#E9A93C"), 1)

    def _points(self, lens):
        flat = np.empty(len(lens.data.vertices) * 3)
        lens.data.vertices.foreach_get("co", flat)
        return flat.reshape(-1, 3)

    def middle(self):
        """World point between the two eyes."""
        bpy.context.view_layer.update()
        spots = [lens.matrix_world @ Vector(self._points(lens).mean(axis=0)) for lens in self.lenses]
        return (spots[0] + spots[1]) / 2

    def show(self, lit):
        """lit: False when every light is out, and only the slits give any."""
        self._shader.inputs["Emission Strength"].default_value = 0.0 if lit else LEVEL
        bpy.context.view_layer.update()
        for lens, patch in zip(self.lenses, self.patches):
            points = self._points(lens)
            chosen = points[[r * COLUMNS + c for r in PART[0] for c in PART[1]]]
            middle = points.mean(axis=0)
            patch.data.vertices.foreach_set("co", (middle + 1.015 * (chosen - middle)).ravel())
            patch.data.update()
            patch.matrix_world, patch.hide_render = lens.matrix_world.copy(), not lit
