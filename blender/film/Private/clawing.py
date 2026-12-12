"""What his raised foot does with small things: which pose puts the middle of its tips on a point."""

import stochastic

from . import writing

OPEN, SHUT = 0.58, 0.8  # how far the claw is curled, around a thing and on it


def toward(target, place, pose):
    """The pose fields that bring the middle of the claw's tips to a world point. In the air he tucks the leg in. place: (root, yaw, air)."""
    (x, y, z), yaw, air = place
    tip = stochastic.pinch(stochastic.Pose(**pose | {"reach": (0.0, 0.0, 0.0), "grip": SHUT}))
    local = [v / stochastic.SCALE for v in (*writing.turned((target[0] - x, target[1] - y), -yaw), target[2] - z)]
    reach = (local[0] - tip[0], -(local[1] - tip[1]), local[2] - tip[2])
    return pose | {"reach": tuple(v * (1 - air) for v in reach)}
