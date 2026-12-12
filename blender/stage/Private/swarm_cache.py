"""The swarm in Blender: one vertex per drone, driven by a PC2 point cache, with the drone model instanced on it.

A cache instead of a simulation or a frame handler, so any frame can render on its own, in any chunk. Each colour of
the drone is its own object reading the same cache.
"""

import math
import struct

import bpy
import numpy as np

from . import drone_model
from .scene import add


def write_cache(path, positions, frames):
    first = positions(frames[0])
    header = struct.pack("<12siiffi", b"POINTCACHE2\0", 1, len(first), float(frames[0]), 1.0, len(frames))
    with open(path, "wb") as cache:
        cache.write(header)
        for frame in frames:
            cache.write(np.asarray(positions(frame), dtype="<f4").tobytes())


def _instancer(drone, size):
    """(node group, the instancing node)"""
    group = bpy.data.node_groups.new("drones_on_points", "GeometryNodeTree")
    group.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    group.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nodes = [group.nodes.new(kind) for kind in
             ("NodeGroupInput", "GeometryNodeInstanceOnPoints", "GeometryNodeObjectInfo", "NodeGroupOutput")]
    source, instance, info, output = nodes
    info.inputs["Object"].default_value = drone
    instance.inputs["Scale"].default_value = (size, size, size)
    group.links.new(source.outputs[0], instance.inputs["Points"])
    group.links.new(info.outputs["Geometry"], instance.inputs["Instance"])
    group.links.new(instance.outputs[0], output.inputs[0])
    return group, instance


def _key_attitude(instance, flight, frames):
    """Every drone of a swarm shares one attitude: the swarm's heading, and its bank per frame."""
    heading, bank = flight
    rotation = instance.inputs["Rotation"]
    for frame in frames:
        rotation.default_value = (math.radians(bank(frame)), 0.0, math.radians(heading))
        rotation.keyframe_insert("default_value", frame=frame)


class SwarmBuilder:
    def __init__(self, size, frames):
        self._size, self._frames = size, frames
        self._parts = [(add(f"source_{color}", mesh, color), color) for mesh, color in drone_model.parts()]
        for source, _ in self._parts:
            source.location = (0, 0, -500)

    def add(self, cache_path, start_positions, flight):
        for source, color in self._parts:
            mesh = bpy.data.meshes.new("swarm")
            mesh.from_pydata([tuple(map(float, p)) for p in start_positions], [], [])
            swarm = add(f"swarm_{color}", mesh, color)
            cache = swarm.modifiers.new("paths", "MESH_CACHE")
            cache.cache_format, cache.filepath = "PC2", cache_path
            cache.frame_start = float(self._frames[0])
            group, instance = _instancer(source, self._size)
            swarm.modifiers.new("instances", "NODES").node_group = group
            _key_attitude(instance, flight, self._frames)
