"""The squad parked on the two nearest roofs. It climbs beside the camera, then spreads round the edges of the last frame."""

import numpy as np

from .beats import END, LIFT_OFF, ROOFLINE
from .camera import SENSOR_WIDTH_MM, anchor, camera_axes, lens_mm
from .pads import LENS_AT_END, SQUAD
from .tracks import ease

COUNT = len(SQUAD)


def _slots():
    """The foreground of the moon shot: both sides and the bottom, at every depth from 6 to 30 m."""
    half_width = SENSOR_WIDTH_MM / 2 / lens_mm(END)
    slots = []
    for i in range(COUNT):
        row, column = divmod(i, 6)
        depth, side = 5.5 + 1.7 * column + 0.8 * row, -1 if row % 2 == 0 else 1
        x, y = side * (0.45 + 0.11 * ((column * 2 + row) % 5)), -0.5 + 0.15 * ((column + row) % 5)
        local = np.array([x * half_width * depth, y * half_width * 9 / 16 * depth, -depth])
        slots.append(LENS_AT_END + camera_axes(END) @ local)
    return np.array(slots)


_goal = _slots()
_pace = 1.0 + 0.11 * np.array([(i * 7) % 5 for i in range(COUNT)])


def positions(frame):
    climbed = anchor(min(frame, ROOFLINE + 8))[2] - anchor(LIFT_OFF + 2)[2]
    risen = SQUAD + np.outer(_pace * max(climbed, 0.0), [0, 0, 1])
    return risen + (_goal - risen) * ease((frame - ROOFLINE + 10) / 46)
