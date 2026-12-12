"""Intro, 8.59-13.74: the cage nobody looks at, and the bird that flies."""

import math

from mathutils import Euler, Matrix, Quaternion, Vector

from . import casting, finish, kit, people, props, room, writing
from .build import Build
from .clock import lin, mix, path, pulse, seg, spring, talk
from .registry import shot

CHIEF = (0, 283)          # his row and where along it
FLICK = 9.46              # the finger reaches the door
AJAR, OPEN = -0.16, -2.25  # the door's angle before and after
CAGE = (0.17, 0.42)       # radius, height


def _flat(name, spot, sitter):
    """A thing laid on the desk, square to its sitter."""
    thing = name()
    thing.location = spot
    thing.rotation_euler = (0, 0, room.facing(sitter) + math.pi)
    return thing


class Cage:
    """On the desk, its door half open. Knows where the door's free edge is at any angle."""

    def __init__(self, s, spot, yaw):
        self.body, self.door = props.cage(*CAGE, 12)
        s.put(self.body, spot, turn=(0, 0, yaw))
        self._place = Matrix.Translation(spot) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Translation(self.door.location)

    def edge(self, angle, height=0.5):
        """(a point of the free edge, outward from the hinge, the way it moves as the door opens)."""
        at = self._place @ Matrix.Rotation(angle, 4, "Z")
        turn = at.to_3x3()
        return at @ Vector((CAGE[0] * 0.72, 0, CAGE[1] * height)), turn @ Vector((1, 0, 0)), turn @ Vector((0, -1, 0))


def _swing(t):
    """The door: ajar, pulled by the finger, let go, overshoots, settles."""
    if t < FLICK:
        return AJAR
    return AJAR + (OPEN - AJAR) * spring(t, FLICK, 6.5)


def _finger(t, cage):
    """(wrist, way, hand shape) of the hand that flicks the door: hooked on its edge, pulls it along, lets go."""
    held = min(t, FLICK + 0.07)
    edge, out, along = cage.edge(_swing(held), 0.42)
    near, gone = seg(t, 9.0, 9.36), seg(t, FLICK + 0.07, FLICK + 0.3)
    back = seg(t, FLICK + 0.45, FLICK + 1.0)
    wrist = edge + out * (0.128 + 0.06 * (1 - near) + 0.075 * gone) + along * (0.02 - 0.012 * near) + Vector((0, 0, 0.035))
    wrist += Vector((0, 0, -0.108)) * back + out * 0.05 * back
    way = -out * (1 - 0.6 * gone) + along * (0.75 * gone - 0.15) + Vector((0, 0, -0.2))
    return wrist, way, "relaxed" if back > 0.4 or near < 0.4 else "flat" if 0.3 < gone and back < 0.2 else "pinch"


@shot("A3", 8.59, 11.0)
def a3(s):
    _, slate = room.hall(s, "day", written=True)
    chief = casting.seated(*CHIEF, "chief")
    crew = [casting.seated(0, a, i) for i, a in ((4, 276), (1, 269.5), (2, 263), (5, 256.5), (0, 291.5), (3, 298))]
    casting.audience(range(4), [CHIEF, *((0, a) for a in (276, 269.5, 263, 256.5, 291.5, 298))])
    here = Vector(chief.root.location)
    yaw = room.facing(here)
    ahead = Vector((math.sin(yaw), -math.cos(yaw), 0))
    beside = Vector((-ahead.y, ahead.x, 0)) * -1
    chief.root.location = here + ahead * 0.16  # on the edge of his bench, to reach
    cage = Cage(s, Vector(room.desk_spot(0, CHIEF[1] + 4.1, 0.19)), yaw + math.pi * 0.34)
    board = _flat(people.clipboard, Vector(room.desk_spot(0, CHIEF[1] - 0.7, 0.2)) + Vector((0, 0, 0.005)), here)
    pen = Build().tube([(0, -0.07, 0), (0, 0.07, 0)], 0.005, kit.mat("#22304A", rough=0.2), round=True).obj("pen")
    s.put(pen, board.location + Vector((0.05, 0.02, 0.013)), turn=(0, 0, 0.5))
    rest = Vector(board.location) - beside * 0.12 - ahead * 0.06 + Vector((0, 0, 0.066))
    kit.lamp("AREA", (here + ahead * 3.2 + Vector((1.6, 0, 2.6)), here + Vector((0, 0, 1.4))), (60, "#FFE0B8", 1.0))

    def show(t):
        turn = seg(t, 9.15, 9.45) - 0.35 * seg(t, 10.2, 10.6)
        say = talk(t) * (t < 9.3 or 9.9 < t < 10.5)
        chief.look(0.62 - 0.1 * turn, 0.06, 0.05 * turn).glance(0.9, 0.1).speak(say * 0.8).mood(-0.1 + 0.25 * turn, -0.5)
        wrist, way, shape = _finger(t, cage)
        chief.reach(0, wrist, way=way, palm=(0.3, 0.5, -0.8), pole=(0.9, -0.5, -0.6), hand=shape)
        chief.reach(1, rest, way=ahead - beside * -0.3, palm=(0, 0, -1))
        for i, person in enumerate(crew):
            person.look(0.12 * math.sin(i * 2.1), 0.04 * math.sin(t * 0.8 + i)).glance(0.4 * math.sin(i * 3), -0.1).mood(0, -0.3)
            casting.rest_hands(person)
        cage.door.rotation_euler = (0, 0, _swing(t))
        whip = (1 - lin(t, 8.5, 9.0)) ** 2.4
        eye = here + ahead * 2.4 + beside * 0.42 + Vector((0, 0, 1.56))
        target = here + beside * 0.14 + Vector((0, 0, 1.49))
        away = Matrix.Rotation(1.0 * whip, 3, "Z") @ (target - eye)
        s.cam(eye, eye + away, 45, focus=mix(tuple(here + Vector((0, 0, 1.5))), tuple(cage.body.location), 0.35), fstop=5.0)
    show.blur = [(8.55, 9.0, 32)]
    return show


