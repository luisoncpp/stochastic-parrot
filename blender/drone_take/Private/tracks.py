"""Channels keyed by frame: straight between keys, then smoothed, so speed and acceleration stay continuous.

The smoothing kernel is positive, so a channel never swings past its keys. Keys are approached within a few
frames rather than hit exactly.
"""

import numpy as np

from .beats import END, START

PAD = 48
FRAMES = np.arange(START - PAD, END + PAD + 1)
SIGMA_FRAMES = 4.0


def ease(u):
    """Minimum-jerk 0 to 1. Works on arrays."""
    u = np.clip(u, 0, 1)
    return u**3 * (10 - 15 * u + 6 * u**2)


def _smooth(values):
    reach = int(SIGMA_FRAMES * 4)
    kernel = np.exp(-0.5 * (np.arange(-reach, reach + 1) / SIGMA_FRAMES) ** 2)
    padded = np.pad(values, reach, mode="edge")
    return np.convolve(padded, kernel / kernel.sum(), mode="valid")


class Track:
    """One channel. `at(frame)` accepts fractional frames."""

    def __init__(self, keys):
        frames, values = zip(*keys)
        self._values = _smooth(np.interp(FRAMES, frames, values))

    def at(self, frame):
        return float(np.interp(frame, FRAMES, self._values))

    def integrated(self, start_value, fps):
        """The running sum of a per-second rate, as a new channel."""
        total = Track.__new__(Track)
        total._values = start_value + np.cumsum(self._values) / fps
        return total
