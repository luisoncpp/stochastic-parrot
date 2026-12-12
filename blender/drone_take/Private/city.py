"""The set as axis-aligned boxes: (name, low corner, high corner, colour key). Metres, z = 0 on the hero's roof."""

import numpy as np

STREET_Z = -30.0
FACADE_Y = 5.0
TOWER_WEST, TOWER_EAST, TOWER_BACK, TOWER_TOP = -14.0, 16.0, 22.0, 12.0
ROOM_DEPTH = 3.5
PROFESSOR_ROOM = ((-2.1, -0.6), (0.1, 1.9))  # (x0, z0), (x1, z1)
PANEL_ROOM = ((-1.0, 2.7), (3.2, 5.1))
ROOMS = (PROFESSOR_ROOM, PANEL_ROOM)


def _box(name, corners, color):
    low, high = corners
    return (name, np.array(low, float), np.array(high, float), color)


def _solid_level(name, low_z, high_z):
    return [_box(name, ((TOWER_WEST, FACADE_Y, low_z), (TOWER_EAST, TOWER_BACK, high_z)), "tower")]


def _room_level(name, room):
    (x0, z0), (x1, z1) = room
    return [
        _box(f"{name}_w", ((TOWER_WEST, FACADE_Y, z0), (x0, TOWER_BACK, z1)), "tower"),
        _box(f"{name}_e", ((x1, FACADE_Y, z0), (TOWER_EAST, TOWER_BACK, z1)), "tower"),
        _box(f"{name}_back", ((x0, FACADE_Y + ROOM_DEPTH, z0), (x1, TOWER_BACK, z1)), "lit_room"),
    ]


def _tower():
    """The facade tower: solid levels round two open rooms."""
    boxes, floor = [], STREET_Z
    for index, room in enumerate(ROOMS):
        (_, z0), (_, z1) = room
        boxes += _solid_level(f"tower_{index}", floor, z0)
        boxes += _room_level(f"room_{index}", room)
        floor = z1
    return boxes + _solid_level("tower_top", floor, TOWER_TOP)


def _overlaps_room(x, z):
    return any(x + 1.7 > x0 and x < x1 and z + 2.0 > z0 and z < z1 for (x0, z0), (x1, z1) in ROOMS)


def _windows():
    spots = [(x, z) for z in np.arange(-8.4, TOWER_TOP - 2.2, 3.0) for x in np.arange(-13.0, 14.0, 2.4)]
    return [
        _box(f"window_{i}", ((x, FACADE_Y - 0.06, z), (x + 1.5, FACADE_Y, z + 1.7)), "window")
        for i, (x, z) in enumerate(spots) if not _overlaps_room(x, z)
    ]


def _ceilings():
    """Lit room ceilings: the panel is seen from below."""
    return [
        _box(f"ceiling_{i}", ((x0, FACADE_Y + 0.05, z1 - 0.06), (x1, FACADE_Y + ROOM_DEPTH, z1)), "lit_room")
        for i, ((x0, _), (x1, z1)) in enumerate(ROOMS)
    ]


def _skyline():
    """Seeded blocks. Nothing near the flight corridor stands higher than the hero's roof."""
    rng = np.random.default_rng(7)
    boxes = []
    for x in np.arange(-110, 260, 17.0):
        for y in np.arange(-230, 180, 17.0):
            if -20 < x < 22 and -22 < y < 26:
                continue
            distance = np.hypot(x, y)
            top = rng.uniform(-18, -3) if distance < 70 else rng.uniform(-16, 4 + distance * 0.05)
            corners = ((x, y, STREET_Z), (x + 12, y + 12, top))
            boxes.append(_box(f"block_{x:.0f}_{y:.0f}", corners, f"block_{rng.integers(3)}"))
    return boxes


def _roof_and_ground():
    return [
        _box("hero_roof", ((-7, -9, STREET_Z), (9, 1.7, 0.0)), "roof"),
        _box("east_roof", ((10.5, -9, STREET_Z), (24, 1.7, -1.5)), "roof"),
        _box("ground", ((-160, -280, STREET_Z - 1), (320, 220, STREET_Z)), "ground"),
    ]


BOXES = _roof_and_ground() + _tower() + _windows() + _ceilings() + _skyline()
