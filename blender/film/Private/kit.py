"""Materials, lamps and object helpers every set and prop uses."""

import math

import bpy
from mathutils import Vector

_cache = {}


def forget():
    """Call after the file is emptied: cached materials died with it."""
    _cache.clear()


def rgb(code):
    """Linear colour from '#RRGGBB'."""
    values = [int(code[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values)


def shader_of(material):
    return next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def mat(code, glow=0.0, **finish):
    """Cached material. finish: rough, metal, alpha, key (to get one of its own)."""
    key = (code, glow, *sorted(finish.items()))
    if key in _cache:
        return _cache[key]
    material = bpy.data.materials.new(str(key))
    shader = shader_of(material)
    shader.inputs["Base Color"].default_value = (*((0, 0, 0) if glow else rgb(code)), 1)
    shader.inputs["Roughness"].default_value = finish.get("rough", 0.6)
    shader.inputs["Metallic"].default_value = finish.get("metal", 0.0)
    shader.inputs["Alpha"].default_value = finish.get("alpha", 1.0)
    shader.inputs["Emission Color"].default_value = (*rgb(code), 1)
    shader.inputs["Emission Strength"].default_value = glow
    if finish.get("alpha", 1.0) < 1:
        material.surface_render_method = "BLENDED"
    _cache[key] = material
    return material


def glow_level(material, level):
    shader_of(material).inputs["Emission Strength"].default_value = level


def see_through(material, alpha):
    shader_of(material).inputs["Alpha"].default_value = alpha


def wood(code):
    from . import finish  # finish builds on this module
    return finish.wood(code)


def brass():
    return mat("#D9A441", rough=0.22, metal=1.0)


def add(data, at=(0, 0, 0)):
    thing = bpy.data.objects.new(data.name if data else "empty", data)
    thing.location = at
    bpy.context.scene.collection.objects.link(thing)
    return thing


def lamp(kind, spot, look):
    """spot: (location, target). look: (watts, colour code, size in metres or cone degrees)."""
    (location, target), (watts, code, size) = spot, look
    data = bpy.data.lights.new(kind, kind)
    data.energy, data.color = watts, rgb(code)
    if kind == "AREA":
        data.size = size
    if kind == "SPOT":
        data.spot_size, data.spot_blend, data.shadow_soft_size = math.radians(size), 0.4, 0.15
    if kind == "SUN":
        data.angle = math.radians(size)
    if kind == "POINT":
        data.shadow_soft_size = size
    thing = add(data, location)
    thing.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    return thing
