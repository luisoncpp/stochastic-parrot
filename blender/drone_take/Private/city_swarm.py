"""The rest of the city's drones: they rise straight up from every roof, in formation, in a wave from the hero outward."""

import numpy as np

from .beats import LIFT_OFF
from .camera import MOON_HEADING, camera_position
from .tracks import ease

TIER_HEIGHT = 7.0
WAVE_FRAMES_PER_METRE = 0.07
RISE_FRAMES = 62


class CitySwarm:
    def __init__(self, homes, roofs):
        self._homes = homes
        self._phase = roofs * 0.7
        self._start = LIFT_OFF + 1 + np.hypot(homes[:, 0], homes[:, 1]) * WAVE_FRAMES_PER_METRE
        self._climb = self._tops(roofs) - homes[:, 2]

    def _tops(self, roofs):
        """Each roof's drones stop in tiers. Those below the moon stay low, so they never cross it."""
        offset = self._homes - camera_position(LIFT_OFF + 28)
        distance = np.hypot(offset[:, 0], offset[:, 1])
        bearing = np.degrees(np.arctan2(offset[:, 1], offset[:, 0])) - MOON_HEADING
        roof_z = self._homes[:, 2]
        top = roof_z + 12 + TIER_HEIGHT * (np.arange(len(roofs)) % 3) + (roofs * 37 % 19)
        ceiling = np.maximum(3.0 + np.maximum(distance, 12) * np.tan(np.radians(13)), roof_z + 2)
        return np.where(np.abs(bearing) < 24, np.minimum(top, ceiling), top)

    def positions(self, frame):
        rise = ease((frame - self._start) / RISE_FRAMES)
        placed = self._homes.copy()
        placed[:, 2] += self._climb * rise + 0.2 * np.sin(frame * 0.1 + self._phase) * rise
        return placed
