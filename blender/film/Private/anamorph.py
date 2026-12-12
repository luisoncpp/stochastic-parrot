"""H5's crown: drones far off in the sky, which from one place and at one moment are a crown on his head. No bpy."""

import numpy as np

NEAREST, FARTHEST, POINTS = 24.0, 70.0, 5      # metres from the lens; points of the crown
BAND, TALL = 0.3, 0.72                          # of a crown 2 wide: the top of its band, and how high its points stand over that


def outline():
    """(across, up) of every drone of the crown, seen from the front: 1 to each side, its foot at 0. It widens upward and sags in the middle, as round ones do."""
    flat = [np.column_stack([np.linspace(-1, 1, 33), np.full(33, level)]) for level in (0.0, 0.1, 0.2, BAND)]
    edge = np.linspace(0, 1, 11)[1:]
    for k in range(POINTS):
        middle, half = -1 + 2 * k / (POINTS - 1), 1 / (POINTS - 1)
        for side in (-1, 1):
            x = middle + side * half * (1 - edge)
            keep = np.abs(x) <= 1.001
            flat.append(np.column_stack([x, BAND + TALL * edge])[keep])
        turn = np.linspace(0, 2 * np.pi, 8)[:-1]
        flat.append(np.column_stack([middle + 0.06 * np.cos(turn), BAND + TALL + 0.07 + 0.06 * np.sin(turn)]))
    spots = np.vstack(flat)
    return np.column_stack([spots[:, 0] * (1 + 0.16 * spots[:, 1]), spots[:, 1] - 0.16 * (1 - spots[:, 0] ** 2)])


def _ease(u):
    u = np.clip(u, 0, 1)
    return u ** 3 * (10 - 15 * u + 6 * u ** 2)


class Crown:
    def __init__(self, eye, frame, size):
        """Places on the rays from `eye`, at depths that have nothing to do with each other.

        frame: (forward, right, up) unit vectors of the lens. size: (across, foot's height, half width) of the crown 1 metre ahead of it.
        """
        (across, foot, wide), spots, dice = size, outline(), np.random.default_rng(50)
        count = len(spots)
        deep = NEAREST * (FARTHEST / NEAREST) ** dice.permutation(np.linspace(0, 1, count))
        loose = np.column_stack([across + 0.06 + dice.normal(0, 0.2, count), foot + 0.07 + dice.normal(0, 0.075, count)])
        self._eye, self._frame, self._deep = np.asarray(eye, float), [np.asarray(v, float) for v in frame], deep
        self._loose, self._home = loose, np.column_stack([across + wide * spots[:, 0], foot + wide * spots[:, 1]])
        self._late, self._phase = dice.uniform(0, 1, count) ** 1.5, dice.uniform(0, 6.28, count)

    def at(self, t, span):
        """Where they are. span: (when the first sets off, when the last one is in its place)."""
        start, end = span
        share = _ease((t - start - 0.3 * self._late * (end - start)) / (0.7 * (end - start)))[:, None]
        forward, right, up = self._frame
        spot = self._loose + (self._home - self._loose) * share
        rays = forward + np.outer(spot[:, 0], right) + np.outer(spot[:, 1], up)
        bob = 0.16 * np.sin(1.4 * t + self._phase)[:, None] * (1 - 0.8 * share)
        return self._eye + rays * self._deep[:, None] + bob * up
