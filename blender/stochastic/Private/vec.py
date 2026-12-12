"""Small vector helpers. The bird faces -Y, stands on z = 0, and its own left is +X."""

import numpy as np

X = np.array([1.0, 0.0, 0.0])


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def cross(a, b):
    """Much faster than np.cross for single vectors."""
    return np.array([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]])


def mix(a, b, t):
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def mix_dir(a, b, t):
    """Great-circle blend of two directions."""
    a, b = unit(a), unit(b)
    angle = np.arccos(np.clip(a @ b, -1, 1))
    if angle < 1e-6:
        return a
    return (np.sin((1 - t) * angle) * a + np.sin(t * angle) * b) / np.sin(angle)


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def pad(knots):
    """The knots with a mirrored one added at each end, as Catmull-Rom needs."""
    knots = np.asarray(knots, float)
    return np.vstack([2 * knots[0] - knots[1], knots, 2 * knots[-1] - knots[-2]])


def catmull(knots, u):
    """Catmull-Rom through evenly spaced knots, u in 0..1."""
    return catmull_padded(pad(knots), u)


def catmull_padded(padded, u):
    """catmull() on knots already padded by pad(). u is one number, or an array for one row each."""
    place = np.clip(u, 0, 1) * (len(padded) - 3)
    i = np.minimum(np.asarray(place).astype(int), len(padded) - 4)
    t = (place - i)[..., None] if np.ndim(u) else place - i
    a, b, c, d = (padded[i + k] for k in range(4))
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)


def units(rows):
    """unit() of every row."""
    return rows / np.linalg.norm(rows, axis=-1, keepdims=True)


def crosses(a, b):
    """cross() of every pair of rows, with the same arithmetic."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return np.stack([a[..., 1] * b[..., 2] - a[..., 2] * b[..., 1], a[..., 2] * b[..., 0] - a[..., 0] * b[..., 2],
                     a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]], axis=-1)


def turn(axis, angle):
    """Rotation matrix about an axis."""
    x, y, z = unit(axis)
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k


def wobble(seed, amount):
    """Repeatable scatter in -amount..amount . Seed it with a place on the bird, never in the world, or it shimmers."""
    return amount * np.sin(12.9898 * seed[0] * 37 + 78.233 * seed[1] * 23 + 37.719 * seed[2] * 41)


def mirror(points):
    return np.asarray(points, float) * np.array([-1.0, 1.0, 1.0])
