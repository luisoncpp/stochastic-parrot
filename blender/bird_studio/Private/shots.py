"""The look stills: which pose, which room, and a camera in the storyboard's terms. Strips vary one pose field."""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Still:
    pose: str
    room: str
    eye: tuple         # camera position, metres
    target: tuple
    lens: float        # mm on a 36 mm sensor
    changes: tuple = ()  # (pose field, value) pairs laid over the named pose


STILLS = {
    "01_hunched_daylight": Still("hunched", "hall", (2.0, -3.3, 1.7), (0.05, 0.1, 0.66), 50),
    "02_upright_daylight": Still("upright", "hall", (-2.6, -4.6, 1.3), (0.0, 0.15, 1.02), 46),
    "03_spread_night_c4": Still("spread", "night", (-0.75, -2.6, 0.3), (-0.05, 0.2, 1.52), 17),
    "04_spread_night_orbit": Still("spread", "night", (1.75, -2.3, 0.4), (0.15, 0.2, 1.45), 16),
    "05_king_closeup": Still("king", "throne", (1.5, -3.2, 1.45), (0.12, -0.05, 1.76), 52),
    "06_head_tilt_i5": Still("tilt", "throne", (-0.6, -3.6, 1.45), (0.0, 0.0, 1.62), 50),
    "07_profile_tail": Still("upright", "hall", (4.9, -0.8, 1.2), (0.0, 0.35, 1.0), 40),
    "11_chalk": Still("writing", "hall", (1.3, -3.1, 1.2), (0.02, -0.2, 0.74), 46),
    "12_medal": Still("medal", "hall", (-1.4, -3.4, 1.2), (0.0, -0.1, 0.74), 44),
    "13_turned_c2": Still("turned", "night", (1.1, -2.8, 1.15), (0.1, -0.2, 1.18), 52),
    "14_snap": Still("snap", "throne", (1.7, -1.5, 1.4), (0.0, -0.2, 1.62), 55),
    "15_grin_i8": Still("grin", "throne", (1.15, -1.8, 1.5), (0.06, -0.15, 1.56), 60),
    "08_back": Still("upright", "hall", (1.9, 3.7, 1.9), (0.0, 0.3, 0.95), 33),
}


def _strip(name, still, variants):
    """One still per (field, value) pair list, named <name>_<n>."""
    return {f"{name}_{i}": replace(still, changes=tuple(pairs)) for i, pairs in enumerate(variants)}


_FRONT = Still("upright", "night", (-0.9, -4.4, 0.7), (0.0, 0.2, 1.25), 24)
_HALF = Still("upright", "hall", (-1.9, -3.6, 1.4), (0.0, 0.1, 1.28), 46)
STILLS.update(_strip("fold", _FRONT, [[("fold", f), ("dark", 0.55)] for f in (1.0, 0.7, 0.5, 0.3, 0.0)]))
STILLS.update(_strip("dark", _HALF, [[("dark", d), ("crest", 0.45)] for d in (0.0, 0.33, 0.66, 1.0)]))
