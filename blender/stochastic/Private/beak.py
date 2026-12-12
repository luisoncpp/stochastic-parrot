"""The hooked beak in head space: two mandibles, a jaw hinged below the cheeks, the mouth inside, and the grin."""

from dataclasses import replace

import numpy as np

from . import gape, vec
from .head import RADII, toward
from .parts import Sweep, both_sides

# (y, z, half width, half depth) in head space
UPPER = [(-0.10, 0.03, 0.088, 0.1), (-0.19, 0.035, 0.084, 0.1), (-0.25, 0.02, 0.072, 0.088),
         (-0.298, -0.025, 0.053, 0.064), (-0.315, -0.085, 0.034, 0.04), (-0.308, -0.135, 0.017, 0.02),
         (-0.29, -0.172, 0.003, 0.003)]
LOWER = [(-0.08, -0.075, 0.074, 0.055), (-0.16, -0.084, 0.066, 0.047), (-0.21, -0.096, 0.052, 0.035),
         (-0.24, -0.099, 0.034, 0.021), (-0.258, -0.096, 0.01, 0.007)]
CERE = [(-0.175, 0.055, 0.08, 0.084), (-0.205, 0.052, 0.083, 0.088), (-0.222, 0.043, 0.074, 0.08)]
TONGUE = [(-0.09, -0.055, 0.03, 0.02), (-0.16, -0.062, 0.037, 0.02), (-0.2, -0.06, 0.03, 0.016),
          (-0.222, -0.052, 0.012, 0.01)]
THROAT = [(-0.05, -0.05, 0.07, 0.07), (-0.12, -0.062, 0.077, 0.072), (-0.17, -0.068, 0.062, 0.045),
          (-0.19, -0.068, 0.02, 0.012)]
HINGE = np.array([0, -0.08, -0.06])


def _swept(head, label, knots):
    name, material = label
    rings = np.array([vec.catmull(knots, u) for u in np.linspace(0, 1, 28)])
    centres = np.column_stack([np.zeros(len(rings)), rings[:, 0], rings[:, 1]])
    return Sweep(name, material, head.place(centres), np.maximum(rings[:, 2:], 0.001), head.turn @ vec.X)


def _opened(head, sweep, angle):
    hinge, swing = head.place(HINGE), vec.turn(head.turn @ vec.X, angle)
    return replace(sweep, centres=hinge + (sweep.centres - hinge) @ swing.T)


def _corners(head, grin):
    """The crease at the corners of the mouth, pulled up the cheeks by the grin and gone without it."""
    shares = np.linspace(0, 1, 24)
    ways = [toward(np.radians(21 + 24 * s), np.radians(-24 + 2 * s + (17 * s * s - 2 * s) * grin)) for s in shares]
    radii = np.column_stack([(0.011 * (1 - shares)**0.6 + 0.002) * max(grin, 0.02)] * 2)
    both = both_sides([Sweep("mouth_corner", "lid", np.array(ways) * RADII * 1.085, radii, np.array([0.0, 0.0, 1.0]))])
    return [replace(part, centres=head.place(part.centres), side=head.turn @ part.side) for part in both]


def solids(head, pose):
    upper = _swept(head, ("beak_upper", "beak"), UPPER)
    cere = _swept(head, ("cere", "cere"), CERE)
    lower = _swept(head, ("beak_lower", "beak_low"), LOWER)
    tongue = _swept(head, ("tongue", "tongue"), TONGUE)
    throat = _swept(head, ("throat", "mouth"), THROAT)
    moving = [_opened(head, lower, pose.jaw), _opened(head, tongue, pose.jaw * 0.82), _opened(head, throat, pose.jaw * 0.5)]
    swing = vec.turn(vec.X, pose.jaw)
    joined = gape.parts(head, lambda points: HINGE + (points - HINGE) @ swing.T, pose.jaw)
    return [upper, cere, *moving, *joined, *_corners(head, pose.grin)]
