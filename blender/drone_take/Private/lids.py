"""The two lids of drones that close over the moon."""

import numpy as np

from .beats import EYE_LOOKS, EYE_SHUTS, LIDS_GATHER, LIFT_OFF
from .camera import MOON_AXIS, camera_position
from .pads import DRONE_SIZE, LENS_AT_END, SIDE
from .tracks import Track, ease

DISTANCE = 40.0
MOON_HALF_ANGLE = 11.5
MOON_TANGENT = np.tan(np.radians(MOON_HALF_ANGLE))
RADIUS = DISTANCE * MOON_TANGENT
SPACING = 0.74
SLIDE_Z = 14.0

# Half-width of the slit left open, in moon radii. Above 1 the moon is uncovered; 0 or less it is shut.
gap = Track([(LIDS_GATHER, 1.75), (EYE_LOOKS - 3, 0.22), (EYE_SHUTS - 6, 0.19), (EYE_SHUTS + 4, -0.11)])
# A drone reaches this far past its own centre, so the slit looks this much narrower than the gap.
DRONE_REACH = 0.5 * DRONE_SIZE * 0.8 / RADIUS
# The lids bank together, nose down, until the camera sees them from straight below.
bank = Track([(LIDS_GATHER - 24, 0.0), (EYE_LOOKS - 6, -60.0)])

_up = np.cross(SIDE, MOON_AXIS)
_centre = LENS_AT_END + MOON_AXIS * DISTANCE


def _grid():
    """Two staggered layers, so the gaps in one are covered by the other."""
    reach = RADIUS * 1.2
    rows, columns = np.arange(-reach, reach, SPACING * 0.866), np.arange(-reach, reach, SPACING)
    layer = np.array([(v + (i % 2) * SPACING / 2, u, 0.0) for i, u in enumerate(rows) for v in columns])
    grid = np.concatenate([layer, layer + [SPACING / 2, SPACING * 0.29, 1.2]])
    grid = grid[np.hypot(grid[:, 0], grid[:, 1]) < reach]
    return grid[np.argsort(grid[:, 0])]


PLACES = _grid()
SIDES = np.where(PLACES[:, 0] < 0, -1.0, 1.0)
_start = LIFT_OFF + np.random.default_rng(141).uniform(0, 6, len(PLACES))


def _goals(frame):
    v, u, layer = PLACES.T
    profile = np.maximum(np.sqrt(np.clip(1 - (u / RADIUS) ** 2, 0, 1)), 0.25)
    shifted = v + SIDES * gap.at(frame) * RADIUS * profile
    return _centre + np.outer(shifted, SIDE) + np.outer(u, _up) + np.outer(layer, MOON_AXIS)


def seen_from_camera(points, frame):
    """Tangents right and up of the moon axis, and depth, from the current camera."""
    offset = points - camera_position(frame)
    depth = offset @ MOON_AXIS
    ahead = np.maximum(depth, 1.0)
    return offset @ SIDE / ahead, offset @ _up / ahead, depth


def open_edge(u, frame, scale):
    """Half-width of the lit part of the moon at height u."""
    return np.clip(gap.at(frame), 0, 1.25) * np.sqrt(np.clip((MOON_TANGENT * scale) ** 2 - u**2, 0, None))


def _keep_to_own_side(points, frame):
    v, u, depth = seen_from_camera(points, frame)
    edge = open_edge(u, frame, 1.06)
    push = np.where((depth > 1.0) & (edge > 0), np.maximum(0, edge - SIDES * v) * depth, 0.0)
    return points + np.outer(push * SIDES, SIDE)


def positions(homes, frame):
    """Up past the roofs, across below the moon, then up outside it: the path goes round the moon, not over it."""
    goals, since = _goals(frame), frame - _start
    clear, across, climb = ease(since / 18), ease((since - 11) / 48), ease((since - 20) / 46)
    placed = homes + (goals - homes) * across[:, None]
    placed[:, 2] = homes[:, 2] + (SLIDE_Z - homes[:, 2]) * clear + (goals[:, 2] - SLIDE_Z) * climb
    return _keep_to_own_side(placed, frame)
