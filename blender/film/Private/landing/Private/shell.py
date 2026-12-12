"""Floor, walls, ceiling, the door he comes through, and three tall windows, the middle one standing open."""

import math

from ... import finish, kit
from ...build import Build

WIDE, DOOR, CEILING = 4.2, -4.0, 4.4     # half the room's width, y of the door wall, its height
HALF, SILL, HEAD = 1.15, 0.3, 3.6        # of the middle opening
SIDE, SIDE_HALF = 2.95, 0.8              # x of the side openings, half their width
THICK, EDGE = 0.36, 0.5                  # of the window wall; where the ledge outside ends
GAP, LINTEL = 0.8, 2.6                   # of the doorway: half its width, its height
OAK, DARK, WALL = "#7A5230", "#3E2818", "#6A5A62"


def _window_wall(tones):
    plaster, oak, stone = tones
    shape, middle = Build(), THICK / 2
    spans = ((-WIDE, -SIDE - SIDE_HALF), (-SIDE + SIDE_HALF, -HALF), (HALF, SIDE - SIDE_HALF), (SIDE + SIDE_HALF, WIDE))
    for a, b in spans:
        shape.box(((a + b) / 2, middle, CEILING / 2), (b - a, THICK, CEILING), plaster)
    for x, half in ((-SIDE, SIDE_HALF), (0.0, HALF), (SIDE, SIDE_HALF)):
        shape.box((x, middle, SILL / 2 - 0.02), (2 * half, THICK, SILL - 0.04), plaster)
        shape.box((x, middle, (HEAD + CEILING) / 2), (2 * half, THICK, CEILING - HEAD), plaster)
        shape.box((x, THICK / 2 - 0.05, SILL - 0.02), (2 * half, THICK + 0.18, 0.04), oak)
        for side in (-1, 1):
            shape.box((x + side * (half + 0.06), -0.015, (SILL + HEAD) / 2), (0.12, 0.05, HEAD - SILL), oak)
        shape.box((x, -0.02, HEAD + 0.08), (2 * half + 0.36, 0.08, 0.16), oak)
    shape.box((0, (THICK + EDGE) / 2 + 0.02, SILL - 0.07), (2 * WIDE, EDGE - THICK - 0.04, 0.14), stone)
    shape.box((0, THICK + 0.05, -0.6), (2 * WIDE, 0.1, 1.6), stone)
    return shape.obj("landing_wall")


def _panes(at, size, tones):
    """One leaf: a frame and its bars round clear glass. at: (hinge x, y, yaw). size: (width, low, high)."""
    (x, y, yaw), (wide, low, high), (frame, glass) = at, size, tones
    shape = Build()
    for px in (0.03, wide - 0.03):
        shape.box((px, 0, (low + high) / 2), (0.06, 0.05, high - low), frame)
    rails = [low + 0.04, *(low + (high - low) * k / 4 for k in (1, 2, 3)), high - 0.04]
    for k, z in enumerate(rails):
        shape.box((wide / 2, 0, z), (wide - 0.1, 0.045 if k in (0, 4) else 0.03, 0.08 if k in (0, 4) else 0.03), frame)
    shape.box((wide / 2, 0, (low + high) / 2), (wide - 0.1, 0.006, high - low - 0.1), glass)
    leaf = shape.obj("casement", (x, y, 0))
    leaf.rotation_euler = (0, 0, yaw)
    return leaf


def _windows():
    tones = kit.mat("#3A2A22", rough=0.5), kit.mat("#8FA0C8", alpha=0.06, rough=0.05)
    _panes((-HALF, 0.02, -math.radians(99)), (HALF - 0.01, SILL + 0.02, HEAD - 0.02), tones)
    _panes((HALF, 0.02, math.pi + math.radians(99)), (HALF - 0.01, SILL + 0.02, HEAD - 0.02), tones)
    for x in (-SIDE, SIDE):
        _panes((x - SIDE_HALF, 0.12, 0), (SIDE_HALF, SILL + 0.02, HEAD - 0.02), tones)
        _panes((x, 0.12, 0), (SIDE_HALF, SILL + 0.02, HEAD - 0.02), tones)


