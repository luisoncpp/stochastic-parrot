"""Every drone's position as a function of the frame: lid drones, then the city, then the squad beside the camera."""

import numpy as np

from . import lids, squad
from .city_swarm import CitySwarm
from .pads import SQUAD, assign

_lid_homes, _city_homes, _city_roofs = assign(lids.PLACES, np.random.default_rng(140))
_city = CitySwarm(_city_homes, _city_roofs)
LID_COUNT, CITY_COUNT = len(_lid_homes), len(_city_homes)
HOMES = np.concatenate([_lid_homes, _city_homes, SQUAD])
COUNT = len(HOMES)


def positions(frame):
    return np.concatenate([lids.positions(_lid_homes, frame), _city.positions(frame), squad.positions(frame)])


def over_open_moon(frame):
    """Drones against the lit moon. The squad is left out: its silhouettes cross the moon on purpose."""
    v, u, depth = lids.seen_from_camera(positions(frame)[: LID_COUNT + CITY_COUNT], frame)
    edge = np.minimum(lids.open_edge(u, frame, 0.95), lids.MOON_TANGENT)
    return int(((np.abs(v) < edge * 0.9) & (depth > 1.0)).sum())


def airborne(frame):
    return (positions(frame)[:, 2] - HOMES[:, 2]) > 0.05
