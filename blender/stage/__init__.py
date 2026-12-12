"""Grey blocking in Blender. Public interface: build a take's .blend from its pure path functions."""

import math
import os

import bpy

from .Private import hero as _hero
from .Private import scene as _scene
from .Private import swarm_cache as _swarm_cache


def _add_moon(take):
    radius = take.MOON_DISTANCE * math.tan(math.radians(take.MOON_HALF_ANGLE))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=radius, location=tuple(take.MOON_CENTRE))
    moon = bpy.context.object
    moon.name, moon.color = "moon", (*_scene.COLORS["moon"], 1.0)


def _add_swarms(take, blend_path, frames):
    builder = _swarm_cache.SwarmBuilder(take.DRONE_SIZE, frames)
    for name, (part, bank) in take.SWARMS.items():
        cache_path = f"{os.path.splitext(blend_path)[0]}_{name}.pc2"
        _swarm_cache.write_cache(cache_path, lambda frame, p=part: take.swarm_positions(frame)[p], frames)
        start = take.swarm_positions(frames[0])[part]
        builder.add("//" + os.path.basename(cache_path), start, (take.SWARM_HEADING, bank))


def build(take, blend_path):
    """Writes blend_path, plus one point cache per swarm beside it."""
    frames = list(range(take.START, take.END))
    _scene.configure(_scene.reset(), frames)
    for name, low, high, color in take.BOXES:
        _scene.add_box(name, (low, high), color)
    for name, size, color in take.PARTS:
        thing = _scene.add(name, _scene.box_mesh(size), color)
        _scene.key_location(thing, lambda frame, n=name: take.part_position(n, frame), frames)
    _add_moon(take)
    _hero.add_hero(take.hero_position, frames)
    _add_swarms(take, blend_path, frames)
    _scene.add_camera(take, frames)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