def _door_wall(tones):
    plaster, oak, dark = tones
    shape, y = Build(), DOOR - 0.15
    for side in (-1, 1):
        shape.box((side * (WIDE + GAP) / 2, y, CEILING / 2), (WIDE - GAP, 0.3, CEILING), plaster)
        shape.box((side * (GAP + 0.07), y, LINTEL / 2), (0.14, 0.42, LINTEL), dark)
        shape.box((side * (GAP + 0.55), DOOR + 0.14, LINTEL / 2), (0.78, 0.05, LINTEL - 0.02), oak, turn=side * 0.12)
    shape.box((0, y, (LINTEL + CEILING) / 2), (2 * GAP, 0.3, CEILING - LINTEL), plaster).box((0, y, LINTEL + 0.07), (2 * GAP + 0.28, 0.42, 0.14), dark)
    return shape.obj("landing_door")


def _room(tones):
    plaster, oak, dark = tones
    shape, deep = Build(), THICK - DOOR
    for side in (-1, 1):
        shape.box((side * (WIDE + 0.1), DOOR / 2 + 0.1, CEILING / 2), (0.2, deep + 0.4, CEILING), plaster)
        shape.box((side * (WIDE - 0.02), DOOR / 2, 0.5), (0.04, -DOOR, 1.0), oak)
        shape.box((side * (WIDE - 0.03), DOOR / 2, 1.03), (0.08, -DOOR, 0.06), dark)
        for y in (-3.4, -2.3, -1.2, -0.2):
            shape.box((side * (WIDE - 0.05), y, 0.55), (0.04, 0.09, 0.86), dark)
            shape.box((side * (WIDE - 0.04), y, 2.8), (0.08, 0.22, 3.2), oak)
        for a, b in ((HALF + 0.14, SIDE - SIDE_HALF - 0.14), (SIDE + SIDE_HALF + 0.14, WIDE)):
            shape.box((side * (a + b) / 2, -0.02, 0.5), (b - a, 0.04, 1.0), oak)
            shape.box((side * (a + b) / 2, -0.03, 1.03), (b - a, 0.07, 0.06), dark)
    shape.box((0, DOOR / 2, CEILING + 0.1), (2 * WIDE + 0.4, deep + 0.6, 0.2), plaster)
    for y in (-3.2, -1.6, 0.0):
        shape.box((0, y - 0.1, CEILING - 0.12), (2 * WIDE, 0.22, 0.24), dark)
    for x in (-2.1, 2.1):
        shape.box((x, DOOR / 2, CEILING - 0.06), (0.16, -DOOR, 0.12), dark)
    return shape.obj("landing_room")


def build():
    plaster, oak, dark, stone = finish.plaster(WALL), kit.wood(OAK), kit.wood(DARK), finish.plaster("#57525E")
    Build().box((0, (DOOR - 2.6) / 2, -0.05), (2 * WIDE, 2.6 - DOOR, 0.1), finish.planks("#8D6645")).obj("landing_floor", (0, 0, 0))
    _window_wall((plaster, oak, stone))
    _windows()
    _door_wall((plaster, oak, dark))
    _room((plaster, oak, dark))


def spill():
    """The hall's light, through the door behind us."""
    return [kit.lamp("AREA", ((0.2, DOOR - 1.2, 2.3), (0, -1.6, 0.0)), (150, "#FFC890", 1.0))]


def neon():
    """The city's light, through the open window: one lamp from each side, and the wash on the floor."""
    return [kit.lamp("AREA", ((-2.3, 1.9, 2.0), (0, 0.4, 0.5)), (60, "#FF6A9E", 0.9)),
            kit.lamp("AREA", ((2.5, 1.7, 2.4), (0, 0.4, 0.5)), (60, "#6E8CFF", 1.0)),
            kit.lamp("AREA", ((0.4, 2.2, 3.6), (0, -1.2, 0.0)), (130, "#6E78FF", 1.6))]
