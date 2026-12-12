"""Turns feathers into one mesh's arrays: thin closed blades cut to the SVG outline.
Feathers of one outline and row count are built together, as arrays: a pose has about 2000 of them."""

import functools

import numpy as np

from . import outlines, vec

COLUMNS = 7
SHARE = np.linspace(-1, 1, COLUMNS)
THICKNESS = 0.0022
OUTLINES = outlines.load()


@functools.lru_cache(maxsize=None)
def _profile(kind, rows):
    """Shares of the length, closer near the tip, and the (left, right) edges and shaft there for a width of 1."""
    t = 1 - (1 - np.linspace(0, 1, rows))**1.6
    left, right = (np.interp(t, np.linspace(0, 1, 101), edge) for edge in OUTLINES[kind].T)
    shaft = (left + right) / 2 * vec.ease((t - 0.75) / 0.25)  # off centre, it bends to meet the tip
    return t, left, right, shaft


def _rows(feather):
    return 10 if feather.length < 0.25 else 22


def _values(group, name):
    return np.array([getattr(feather, name) for feather in group], float)


def _sections(group, rows):
    """(across, lift) of every point of every feather: (feathers, rows, columns). Columns run from one edge to the other."""
    t, left, right, shaft = _profile(group[0].kind, rows)
    flip = np.array([feather.flip for feather in group])[:, None]
    left, right, shaft = np.where(flip, -right, left), np.where(flip, -left, right), np.where(flip, -shaft, shaft)
    toward_edge = np.where(SHARE < 0, SHARE * (shaft - left)[..., None], SHARE * (right - shaft)[..., None])
    belly = (right - left) * np.sin(np.minimum(t * 3, 1) * np.pi / 2)
    width = _values(group, "width")
    lift = (_values(group, "arch") * width * 0.5)[:, None, None] * belly[..., None] * (1 - SHARE**2)
    return (shaft[..., None] + toward_edge) * width[:, None, None], lift


def _spines(group, t):
    """Arcs of `curl` radians: positions along and up, and the local turns, (feathers, rows) each."""
    curl, length = _values(group, "curl"), _values(group, "length")
    straight = (np.abs(curl) < 1e-4)[:, None]
    angle = np.where(straight, 0.0 * t, curl[:, None] * t)
    radius = (length / np.where(straight[:, 0], 1.0, curl))[:, None]
    ahead = np.where(straight, length[:, None] * t, radius * np.sin(angle))
    return ahead, np.where(straight, 0.0 * t, radius * (1 - np.cos(angle))), angle


def _blades(group):
    """Both sheets of every feather in a group of one outline and row count: (feathers, points, 3)."""
    rows = _rows(group[0])
    along = vec.units(np.array([feather.along for feather in group], float))
    side = vec.units(vec.crosses(along, np.array([feather.up for feather in group], float)))
    up = vec.crosses(side, along)
    ahead, rise, angle = _spines(group, _profile(group[0].kind, rows)[0])
    local_up = np.cos(angle)[..., None] * up[:, None] - np.sin(angle)[..., None] * along[:, None]
    across, lift = _sections(group, rows)
    roots = np.array([feather.root for feather in group], float)
    spine = roots[:, None] + ahead[..., None] * along[:, None] + rise[..., None] * up[:, None]
    middle = spine[:, :, None] + across[..., None] * side[:, None, None] + lift[..., None] * local_up[:, :, None]
    half = local_up[:, :, None] * THICKNESS / 2
    sheets = np.stack([middle + half, middle - half], axis=1).reshape(len(group), -1, 3)
    sheets[..., 2] = np.maximum(sheets[..., 2], _values(group, "floor")[:, None])
    return sheets


@functools.lru_cache(maxsize=None)
def _uv(kind, rows):
    """(share, t) of every point of both sheets."""
    t = _profile(kind, rows)[0]
    uv = np.stack([np.broadcast_to(SHARE, (rows, COLUMNS)), np.broadcast_to(t[:, None], (rows, COLUMNS))], axis=-1)
    return np.concatenate([uv, uv]).reshape(-1, 2)


@functools.lru_cache(maxsize=None)
def _faces(rows):
    """Top, bottom and rim of a blade whose bottom sheet follows its top sheet."""
    grid = np.arange(rows * COLUMNS).reshape(rows, COLUMNS)
    top = np.stack([grid[:-1, :-1], grid[:-1, 1:], grid[1:, 1:], grid[1:, :-1]], axis=-1).reshape(-1, 4)
    bottom = top[:, ::-1] + rows * COLUMNS
    rim = np.concatenate([grid[0, :-1], grid[:-1, -1], grid[-1, :0:-1], grid[:0:-1, 0]])
    after = np.roll(rim, -1)
    wall = np.column_stack([after, rim, rim + rows * COLUMNS, after + rows * COLUMNS])
    return np.vstack([top, bottom, wall])


def build(feathers):
    """points, faces, uv and the owner (index into `feathers`) of every point"""
    rows = np.array([_rows(feather) for feather in feathers])
    sizes = 2 * rows * COLUMNS
    starts = np.concatenate([[0], np.cumsum(sizes)[:-1]])
    points, uvs = np.empty((sizes.sum(), 3)), np.empty((sizes.sum(), 2))
    groups = {}
    for i, feather in enumerate(feathers):
        groups.setdefault((feather.kind, rows[i]), []).append(i)
    for (kind, count), members in groups.items():
        spots = (starts[members][:, None] + np.arange(2 * count * COLUMNS)).ravel()
        points[spots] = _blades([feathers[i] for i in members]).reshape(-1, 3)
        uvs[spots] = np.tile(_uv(kind, count), (len(members), 1))
    faces = np.vstack([_faces(count) + start for count, start in zip(rows, starts)])
    return points, faces, uvs, np.repeat(np.arange(len(feathers)), sizes)
