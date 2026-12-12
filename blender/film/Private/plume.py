"""K5: his three crest feathers rise one by one through the crown. Each starts rolled up like a fern on the skull, inside the gold ring, and unrolls.

The pose has one value for the whole crest, so the bird is posed with it at full height and the feathers' own points are bent again here.
"""

import math

import bpy
import numpy as np
import stochastic

COUNT = 3                                   # the crest is the last three feathers of the head: left, right, middle
COIL = (0.034, 0.02)                        # radii of the roll, at its root's end and at its tip (model's metres)
NARROW = 0.5                                # how narrow a rolled feather is, against itself unrolled
SIDES = (-1.0, 1.0, -1.0)                   # which way each one rolls: forward or back, so that they don't lie in each other


class Crest:
    def __init__(self, pose):
        """pose: any pose with crest=1. The feathers stand as they do in it."""
        self._feathers = stochastic.anatomy(pose)[0]["head"][-COUNT:]

    def bend(self, mesh, shares):
        """Writes the crest's points into the head's mesh, just posed at full height. shares: per feather, 0 rolled up, 1 standing."""
        flat = np.empty(len(mesh.vertices) * 3, np.float32)
        mesh.vertices.foreach_get("co", flat)
        points = flat.reshape(-1, 3)
        each = 2 * 22 * 7
        for k, (feather, share) in enumerate(zip(self._feathers, shares)):
            span = slice(len(points) - each * (COUNT - k), len(points) - each * (COUNT - k - 1))
            points[span] = _rolled(feather, points[span], (share, SIDES[k]))
        mesh.vertices.foreach_set("co", points.ravel())
        mesh.update()


def axes_of(feather):
    along = feather.along / np.linalg.norm(feather.along)
    side = np.cross(along, feather.up)
    side /= np.linalg.norm(side)
    return along, side, np.cross(side, along)


def _flat(feather, points):
    """Undoes the feather's own curl: (how far along it, across, off its surface)."""
    along, side, up = axes_of(feather)
    local = points - feather.root
    radius = feather.length / feather.curl
    x, y = local @ along, radius - local @ up
    return radius * np.arctan2(x, y), local @ side, radius - np.hypot(x, y)


def _spine(feather, share, way):
    """Fine steps along the feather: (distances, places along, places up, angles). The part that hasn't unrolled yet is a spiral."""
    d = np.linspace(0, feather.length, 400)
    front = feather.length * (share * 1.1 - 0.05)
    rolled = 1 / (1 + np.exp(-(d - front) / (0.02 * feather.length)))
    if share >= 1:
        rolled = rolled * 0
    tight = np.interp(d, (0, feather.length), COIL)
    sway = 0.9 * way * math.sin(math.pi * min(max(share, 0), 1)) * (1 - rolled)
    angle = np.cumsum((way * rolled / tight + (1 - rolled) * feather.curl / feather.length + sway / feather.length)) * (d[1] - d[0])
    step = d[1] - d[0]
    return d, np.cumsum(np.cos(angle)) * step, np.cumsum(np.sin(angle)) * step, angle


def _rolled(feather, points, how):
    share, way = how
    if share >= 1:
        return points
    s, across, off = _flat(feather, points)
    d, ahead, rise, angle = _spine(feather, share, way)
    along, side, up = axes_of(feather)
    turn = np.interp(s, d, angle)
    x, y = np.interp(s, d, ahead) - np.sin(turn) * off, np.interp(s, d, rise) + np.cos(turn) * off
    wide = NARROW + (1 - NARROW) * min(max(share * 1.6 - 0.2, 0.0), 1.0)
    return feather.root + x[:, None] * along + y[:, None] * up + (across * wide)[:, None] * side


def mesh_of(root):
    """The bird's own head of feathers: people have heads too."""
    return next(o for o in root.children if o.name.startswith("head") and len(o.data.vertices) > 5000).data


def points_of(root):
    """The crest's points in the world, one array per feather. For tests."""
    bpy.context.view_layer.update()
    holder = next(o for o in root.children if o.name.startswith("head") and len(o.data.vertices) > 5000)
    spots = np.array([holder.matrix_world @ v.co for v in holder.data.vertices[-COUNT * 308:]])
    return np.split(spots, COUNT)