def _feather():
    """A fallen covert: a curved blade with a pale shaft."""
    blade, shaft, shape = finish.hair("#2C8C96"), kit.mat("#D8D2BC", rough=0.5), Build()
    spine = [Vector((0, 0.28 * k / 20 - 0.14, 0.02 * math.sin(math.pi * k / 20))) for k in range(21)]
    rows = []
    for k, p in enumerate(spine):
        wide = 0.04 * math.sin(math.pi * min(0.04 + k / 20 * 0.98, 1)) ** 0.7 * (0.55 + 0.45 * min(k / 6, 1))
        rows.append([p + Vector((wide * j / 4, -0.012 * abs(j) / 4, -0.006 * (j / 4) ** 2)) for j in range(-4, 5)])
    shape.sheet(rows, (blade, True)).tube([p + Vector((0, 0, 0.0012)) for p in spine], [0.0022 - 0.0016 * k / 20 for k in range(21)], shaft, sides=8)
    return shape.obj("feather")


LEAP, GONE = 12.05, 13.0
EDGE = (0.0, 1.15, 1.055)  # of the lectern, where he stands
FLIGHT = ((LEAP, EDGE), (12.3, (0.03, 1.06, 1.3)), (12.55, (0.12, 0.78, 1.72)), (12.8, (0.3, -0.1, 2.35)), (GONE, (0.6, -2.4, 3.6)))
FEATHER, NEAREST = 0.8, 0.026  # its size, and how far from the lens it ends


def _flight(t):
    """(place, lean, fold, crouch) of the bird. The wings beat down as he climbs, and each beat lifts him."""
    sink = seg(t, 11.5, 11.95) * (1 - seg(t, LEAP - 0.02, LEAP + 0.08))
    beat = 0.5 - 0.5 * math.cos(2 * math.pi * (t - LEAP) * 4.5)
    opened = seg(t, LEAP - 0.05, LEAP + 0.14)
    fold = 1 - opened * (0.17 + 0.28 * beat)
    return path(t, FLIGHT), 0.85 * seg(t, LEAP, LEAP + 0.35), fold, sink


def _drift(s, feather, when):
    """The feather rocks down from above the frame and ends flat on the lens. when: (t, eye, the way the camera looks).

    It is placed on the picture (1 is the frame's edge) and by its distance, which shrinks by the same share every frame.
    """
    t, eye, ahead = when
    age = lin(t, 12.45, 13.66)
    sway = math.sin(age * 10.0) * (1 - age)
    right = ahead.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(ahead)
    across, above, far = 0.1 + 0.42 * sway, 1.75 * (1 - age) ** 1.35 + 0.08 * abs(sway), 1.5 * (NEAREST / 1.5) ** age
    spot = eye + (ahead + right * across * (1 - age) * 1.06 + up * above * 0.6) * far
    loose = Euler((0.9 + 0.5 * sway, 0.7 * sway + 0.25, 0.4 + 1.1 * age)).to_quaternion()
    flat = ahead.to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), 1.35)
    s.put(feather, spot, scale=FEATHER, shown=t > 12.45, turn=loose.slerp(flat, seg(t, 12.9, 13.55)).to_euler())


@shot("A4", 11.0, 13.74)
def a4(s):
    room.hall(s, "day", written=True)
    writing.bench()
    writing.lectern()
    feather = _feather()
    kit.lamp("AREA", ((1.0, -0.5, 1.5), (0.05, 1.15, 1.25)), (14, "#FFE3BE", 0.8))  # his face

    def show(t):
        place, lean, fold, sink = _flight(t)
        glance = seg(t, 11.15, 11.4) - seg(t, 11.5, 11.8)
        s.bird(t, base="meek", at=place, lean=lean, crouch=0.9 * sink, fold=fold, raise_foot=0.0, grip=0.0, posture=0.12,
               head_yaw=0.35 * glance, head_pitch=0.12 * sink - 0.25 * lean, tail_lift=0.25 * seg(t, LEAP, LEAP + 0.2), breath=0.5 + 0.5 * math.sin(t * 2))
        eye, look = Vector((0.36, 0.46, 0.84)), Vector(mix((0.06, 1.15, 1.24), (-0.34, 2.41, 3.5), seg(t, 12.0, 12.75)))
        _drift(s, feather, (t, eye, (look - eye).normalized()))
        s.cam(eye, look, 18, shake=0.004 * pulse(t, LEAP, 8), t=t)
    show.blur = [(12.0, 12.45, 18), (12.45, 13.72, 8)]
    return show
