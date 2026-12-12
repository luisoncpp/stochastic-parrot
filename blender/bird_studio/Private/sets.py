"""Three bare rooms in the film's lighting states. Test stages for the bird, not the film's sets."""

import math
import random

import bpy
from mathutils import Vector


def _material(name, colour, roughness):
    material = bpy.data.materials.new(name)
    shader = next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Roughness"].default_value = roughness
    return material, shader


def _wood(name, colour):
    material, shader = _material(name, colour, 0.5)
    tree = material.node_tree
    place, grain = tree.nodes.new("ShaderNodeTexCoord"), tree.nodes.new("ShaderNodeTexBrick")
    grain.inputs["Color1"].default_value = (*colour, 1)
    grain.inputs["Color2"].default_value = (*(c * 0.62 for c in colour), 1)
    grain.inputs["Mortar"].default_value = (*(c * 0.12 for c in colour), 1)
    for key, value in (("Scale", 1.0), ("Brick Width", 2.2), ("Row Height", 0.16), ("Mortar Size", 0.004)):
        grain.inputs[key].default_value = value
    tree.links.new(place.outputs["Object"], grain.inputs["Vector"])
    tree.links.new(grain.outputs["Color"], shader.inputs["Base Color"])
    return material


def _glow(name, colour, strength):
    material, shader = _material(name, (0, 0, 0), 0.5)
    shader.inputs["Emission Color"].default_value = (*colour, 1)
    shader.inputs["Emission Strength"].default_value = strength
    return material


def _box(low, high, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=[(a + b) / 2 for a, b in zip(low, high)])
    thing = bpy.context.object
    thing.scale = [b - a for a, b in zip(low, high)]
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=True)
    thing.data.materials.append(material)
    return thing


def _aim(thing, target):
    thing.rotation_euler = (Vector(target) - thing.location).to_track_quat("-Z", "Y").to_euler()


def _lamp(kind, spot, look):
    """spot: location and target. look: energy, colour, size."""
    (location, target), (energy, colour, size) = spot, look
    data = bpy.data.lights.new(kind.lower(), kind)
    data.energy, data.color = energy, colour
    if kind == "AREA":
        data.size = size
    if kind == "SPOT":
        data.spot_size, data.spot_blend, data.shadow_soft_size = math.radians(size), 0.5, 0.25
    thing = bpy.data.objects.new(kind.lower(), data)
    thing.location = location
    bpy.context.scene.collection.objects.link(thing)
    _aim(thing, target)
    return thing


def _world(colour):
    world = bpy.data.worlds.new("air")
    bpy.context.scene.world = world
    background = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    background.inputs[0].default_value = (*colour, 1)


def _hall():
    """Golden hour through tall windows on the bird's right."""
    _world((0.2, 0.15, 0.1))
    _box((-9, -9, -0.1), (9, 4.5, 0), _wood("boards", (0.36, 0.16, 0.06)))
    panel = _wood("panelling", (0.16, 0.075, 0.032))
    for i in range(18):
        _box((-9 + i, 4.4, 0), (-8.04 + i, 4.52, 6), panel)
        _box((7.0, -9 + i, 0), (7.1, -8.04 + i, 6), panel)
        _box((-7.1, -9 + i, 0), (-7.0, -8.04 + i, 6), panel)
        _box((-9 + i, -8.1, 0), (-8.04 + i, -8.0, 6), panel)
    _lamp("AREA", ((-4.2, -3.2, 3.6), (0, 0, 0.9)), (420, (1.0, 0.72, 0.42), 1.6))
    _lamp("AREA", ((4.5, -1.5, 3.0), (0, 0, 1.0)), (70, (0.65, 0.78, 1.0), 2.5))
    _lamp("AREA", ((2.2, 3.0, 3.8), (0, 0, 1.2)), (150, (1.0, 0.82, 0.6), 1.2))


def _city():
    dark, _ = _material("tower", (0.02, 0.022, 0.05), 0.7)
    tints = [((1.0, 0.62, 0.28), 2.6), ((0.55, 0.5, 1.0), 2.2), ((0.95, 0.4, 0.55), 2.0)]
    lit = [_glow(f"pane_{i}", *tint) for i, tint in enumerate(tints)]
    dice = random.Random(5)
    for i in range(26):
        x, y, top = -34 + i * 2.7, dice.uniform(20, 42), dice.uniform(4, 17)
        _box((x, y, -20), (x + 2.3, y + 2, top), dark)
        for _ in range(16):
            px, pz = x + 0.25 + dice.randrange(4) * 0.5, top - 0.7 - dice.randrange(18) * 0.8
            _box((px, y - 0.03, pz), (px + 0.28, y, pz + 0.45), dice.choice(lit))


def _night():
    """C4: a tall window behind him, the neon city outside, one cold lamp inside."""
    _world((0.02, 0.022, 0.055))
    wall, _ = _material("wall", (0.035, 0.03, 0.05), 0.75)
    _box((-9, -9, -0.1), (9, 1.6, 0), _wood("boards", (0.07, 0.045, 0.04)))
    _box((-9, 1.5, 0), (9, 1.8, 0.35), wall)
    for x in (-4.6, -2.3, 0.0, 2.3, 4.6):
        _box((x - 0.05, 1.6, 0.35), (x + 0.05, 1.72, 8), wall)
    _box((-9, 1.6, 4.4), (9, 1.72, 4.5), wall)
    _city()
    _lamp("AREA", ((-3.8, 1.4, 4.4), (0, 0, 1.3)), (420, (0.5, 0.45, 1.0), 1.6))
    _lamp("AREA", ((3.8, 1.4, 4.0), (0, 0, 1.3)), (320, (1.0, 0.5, 0.65), 1.6))
    _lamp("AREA", ((-2.8, -4.0, 2.2), (0, 0, 1.3)), (90, (0.55, 0.7, 1.0), 0.8))


def _throne():
    """One warm spotlight in the dark hall, a dim cold bounce from the rows."""
    _world((0.006, 0.006, 0.012))
    _box((-9, -9, -0.1), (9, 4.5, 0), _wood("boards", (0.07, 0.04, 0.03)))
    row = _wood("rows", (0.05, 0.03, 0.025))
    for i in range(7):
        _box((-9, 3.0 + i * 0.7, 0), (9, 3.6 + i * 0.7, 0.45 + i * 0.5), row)
    _lamp("SPOT", ((-1.7, -2.3, 4.6), (0, 0, 1.3)), (900, (1.0, 0.78, 0.5), 34))
    _lamp("AREA", ((2.6, 1.8, 2.8), (0, 0, 1.4)), (95, (0.45, 0.5, 1.0), 1.2))
    _lamp("SPOT", ((-3.5, 1.0, 5.5), (-1.0, 6.5, 2.0)), (700, (0.5, 0.45, 0.8), 70))
    _lamp("AREA", ((1.6, -3.4, 1.6), (0, 0, 1.4)), (34, (0.75, 0.72, 1.0), 1.0))


SETS = {"hall": _hall, "night": _night, "throne": _throne}
