"""The panel's room, seen for half a second from outside: the five of them round a table, still debating."""

from ... import finish, kit
from ...build import Build
from ...people import Person
from .front import MEETING, STOREY, THICK

FLOOR = STOREY * 2
SEATS = ((-1.75, 2.55, 0.15), (-0.62, 2.75, 0.05), (0.62, 2.75, -0.05), (1.75, 2.55, -0.15), (2.5, 1.75, -1.2))   # x, y, yaw
TOP = 0.79


def _room():
    wall, shape = finish.plaster("#8A6A48"), Build()
    (x0, x1), deep = (MEETING[0] - 0.5, MEETING[1] + 0.5), 4.4
    middle, wide = (x0 + x1) / 2, x1 - x0
    shape.box((middle, THICK + deep / 2, FLOOR + 0.02), (wide, deep, 0.06), finish.planks("#5A3A26")).box((middle, THICK + deep / 2, FLOOR + 3.3), (wide, deep, 0.1), wall)
    shape.box((middle, THICK + deep, FLOOR + 1.6), (wide, 0.1, 3.3), wall)
    for x in (x0, x1):
        shape.box((x, THICK + deep / 2, FLOOR + 1.6), (0.1, deep, 3.3), wall)
    shape.obj("meeting_room")
    board = Build().box((0, THICK + deep - 0.08, FLOOR + 1.75), (3.6, 0.05, 1.3), kit.wood("#4E2E18")).box((0, THICK + deep - 0.11, FLOOR + 1.75), (3.4, 0.02, 1.15), kit.mat("#24352E", rough=0.7))
    board.obj("meeting_board")


def _table():
    oak, dark, shape = kit.wood("#7A4A24"), kit.wood("#4E2E18"), Build()
    shape.box((0, 1.95, FLOOR + TOP - 0.02), (4.2, 0.9, 0.04), oak).box((0, 1.95, FLOOR + TOP - 0.09), (4.0, 0.75, 0.1), dark)
    for x in (-1.9, 1.9):
        for y in (1.6, 2.3):
            shape.box((x, y, FLOOR + TOP / 2 - 0.05), (0.08, 0.08, TOP - 0.1), dark)
    for k, (x, y) in enumerate(((-1.5, 1.95), (-0.6, 2.05), (0.4, 1.9), (1.3, 2.05))):
        shape.box((x, y, FLOOR + TOP + 0.002), (0.21, 0.297, 0.004), kit.mat("#F3EBDC", rough=0.9), turn=0.2 * (k - 1))
        shape.tube([(x + 0.3, y, FLOOR + TOP), (x + 0.3, y, FLOOR + TOP + 0.12)], [0.03, 0.036], kit.mat("#9FB8D8", alpha=0.35, rough=0.05), sides=16)
    shape.obj("meeting_table")
    for x, y, yaw in SEATS:
        chair = Build().box((0, 0.02, 0.44), (0.46, 0.46, 0.05), dark).box((0, 0.27, 0.8), (0.44, 0.05, 0.62), dark)
        for dx in (-0.19, 0.19):
            for dy in (-0.18, 0.24):
                chair.box((dx, dy, 0.21), (0.045, 0.045, 0.42), dark)
        chair.obj("meeting_chair", (x, y, FLOOR + 0.05)).rotation_euler = (0, 0, yaw)


def build():
    """Returns the five people, seated, facing the window's side."""
    _room()
    _table()
    shape = Build()
    for x in (-1.3, 1.3):
        shape.disc((x, 2.0, FLOOR + 2.6), 0.16, kit.mat("#FFE2B4", glow=3.0)).rod(((x, 2.0, FLOOR + 2.65), (x, 2.0, FLOOR + 3.25)), 0.012, kit.brass())
        shape.tube([(x, 2.0, FLOOR + 2.61), (x, 2.0, FLOOR + 2.8)], [0.22, 0.04], kit.mat("#3A2A22", rough=0.5), sides=24)
        kit.lamp("POINT", ((x, 2.0, FLOOR + 2.4), (0, 0, 0)), (70, "#FFC890", 0.12))
    shape.obj("meeting_lamps")
    kit.lamp("AREA", ((0, 0.9, FLOOR + 2.9), (0, 2.6, FLOOR + 1.1)), (40, "#FFD0A0", 1.0))
    people = []
    for k, (x, y, yaw) in enumerate(SEATS):
        people.append(Person(k, "sit").put((x, y, FLOOR + 0.05), yaw))
    return people


