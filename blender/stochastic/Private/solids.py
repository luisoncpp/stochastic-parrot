"""Points and faces of the bird's solid parts. Plain data, no bpy."""

import numpy as np

from .parts import Ball, Shell

RING = 28
ROWS, COLUMNS = 33, 48


def _unit_rows(v):
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def _tube(rows, columns):
    """Quads round a grid that closes on itself sideways."""
    grid = np.arange(rows * columns).reshape(rows, columns)
    following = np.roll(grid, -1, axis=1)
    return np.stack([grid[:-1], following[:-1], following[1:], grid[1:]], axis=-1).reshape(-1, 4).tolist()


def _sweep(sweep):
    centres, count = sweep.centres, len(sweep.centres)
    angles = np.linspace(0, 2 * np.pi, RING, endpoint=False)
    tangents = _unit_rows(np.gradient(centres, axis=0))
    ahead = _unit_rows(np.cross(np.broadcast_to(sweep.side, centres.shape), tangents))
    across = np.cross(tangents, ahead)
    sides = sweep.radii[:, :1, None] * np.sin(angles)[None, :, None] * across[:, None]
    fronts = sweep.radii[:, 1:, None] * np.cos(angles)[None, :, None] * ahead[:, None]
    caps = [list(range(RING))[::-1], list(range((count - 1) * RING, count * RING))]
    return (centres[:, None] + sides + fronts).reshape(-1, 3), _tube(count, RING) + caps


def _ball(ball):
    polar, around = np.meshgrid(np.linspace(0, np.pi, ROWS), np.linspace(0, 2 * np.pi, COLUMNS, False), indexing="ij")
    sphere = np.stack([np.sin(polar) * np.cos(around), np.sin(polar) * np.sin(around), np.cos(polar)], axis=-1)
    return ball.centre + sphere.reshape(-1, 3) @ ball.axes.T, _tube(ROWS, COLUMNS)


def arrays(part):
    if isinstance(part, Shell):
        return part.points, part.faces.tolist()
    return _ball(part) if isinstance(part, Ball) else _sweep(part)
