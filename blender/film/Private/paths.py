"""Geometry of tubes: frames carried along a path, and domed ends. Plain vectors, no meshes."""

import math

from mathutils import Vector


def frames(spots):
    """(side, up) at every point of a path, carried along it so the cross-section never flips."""
    last = len(spots) - 1
    ways = [(spots[min(i + 1, last)] - spots[max(i - 1, 0)]).normalized() for i in range(last + 1)]
    side = ways[0].cross(Vector((0, 0, 1)) if abs(ways[0].z) < 0.9 else Vector((1, 0, 0))).normalized()
    made = []
    for before, way in zip([ways[0], *ways], ways):
        side = before.rotation_difference(way) @ side
        side = (side - way * side.dot(way)).normalized()
        made.append((side, side.cross(way)))
    return made


def _cap(end, inner, radius):
    out, steps = (end - inner).normalized(), [k * math.pi / 10 for k in range(1, 6)]
    return [(end + out * radius * math.sin(a), radius * max(math.cos(a), 0.02)) for a in steps]


def domed(spots, radii):
    """The path with half a sphere of extra points at both ends. Returns (points, radii)."""
    head, tail = _cap(spots[0], spots[1], radii[0])[::-1], _cap(spots[-1], spots[-2], radii[-1])
    made = [*head, *zip(spots, radii), *tail]
    return [p for p, _ in made], [r for _, r in made]


def ring(centre, axes, radius, count=16):
    """Points round a centre. axes: (side, up)."""
    side, up = axes
    return [centre + (side * math.cos(a) + up * math.sin(a)) * radius for a in (2 * math.pi * k / count for k in range(count))]
