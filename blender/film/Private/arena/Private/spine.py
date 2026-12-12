"""How a back curls forward: a curve of even bend from the hips to the shoulders. numpy only."""

import numpy as np

LOW, LONG = 0.88, 0.5        # where the curve starts and how long it is


def bend(spots, curl):
    """Points carried by a back whose shoulders have tipped `curl` radians forward. Returns (points, how far the last one is tipped)."""
    s = spots[:, 2] - LOW
    inner, rest = np.clip(s, 0, LONG), np.clip(s - LONG, 0, None)
    curl = max(curl, 1e-6)   # the same curl for angle and radius, or an upright back loses its curved part
    angle = curl * inner / LONG
    radius = LONG / curl
    ahead = radius * (1 - np.cos(angle)) + rest * np.sin(angle)
    high = radius * np.sin(angle) + rest * np.cos(angle) + LOW + np.minimum(s, 0)
    y = spots[:, 1]
    return np.column_stack([spots[:, 0], y * np.cos(angle) - ahead, high + y * np.sin(angle)]), float(angle[-1])


def upper_part(mesh, spots):
    """Which points of a seated body are of its jacket and not of its legs: loose pieces that reach above the belt, and buttons."""
    parent = np.arange(len(spots))
    edges = np.empty(len(mesh.edges) * 2, dtype=np.int64)
    mesh.edges.foreach_get("vertices", edges)
    a, b = edges.reshape(-1, 2).T
    while True:
        least = np.minimum(parent[a], parent[b])
        before = parent.copy()
        np.minimum.at(parent, a, least)
        np.minimum.at(parent, b, least)
        parent = parent[parent]
        if (parent == before).all():
            break
    top, bottom = np.full(len(spots), -9.0), np.full(len(spots), 9.0)
    np.maximum.at(top, parent, spots[:, 2])
    np.minimum.at(bottom, parent, spots[:, 2])
    small = (top[parent] - bottom[parent] < 0.05) & (spots[:, 2] > 0.885) & (spots[:, 1] > -0.3)
    return (top[parent] > 1.0) | small
