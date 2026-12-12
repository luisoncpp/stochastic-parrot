"""Where a wing lies. Open: three bones and a fan. Shut: the bones are tucked onto the torso's surface in a Z."""

from dataclasses import dataclass

import numpy as np

from . import vec

BONES = (0.5, 0.62, 0.42)
SHARES = np.concatenate([[0], np.cumsum(BONES)]) / sum(BONES)
# Shut: shoulder, elbow, wrist and hand as (u, theta in degrees) on the torso
TUCKED = ((0.82, 84), (0.5, 118), (0.76, 58), (0.47, 78))
# Open, as (out, front, up) in the body's axes
SPREAD = ((0.82, -0.2, 0.56), (0.9, 0.16, 0.4), (0.97, 0.0, 0.22))
FAN = ((0.0, (-0.06, -0.2, -0.97)), (0.35, (0.14, -0.14, -0.98)), (0.68, (0.36, -0.08, -0.92)),
       (0.86, (0.8, -0.03, -0.6)), (1.0, (0.9, 0.0, 0.43)))
DORSAL = (0.0, -1.0, -0.1)


@dataclass(frozen=True)
class Place:
    """A spot on the arm: where a feather is rooted, where it points, and its outer face."""
    point: np.ndarray
    along: np.ndarray
    up: np.ndarray


class Skeleton:
    def __init__(self, pose, body):
        self._body = body
        self._axes = body.axes(0.66)
        self.open = float(vec.ease(1 - pose.fold)) + max(-pose.fold, 0.0)  # below 0 the wings overshoot
        self.side = vec.unit(vec.mix_dir([1, 0, 0], self._axes @ np.array(DORSAL), self.open))
        tucked = [body.surface(u, np.radians(theta)) for u, theta in TUCKED]
        self._joints = [tucked[0] - body.frame(0.82, np.radians(84))[2] * 0.05 * self.open]
        for i, length in enumerate(BONES):
            shut = tucked[i + 1] - tucked[i]
            heading = vec.mix_dir(shut, self._axes @ np.array(SPREAD[i]), self.open)
            self._joints.append(self._joints[-1] + heading * vec.mix(np.linalg.norm(shut), length, self.open))

    def _on_bones(self, s):
        return np.array([np.interp(s, SHARES, axis) for axis in np.array(self._joints).T])

    def _fan(self, s):
        shares, headings = [share for share, _ in FAN], np.array([heading for _, heading in FAN])
        return self._axes @ vec.unit([np.interp(s, shares, axis) for axis in headings.T])

    def _tucked(self, s, point):
        """The same spot pushed out to the flank, with feathers sweeping down and back along it."""
        u, theta, outside = self._body.nearest(point)
        surface, down, out = self._body.frame(u, theta)
        back = vec.unit(vec.cross(out, down))
        along = vec.unit(down + back * np.interp(s, [0, 0.35, 0.7, 1], [0.22, 0.3, 0.42, 0.38]))
        up = vec.unit(out + [0.5, 0, 0])  # flatter than the torso, so the vanes close into one shield
        return Place(point + out * max(-outside, 0.0), vec.unit(along - up * (along @ up) * 0.8), up)

    def at(self, s):
        point = self._on_bones(s)
        shut = self._tucked(s, point)
        return Place(vec.mix(shut.point, point, self.open), vec.mix_dir(shut.along, self._fan(s), self.open),
                     vec.mix_dir(shut.up, self._axes @ np.array(DORSAL), self.open))
