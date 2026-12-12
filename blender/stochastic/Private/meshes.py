"""bpy meshes for the bird's feathers and solids."""

import bpy
import numpy as np

from . import feather_mesh, palette, solids

GOLD_EDGED = ("back", "shoulder", "covert", "flight", "inner", "under", "tail", "ruff", "bib", "breast", "crest")
PALE_EDGED = ("bib", "breast", "belly")


def _add(name, shape, material):
    points, faces = shape
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points.tolist(), [], faces)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.materials.append(material)
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(thing)
    return thing


def _colours(feathers, choice):
    """One linear rgba per feather, each a little lighter or darker than its neighbours."""
    jitter = np.random.default_rng(7).uniform(0.84, 1.16, len(feathers))
    plain = np.array([palette.linear(palette.TONES[f.tone][choice]) for f in feathers])
    return np.column_stack([plain * jitter[:, None], np.ones(len(feathers))])


def _point_attribute(mesh, name, values):
    values = np.asarray(values, float)
    kind = "FLOAT_COLOR" if values.ndim == 2 else "FLOAT"
    layer = mesh.attributes.new(name, kind, "POINT")
    layer.data.foreach_set("color" if values.ndim == 2 else "value", values.ravel())


def add_feathers(name, feathers, material):
    points, faces, uv, owners = feather_mesh.build(feathers)
    thing = _add(name, (points, faces.tolist()), material)
    mesh, lengths = thing.data, np.array([f.length for f in feathers])
    _point_attribute(mesh, "early", _colours(feathers, 0)[owners])
    _point_attribute(mesh, "late", _colours(feathers, 1)[owners])
    _point_attribute(mesh, "run", uv[:, 1] * lengths[owners])
    for label, tones in (("gold", GOLD_EDGED), ("pale", PALE_EDGED)):
        _point_attribute(mesh, label, np.array([float(f.tone in tones) for f in feathers])[owners])
    loops = np.empty(len(mesh.loops), int)
    mesh.loops.foreach_get("vertex_index", loops)
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", uv[loops].ravel())
    return thing


def add_solid(part, material):
    thing = _add(part.name, solids.arrays(part), material)
    thing.data.validate()
    return thing


def move(thing, points):
    """Same mesh, new places: every colour and face stays."""
    thing.data.vertices.foreach_set("co", np.asarray(points, np.float32).ravel())
    thing.data.update()
