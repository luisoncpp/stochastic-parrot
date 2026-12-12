"""Camera and hero-drone paths.

The rig anchor sits on the parked hero drone, then climbs the facade with it while the camera orbits it.
After the roofline the hero flies ahead into the swarm and the anchor carries on alone.
"""

import numpy as np

from song_clock import FPS

from .beats import END, EYE_LOOKS, EYE_OPENS, LIFT_OFF, ROOFLINE
from .tracks import Track

HERO_HOME = np.array([0.0, 0.0, 0.25])
SENSOR_WIDTH_MM = 36.0
MOON_HEADING, MOON_ELEVATION = -35.0, 30.0
FINAL_PITCH = 18.0

_vx = Track([(ROOFLINE - 17, 0), (ROOFLINE + 24, 6), (EYE_LOOKS, 2.8), (END, 1.42)])
_vy = Track([(LIFT_OFF, 0), (LIFT_OFF + 15, 4.5), (LIFT_OFF + 32, 0),
             (ROOFLINE + 24, -4.2), (EYE_LOOKS, -2), (END, -1)])
_vz = Track([(LIFT_OFF, 0), (ROOFLINE, 14.2), (EYE_LOOKS - 6, 2.0), (END, 1.0)])
_x, _y, _z = (v.integrated(home, FPS) for v, home in zip((_vx, _vy, _vz), HERO_HOME))

_heading = Track([(LIFT_OFF - 8, 90), (ROOFLINE, 0), (EYE_LOOKS - 8, MOON_HEADING)])
_pitch = Track([(LIFT_OFF - 4, 0), (ROOFLINE - 14, 16), (EYE_LOOKS, FINAL_PITCH)])
_roll = Track([(ROOFLINE - 12, 0), (ROOFLINE + 8, 10), (EYE_LOOKS - 10, 0)])
_log_lens = Track([(LIFT_OFF - 12, np.log(85)), (LIFT_OFF + 14, np.log(14))])
_ahead = Track([(EYE_OPENS + 2, 1.14), (LIFT_OFF - 6, 0.72), (LIFT_OFF + 24, 0.9)])
_right = Track([(LIFT_OFF - 8, 0.067), (LIFT_OFF + 20, 0.35)])
_above = Track([(EYE_OPENS, -0.05), (LIFT_OFF - 6, -0.005), (LIFT_OFF + 24, 0.5)])
_departure = Track([(ROOFLINE + 4, 0), (EYE_LOOKS - 4, 48), (END, 52)])


def direction(heading_deg, pitch_deg):
    h, p = np.radians(heading_deg), np.radians(pitch_deg)
    return np.array([np.cos(p) * np.cos(h), np.cos(p) * np.sin(h), np.sin(p)])


MOON_AXIS = direction(MOON_HEADING, MOON_ELEVATION)
_MOON_RIGHT = direction(MOON_HEADING - 90, 0)


def anchor(frame):
    return np.array([_x.at(frame), _y.at(frame), _z.at(frame)])


def hero_position(frame):
    """Ends inside the left lid, so it never hangs in the middle of the slit."""
    return anchor(frame) + (MOON_AXIS - 0.06 * _MOON_RIGHT) * _departure.at(frame)


def camera_position(frame):
    forward = direction(_heading.at(frame), 0)
    right = np.array([forward[1], -forward[0], 0.0])
    up = np.array([0.0, 0.0, 1.0])
    return anchor(frame) - forward * _ahead.at(frame) - right * _right.at(frame) - up * _above.at(frame)


def camera_axes(frame):
    """Columns: right, up, backward (Blender's camera axes)."""
    forward = direction(_heading.at(frame), _pitch.at(frame))
    right = np.cross(forward, [0.0, 0.0, 1.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    roll = np.radians(_roll.at(frame))
    banked_right = right * np.cos(roll) + up * np.sin(roll)
    banked_up = up * np.cos(roll) - right * np.sin(roll)
    return np.stack([banked_right, banked_up, -forward], axis=1)


def lens_mm(frame):
    return float(np.exp(_log_lens.at(frame)))
