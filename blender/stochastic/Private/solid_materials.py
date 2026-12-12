"""Beak, eyes, legs, the skin under the plumage, and what he wears."""

import bpy

from . import palette
from .feather_material import Graph

# material: roughness, coat, metal, noise scale, bump strength
FINISH = {
    "skin": (0.9, 0.0, 0, 40, 0.1), "beak": (0.3, 0.3, 0, 9, 0.02), "beak_low": (0.38, 0.2, 0, 9, 0.02),
    "cere": (0.6, 0.0, 0, 130, 0.3), "eye": (0.04, 1.0, 0, 1, 0.0), "lid": (0.5, 0.1, 0, 160, 0.25),
    "leg": (0.62, 0.0, 0, 120, 0.6), "claw": (0.25, 0.4, 0, 30, 0.05), "mouth": (0.35, 0.4, 0, 60, 0.1),
    "tongue": (0.4, 0.3, 0, 90, 0.2), "gold": (0.38, 0.0, 1, 24, 0.08),
    "ribbon": (0.75, 0.0, 0, 400, 0.2),
    "chalk": (0.95, 0.0, 0, 300, 0.3),
}
SHADE = {"chalk": 0.9, "eye": 1.0}  # how dark the grain goes


def _texture(graph, kind, scale):
    place = graph.tree.nodes.new("ShaderNodeTexCoord")
    node = graph.tree.nodes.new("ShaderNodeTexVoronoi" if kind == "leg" else "ShaderNodeTexNoise")
    graph.tree.links.new(place.outputs["Generated"], node.inputs["Vector"])
    node.inputs["Scale"].default_value = scale
    return node.outputs["Distance" if kind == "leg" else 0]


def _base(graph, kind):
    if kind == "skin":
        early, late = ((*palette.linear(code), 1) for code in palette.SKIN)
        return graph.mix(graph.darkness(), early, late)
    return (*palette.linear(palette.SOLIDS[kind]), 1)


def make(kind):
    material = bpy.data.materials.new(kind)
    graph = Graph(material)
    roughness, coat, metal, scale, strength = FINISH[kind]
    grain, base = _texture(graph, kind, scale), _base(graph, kind)
    if kind != "skin":
        shade = tuple(c * SHADE.get(kind, 0.68) for c in base[:3]) + (1,)
        base = graph.mix(graph.ramp(grain, 0.35, 0.7), shade, base)
    for name, value in (("Base Color", base), ("Roughness", roughness), ("Coat Weight", coat), ("Metallic", metal)):
        graph.set(name, value)
    if strength:
        graph.bump(grain, strength)
    return material
