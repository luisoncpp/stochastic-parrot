"""Where every drone is parked: the same grid of pads on every roof in the city, and a squad on the two nearest."""

import numpy as np

from .camera import MOON_AXIS, camera_position
from .beats import END
from .city import BOXES, FACADE_Y, TOWER_EAST

DRONE_SIZE = 1.3
PARKED_HEIGHT = 0.2
PADS_PER_SIDE = 4
PAD_PITCH = 2.7
LID_HOME_RADIUS = 105.0

SIDE = np.cross(MOON_AXIS, [0.0, 0.0, 1.0])
SIDE /= np.linalg.norm(SIDE)
LENS_AT_END = camera_position(END)

_grid = 1.95 + PAD_PITCH * np.arange(PADS_PER_SIDE)
_roofs = [box for box in BOXES if box[0].startswith("block")]


def _city_pads():
    """(pads, roof index). Rows on every roof, so the rising drones keep formation."""
    offsets = np.array([(a, b) for a in _grid for b in _grid])
    pads = [np.column_stack([low[:2] + offsets, np.full(len(offsets), high[2] + PARKED_HEIGHT)])
            for _, low, high, _ in _roofs]
    return np.concatenate(pads), np.repeat(np.arange(len(_roofs)), len(offsets))


def _lid_candidates(pads, side):
    """Pads on one side of the moon, near enough to reach it and not behind the tower."""
    below_moon = LENS_AT_END + MOON_AXIS * 40.0
    near = np.hypot(pads[:, 0] - below_moon[0], pads[:, 1] - below_moon[1]) < LID_HOME_RADIUS
    clear = (pads[:, 1] < FACADE_Y - 2) | (pads[:, 0] > TOWER_EAST + 4)
    return np.flatnonzero(near & clear & (((pads - LENS_AT_END) @ SIDE) * side > 1.5))


def assign(lids, rng):
    """(lid homes, city homes, city roof index). Each lid place gets a pad on its own side, left to right."""
    pads, roof = _city_pads()
    chosen = []
    for side, count in ((-1, int((lids[:, 0] < 0).sum())), (1, int((lids[:, 0] >= 0).sum()))):
        picks = rng.choice(_lid_candidates(pads, side), size=count, replace=False)
        chosen.append(picks[np.argsort(pads[picks] @ SIDE)])
    taken = np.concatenate(chosen)
    rest = np.setdiff1d(np.arange(len(pads)), taken)
    return pads[taken], pads[rest], roof[rest]


# Rows on the hero's roof and the next one along, beside its climb. They rise with the camera.
SQUAD = np.array([(x, y, PARKED_HEIGHT + (0.0 if x < 10 else -1.5))
                  for y in (0.6, -1.6, -3.8, -6.0) for x in (5.6, 7.8, 12.0, 14.4, 17.0, 20.0)])
