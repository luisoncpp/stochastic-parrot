"""Measures an open shot: world-space points of named objects, distances between things, what lies under a thing."""

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def named(*starts):
    return [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(starts) and not o.hide_render]


def points(things):
    rows = []
    for thing in things:
        flat = np.empty(len(thing.data.vertices) * 3)
        thing.data.vertices.foreach_get("co", flat)
        local = np.column_stack([flat.reshape(-1, 3), np.ones(len(flat) // 3)])
        rows.append((local @ np.array(thing.matrix_world).T)[:, :3])
    return np.vstack(rows) if rows else np.empty((0, 3))


def _tree(thing):
    place = thing.matrix_world
    return BVHTree.FromPolygons([place @ v.co for v in thing.data.vertices], [tuple(p.vertices) for p in thing.data.polygons])


def gap(some, others):
    """Smallest distance from the points of `some` to the faces of `others`. Infinite when either is missing."""
    best = float("inf")
    spots = points(some)
    for other in others:
        tree = _tree(other)
        for spot in spots:
            hit = tree.find_nearest(Vector(spot))
            if hit[0] is not None:
                best = min(best, hit[3])
    return best


def drop(spot, supports):
    """How far `spot` is from the nearest surface straight below it, or up to 3 cm above it."""
    best = float("inf")
    for other in supports:
        hit = _tree(other).ray_cast(Vector((*spot[:2], spot[2] + 0.03)), Vector((0, 0, -1)))
        if hit[0] is not None:
            best = min(best, abs(hit[3] - 0.03))
    return best


def crossing(some, others):
    """Names of pairs of things whose surfaces cut each other."""
    trees = [(o.name, _tree(o)) for o in others]
    return [(one.name, name) for one in some for name, tree in trees if _tree(one).overlap(tree)]


def lowest(things):
    spots = points(things)
    return spots[spots[:, 2].argmin()]


def shown_people():
    return [o for o in bpy.data.objects if o.name.startswith(("head", "crowd_head")) and not o.hide_render]


def images_on(thing):
    return [n.image for slot in thing.material_slots for n in slot.material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]


def length(things):
    """How long things are along their longest way."""
    spots = points(things)
    spots = spots - spots.mean(axis=0)
    along = np.linalg.svd(spots, full_matrices=False)[2][0]
    return float(np.ptp(spots @ along))


def thickness(things):
    """How thick things are across their thinnest way."""
    spots = points(things)
    return float(np.linalg.svd(spots - spots.mean(axis=0), compute_uv=False)[-1] / len(spots) ** 0.5)


def in_frame(thing):
    """Whether any point of a thing is inside the camera's picture."""
    scene = bpy.context.scene
    for spot in points([thing]):
        x, y, z = world_to_camera_view(scene, scene.camera, Vector(spot))
        if 0 <= x <= 1 and 0 <= y <= 1 and z > 0:
            return True
    return False


def meshes():
    return [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render]




def part_of(thing, root):
    while thing is not None:
        if thing == root:
            return True
        thing = thing.parent
    return False


def root_of(thing):
    while thing.parent is not None:
        thing = thing.parent
    return thing


def people():
    """Roots of the acting people that are shown. Linked crowds are not among them."""
    return sorted({root_of(o) for o in named("body_")}, key=lambda o: o.name)


def hands_of(root):
    return [o for o in named("hand_") if part_of(o, root)]


def centre(thing):
    return points([thing]).mean(axis=0)


def on_screen(spot):
    """(x, y, depth) of a point in the picture, 0 to 1 from the bottom left."""
    return tuple(world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(spot)))


def first_hit(x, y):
    """The name of the first thing the lens sees at a picture point."""
    scene = bpy.context.scene
    camera = scene.camera
    top_right, bottom_right, bottom_left, top_left = camera.data.view_frame(scene=scene)
    spot = camera.matrix_world @ (bottom_left + (bottom_right - bottom_left) * x + (top_left - bottom_left) * y)
    eye = camera.matrix_world.translation
    hit, _, _, _, thing, _ = scene.ray_cast(bpy.context.evaluated_depsgraph_get(), eye, (spot - eye).normalized())
    return thing.name if hit else ""


def surprises(at, frames, forgiven=()):
    """Things that appear, vanish or leap while in the picture: (frame, name, what)."""
    found, before = [], {}
    for frame in frames:
        at(frame)
        now = {o.name: (o.hide_render, o.matrix_world.translation.copy()) for o in bpy.data.objects if o.type == "MESH"}
        for name, (gone, spot) in now.items():
            if name not in before or name.startswith(forgiven):
                continue
            was_gone, was = before[name]
            if gone != was_gone and in_frame(bpy.data.objects[name]):
                found.append((frame, name, "appears or vanishes"))
            elif not gone and (spot - was).length > 0.45 and in_frame(bpy.data.objects[name]):
                found.append((frame, name, "leaps"))
        before = now
    return found


def bird():
    """The root of the bird."""
    return root_of(named("torso")[0])


def bird_parts(*starts):
    """Parts of the bird by name. People have heads and bodies too."""
    root = bird()
    return [o for o in named(*starts) if part_of(o, root)]
