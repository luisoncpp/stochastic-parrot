"""A motion test on C4's timing: crouch, hold, wings open on 54.88, tail late. Pure functions of the film frame.

A test of the bird, not the shot: the real C4 gets its own blocking, set and camera.
"""

import math

FPS = 24
START, END = 1276, 1349  # 53.17 to 56.17 s
BEAT = 54.88 * FPS
OPENS = BEAT - 5.8       # so the wings reach full span on the beat
RELEASE = BEAT - 5


def _ease(frame, first, last):
    t = min(max((frame - first) / (last - first), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def _spring(frame, start, firm):
    """0 to 1 from `start`, with a damped overshoot and no jolt at the beginning. firm: (damping, speed)."""
    damping, speed = firm
    u = max(frame - start, 0.0) / FPS
    return 1 - math.exp(-damping * u) * (math.cos(speed * u) + damping / speed * math.sin(speed * u))


def pose_fields(frame):
    sink = 0.7 * _ease(frame, START, START + 14) + 0.12 * _ease(frame, START + 14, RELEASE - 8)
    wind_up = 0.18 * _ease(frame, RELEASE - 8, RELEASE)
    rise = _spring(frame, RELEASE, (8, 11))
    opened = _spring(frame, OPENS, (7.5, 7.6))
    kick = _spring(frame, RELEASE + 4, (3.2, 8))
    crest = _spring(frame, RELEASE + 2, (7, 13))
    nod = _spring(frame, RELEASE + 2, (8, 10))
    breath = 0.5 - 0.5 * math.cos((frame - START) / FPS * 2 * math.pi / 2.6)
    tail = math.exp(-4.2 * max(frame - RELEASE - 4, 0) / FPS)
    return {
        "crouch": (sink + wind_up) * (1 - rise), "posture": 0.8 + 0.2 * rise,
        "fold": 1 - min(opened, 1 + 0.4 * (opened - 1)) if opened > 1 else 1 - opened,
        "crest": 0.2 + 0.6 * crest, "head_pitch": 0.3 * _ease(frame, START, START + 16) * (1 - 1.15 * nod),
        "head_yaw": 0.12 * _ease(frame, RELEASE + 6, RELEASE + 26), "eye": 0.5 + 0.25 * crest,
        "tail_lift": 0.5 * kick * tail, "tail_sway": 0.12 * math.sin(6 * max(frame - RELEASE - 4, 0) / FPS) * tail,
        "breath": breath * (1 - _ease(frame, RELEASE - 8, RELEASE)) + 0.8 * rise * _ease(frame, RELEASE, RELEASE + 8),
        "dark": 0.5,
    }


def camera(frame):
    """Eye, target and lens: an arc of 60 degrees to three-quarter that drops and looks up."""
    t = _ease(frame, START - 4, END + 4)
    angle, reach = math.radians(88 - 60 * t), 2.35 + 0.2 * t
    eye = (-reach * math.sin(angle), -reach * math.cos(angle), 0.95 - 0.65 * t)
    return eye, (0.0, 0.1, 1.0 + 0.42 * t), 18
