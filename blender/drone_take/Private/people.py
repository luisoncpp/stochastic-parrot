"""Stand-ins in the two rooms, and the small props: (id, size, colour key), and each one's position per frame."""

import numpy as np

from song_clock import FPS

from .beats import CLIP_SLIDES, EYE_OPENS, NIB_SNAPS
from .tracks import Track

DESK_TOP = 0.15
PROFESSOR_X, PROFESSOR_Y = -0.9, 6.6
PANEL_FLOOR = 2.7
PANEL_SEATS = [(-0.4, 5.7), (0.4, 6.3), (1.1, 5.6), (1.8, 6.3), (2.6, 5.7)]

PARTS = [
    ("professor_body", (0.62, 0.36, 0.75), "professor"), ("professor_head", (0.34, 0.34, 0.42), "skin"),
    ("professor_arm", (0.12, 0.4, 0.12), "professor"), ("desk", (1.5, 0.6, 0.06), "desk"),
    ("pen", (0.03, 0.03, 0.2), "prop"), ("nib", (0.04, 0.04, 0.07), "prop"),
    ("paperclip", (0.12, 0.05, 0.02), "alarm"),
    ("shutter_left", (0.055, 0.012, 0.12), "drone_dark"), ("shutter_right", (0.055, 0.012, 0.12), "drone_dark"),
    ("panel_table", (3.6, 0.5, 0.08), "desk"),
]
for _seat in range(len(PANEL_SEATS)):
    PARTS += [
        (f"panel_{_seat}_body", (0.5, 0.32, 1.35), "panel"), (f"panel_{_seat}_head", (0.3, 0.3, 0.36), "skin"),
        (f"panel_{_seat}_arm", (0.1, 0.36, 0.1), "panel"),
    ]

_clip_x = Track([(CLIP_SLIDES, -1.45), (EYE_OPENS - 2, -0.45)])
_shutter_gap = Track([(EYE_OPENS - 2, 0.006), (EYE_OPENS + 12, 0.06)])


def _hand(frame):
    """Writing stops for good when the nib snaps."""
    stroke = 0.07 * np.sin(min(frame, NIB_SNAPS) * 1.1)
    return np.array([PROFESSOR_X + 0.22 + stroke, PROFESSOR_Y - 0.4, DESK_TOP + 0.1])


def _nib(frame):
    """Falls from the pen, lands on the desk and stays there."""
    landing = 0.26
    seconds = np.clip((frame - NIB_SNAPS) / FPS, 0.0, landing)
    start = _hand(frame) + [0, 0, -0.03]
    return start + [0.7 * seconds, -0.3 * seconds, max(1.0 * seconds - 4.9 * seconds**2, DESK_TOP + 0.035 - start[2])]


def _professor_part(part, frame):
    hand = _hand(frame)
    places = {
        "professor_body": (PROFESSOR_X, PROFESSOR_Y, 0.22),
        "professor_head": (PROFESSOR_X, PROFESSOR_Y - 0.05, 0.8),
        "professor_arm": hand + [0, 0.2, 0.06],
        "desk": (PROFESSOR_X + 0.1, PROFESSOR_Y - 0.45, DESK_TOP - 0.03),
        "pen": hand + [0, 0, 0.1],
        "nib": _nib(frame),
        "paperclip": (_clip_x.at(frame), PROFESSOR_Y - 0.68, DESK_TOP + 0.015),
    }
    return np.array(places[part], float)


def _panel_part(part, frame):
    if part == "panel_table":
        return np.array([1.1, 7.2, PANEL_FLOOR + 0.75])
    _, index, kind = part.split("_")
    x, y = PANEL_SEATS[int(index)]
    if kind != "arm":
        return np.array([x, y, PANEL_FLOOR + {"body": 0.68, "head": 1.55}[kind]])
    gesture = 0.16 * np.sin(frame * 0.35 + int(index) * 1.9)
    return np.array([x + 0.2, y - 0.3, PANEL_FLOOR + 1.15 + gesture])


def part_position(part, frame, hero):
    if part.startswith("shutter"):
        side = -1 if part.endswith("left") else 1
        return hero + [side * (0.0275 + _shutter_gap.at(frame) / 2), -0.135, 0.0]
    if part.startswith("panel"):
        return _panel_part(part, frame)
    return _professor_part(part, frame)
