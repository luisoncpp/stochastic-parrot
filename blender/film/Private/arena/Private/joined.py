"""Several meshes in one, keeping the order of their points, their materials and their shading."""

import bpy
import numpy as np


def points(mesh):
    flat = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", flat)
    return flat.reshape(-1, 3)


def joined(name, pieces):
    """pieces: (mesh, where its origin goes)."""
    spots, faces, slots, smooth, mats, base = [], [], [], [], [], 0
    for mesh, place in pieces:
        own = list(mesh.materials)
        mats += [m for m in own if m not in mats]
        spots.append(points(mesh) + np.array(place))
        faces += [[base + i for i in p.vertices] for p in mesh.polygons]
        slots += [mats.index(own[p.material_index]) for p in mesh.polygons]
        smooth += [p.use_smooth for p in mesh.polygons]
        base += len(mesh.vertices)
    made = bpy.data.meshes.new(name)
    made.from_pydata(np.vstack(spots).tolist(), [], faces)
    for material in mats:
        made.materials.append(material)
    made.polygons.foreach_set("material_index", slots)
    made.polygons.foreach_set("use_smooth", smooth)
    made.update()
    return made
