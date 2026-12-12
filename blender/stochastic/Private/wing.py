"""One wing's feathers and bones. Where they lie comes from wing_skeleton: open in a fan, shut against the flank."""

import numpy as np

from . import vec
from .parts import Feather, Sweep
from .wing_skeleton import Skeleton

# count, first and last share of the arm, length at each end: tertials, secondaries, primaries
FLIGHTS = ((5, (0.05, 0.28), (0.62, 0.7)), (10, (0.33, 0.69), (0.7, 0.78)),
           (11, (0.72, 1.0), (0.82, 0.98)))
# count, length, tone: greater, median and lesser coverts
COVERTS = ((26, 0.42, "covert"), (26, 0.28, "shoulder"), (28, 0.17, "shoulder"))


class Wing:
    """The bird's left wing."""

    def __init__(self, pose, body):
        self._bones = Skeleton(pose, body)

    def _flights(self, group):
        count, (first, last), (short, long) = FLIGHTS[group]
        shut, made = 1 - self._bones.open, []
        for i, share in enumerate(np.linspace(0, 1, count)):
            place = self._bones.at(first + (last - first) * share)
            length = float(vec.mix(short, long, np.sin(share * np.pi * 0.62) if group == 2 else share))
            layer = -0.0025 * i + shut * (0.008 + 0.01 * (1 - group))
            up = vec.unit(place.up + (0.16 - 0.13 * shut) * vec.cross(place.along, place.up))
            width, tone = (0.2, "inner") if group < 2 else (0.15, "flight")
            made.append(Feather("flight", tone, place.point + place.up * layer, place.along, up,
                                length * (1 - 0.12 * shut), width, curl=-0.14 - 0.2 * shut,
                                arch=0.16 if group == 2 else 0.07))
        return made

    def _row(self, row, face):
        count, length, tone = COVERTS[row]
        lift = 0.016 + 0.014 * row + (1 - self._bones.open) * 0.012
        made = []
        for s in np.linspace(0.02, 0.99, count):
            place, reach = self._bones.at(s), length * np.interp(s, [0, 0.5, 1], [0.9, 1.0, 0.72])
            along = vec.unit(place.along + face * place.up * 0.05)
            root = place.point + face * place.up * lift
            made.append(Feather("covert", tone if face > 0 else "under", root, along, place.up * face, reach,
                                max(reach * 0.38, 0.085), curl=-0.22, arch=0.22, flip=face < 0))
        return made

    def _marginals(self, face):
        """Small feathers over the leading edge, so no bone shows."""
        made = []
        for s in np.linspace(0.01, 0.99, 44):
            place = self._bones.at(s)
            root = place.point - place.along * 0.045 + face * place.up * (0.034 + (1 - self._bones.open) * 0.012)
            made.append(Feather("contour", "shoulder", root, vec.unit(place.along + face * place.up * 0.1),
                                place.up * face, 0.115, 0.08, curl=-0.3, arch=0.3))
        return made

    def feathers(self):
        made = [feather for group in range(3) for feather in self._flights(group)]
        for face in (1, -1):
            made += [feather for row in range(len(COVERTS)) for feather in self._row(row, face)]
            made += self._marginals(face)
        return made

    def solids(self):
        shares = np.linspace(0, 1, 40)
        radii = np.column_stack([np.interp(shares, [0, 0.35, 1], [0.05, 0.036, 0.012])] * 2)
        places = [self._bones.at(s) for s in shares]
        sunk = 0.07 * (1 - min(self._bones.open * 4, 1))  # shut, the bone is under the skin
        return [Sweep("arm", "skin", np.array([p.point - p.up * sunk for p in places]), radii, self._bones.side)]
