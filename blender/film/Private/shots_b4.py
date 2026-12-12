"""Verse 1, 30.88-42.88: the headlines, the professor's nod, and the panel that laughs as one."""

import math

from mathutils import Vector

from . import casting, holding, kit, people, room, writing
from .build import Build
from .clock import BEAT, FIRST, FPS, lin, mix, path, pulse, seg, spring, talk
from .registry import shot

CHIEF = 270.0
LIFT = FIRST + 72 * BEAT                          # the beat B6 begins on
# who reads a newspaper: ((place: the floor, or row and degrees), look, beat their paper goes up on, edition)
STANDING = (((1.12, -2.9), 0, 1, 0), ((-1.18, -3.7), 3, 2, 1), ((1.2, -4.75), 4, 4, 2), ((-1.22, -5.5), 1, 5, 3))
SEATED = (((0, 262.6), 5, 3, 1), ((0, 277.4), 2, 3, 0), ((0, 255.4), 3, 1, 2), ((0, 284.6), 0, 2, 3), ((0, 248.2), 1, 2, 0), ((0, 291.8), 4, 4, 1),
          ((1, 266.4), 1, 5, 3), ((1, 273.6), 4, 4, 2), ((1, 259.8), 0, 3, 0), ((1, 280.4), 5, 1, 1), ((1, 253.0), 2, 1, 3), ((1, 287.2), 3, 3, 2),
          ((2, 270.0), 2, 2, 0), ((2, 263.8), 3, 4, 1), ((2, 276.2), 0, 5, 3), ((2, 257.6), 5, 2, 2), ((2, 282.4), 1, 3, 1))


class Reader:
    """Somebody with an open newspaper in both hands, who talks over it until they put it up in front of their face."""

    def __init__(self, who):
        place, look, beat, edition = who
        if len(place) == 2 and isinstance(place[1], float) and isinstance(place[0], int):
            spot, stance = room.row_spot(*place), "sit"
        else:
            spot, stance = (*place, 0.0), "stand"
        self.person = people.Person(look, stance).put(spot, room.facing(spot) if stance == "sit" else math.pi)
        self.paper = holding.Thing(holding.newspaper(edition), self.person)
        self.at, self.seed = LIFT + beat * BEAT, look + 2 * beat

    def show(self, t):
        up, place = spring(t, self.at - 0.12, 17.0), self.person.place()
        turn = place.to_3x3().normalized()
        tilt = mix(1.0, 0.12, up)
        spot = place @ Vector((0, mix(-0.46, -0.43, up), mix(1.345, 1.6, up)))
        rustle = 0.012 * math.sin(t * 9 + self.seed)
        self.paper.put(spot, turn @ Vector((1, 0, rustle)), turn @ Vector((0, -math.sin(tilt), math.cos(tilt))))
        for side, sign in enumerate(people.SIDES):
            holding.grasp(self.paper, side, ((sign * holding.NEWS[0] / 2 - sign * 0.004, -0.1), (-sign * 0.8, 0.6)), z=-0.035, front=False,
                          pole=turn @ Vector((sign * 0.6, 0.2, -1.0)))
        self.person.look(0.14 * math.sin(t * 2.3 + self.seed), 0.1 - 0.04 * up).speak(talk(t * 1.2, self.seed)).mood(0.1, -0.3)
        self.person.glance(0, -0.5)


def _read(person, page, how):
    """Both hands hold the proof by its lower corners. how: (middle in the body's space, how far its top leans away from him)."""
    place, (middle, tilt) = person.place(), how
    turn = place.to_3x3().normalized()
    page.put(place @ Vector(middle), turn @ Vector((-1, 0, 0)), turn @ Vector((0, -math.sin(tilt), math.cos(tilt))))
    for side, sign in enumerate(people.SIDES):
        x, y = -sign * (holding.PROOF[0] / 2 - 0.004), -holding.PROOF[1] * 0.3
        holding.grasp(page, side, ((x, y), (sign * 0.75, 0.66)), front=True, pole=turn @ Vector((sign * 0.7, 0.2, -1.0)))


HELD = (0.0, -0.47, 1.6)                          # the page's middle while he reads, in his own space


@shot("B6", 30.88, 34.31)
def b6(s):
    room.hall(s, "late", written=("scribble",))
    readers = [Reader(who) for who in (*STANDING, *SEATED)]
    chief = casting.seated(0, CHIEF, "chief")
    page = holding.Thing(holding.page(), chief)
    casting.audience(range(2, room.ROWS), [place for place, *_ in SEATED])
    _read(chief, page, (HELD, 0.06))
    place = chief.place()
    kit.lamp("AREA", (place @ Vector((-1.3, -2.2, 2.6)), place @ Vector((0, 0, 1.6))), (55, "#FFE4C4", 1.2))
    end, out = page.spot(0, 0.0), page.way(0, 0, -1)
    start = Vector((0.0, -0.9, 1.62))

    def show(t):
        for reader in readers:
            reader.show(t)
        _read(chief, page, (HELD, 0.06 + 0.004 * math.sin(t * 2)))
        chief.look(0, 0.12)
        go = lin(t, 30.88, 34.25)
        eye = start.lerp(end + out * 0.135, 0.5 * go + 0.5 * go ** 3)
        s.cam(eye, eye + Vector((0, -1, -0.015)).lerp(end - eye, seg(t, 33.4, 34.2)), 18, shake=0.008 * (1 - seg(t, 33.8, 34.25)), t=t)
    show.blur = [(33.2, 33.8, 8), (33.8, 34.0, 14), (34.0, 34.32, 32)]
    return show


@shot("B7", 34.31, 37.74)
def b7(s):
    room.hall(s, "late", written=("scribble",))
    chief = casting.seated(0, CHIEF, "chief")
    page = holding.Thing(holding.page(), chief)
    crew = [casting.seated(0, a, look) for a, look in ((262.6, 5), (277.4, 2))]
    casting.audience(range(1, 6), [])
    place = chief.place()
    kit.lamp("AREA", (place @ Vector((-1.3, -2.2, 2.6)), place @ Vector((0, 0, 1.6))), (55, "#FFE4C4", 1.2))

    def show(t):
        down = seg(t, 34.36, 35.05)
        _read(chief, page, (mix((0.068, -0.515, 1.62), (0.0, -0.45, 1.41), down), mix(0.0, 0.66, down)))
        caught = seg(t, 36.4, 36.58)
        nod = 0.2 * math.sin(math.pi * lin(t, 35.38, 35.9)) ** 2 + 0.16 * math.sin(math.pi * lin(t, 35.82, 36.32)) ** 2
        no = 0.3 * math.sin((t - 36.62) * 8.2) * seg(t, 36.6, 36.75) * (1 - seg(t, 37.45, 37.74))
        chief.look(0.1 + no, 0.2 * (1 - caught) + nod - 0.04 * caught, 0)
        aside = seg(t, 36.36, 36.46) * (1 - seg(t, 36.62, 36.72))
        chief.glance(0.85 * aside, -0.75 * (1 - caught) - 0.1 * caught)
        chief.mood(mix(0.1 + 0.6 * seg(t, 35.3, 35.6), -0.9, caught), mix(0.1 + 0.5 * seg(t, 35.35, 35.6), -0.7, caught)).speak(0.45 * pulse(t, 36.42, 6))
        for person in crew:
            person.look(0.1, 0.0).mood(0, -0.3)
            casting.rest_hands(person)
        eye, target = place @ Vector((0.075, -0.83, 1.672)), place @ Vector((0.05, 0.0, 1.665))
        s.cam(eye, target, mix(39, 30, seg(t, 34.4, 35.1)), focus=mix(tuple(page.spot(0, 0)), tuple(place @ Vector((0, -0.16, 1.67))), down), fstop=4.0)
    show.blur = [(34.3, 35.1, 10), (35.38, 37.74, 4)]
    return show


PERCH = (2.1, 4.1, 1.4)                           # the top of the stand he is put on
NEAR = {"left": (1, 274.1, 4, -1.8), "right": (1, 278.85, 0, 1.6)}  # two who turn to each other: row, degrees, look, turn


def _perch():
    """A round stand with a top for both feet."""
    oak, dark, shape = kit.wood("#7A4A24"), kit.wood("#4A2A16"), Build()
    x, y, top = PERCH

    def ring(r, z):
        return [(x + r * math.cos(a), y + r * math.sin(a), z) for a in (2 * math.pi * k / 48 for k in range(48))]
    shape.shut([ring(r, z) for r, z in ((0.2, 0.0), (0.2, 0.03), (0.16, 0.05), (0.035, 0.07))], (dark, True))
    shape.shut([ring(r, z) for r, z in ((0.03, 0.06), (0.026, 0.5), (0.036, 0.62), (0.026, 0.74), (0.03, top - 0.04))], (oak, True))
    shape.shut([ring(r, z) for r, z in ((0.07, top - 0.06), (0.125, top - 0.032), (0.13, top - 0.014), (0.125, top), (0.01, top))], (dark, False))
    return shape.obj("perch")


CREW = ((1, 268.6, 1, 0.1), (1, 285.2, 2, -0.1), (1, 263.2, 3, 0.5), (1, 290.6, 5, -0.2), (0, 271.0, 2, 0.1), (0, 277.6, 3, -0.5), (0, 264.6, 0, 0.2), (0, 284.0, 1, 0.3))


FLY = ((37.74, (0.98, -10.5, 2.95, 1.3, -1.9, 26)), (38.5, (1.0, -10.3, 2.86, 1.4, -1.2, 27)), (39.1, (1.04, -8.2, 2.6, 1.7, 1.1, 34)),
       (39.8, (1.76, 0.3, 1.9, 2.24, 1.6, 68)), (40.3, (1.82, 1.02, 1.82, 2.28, 1.6, 78)))  # eye, then x and z of what it looks at, the lens


@shot("B8", 37.74, 42.88)
def b8(s):
    _, slate = room.hall(s, "cool", written=("scribble", "box"))
    writing.bench()
    writing.lectern()
    _perch()
    crew = [(casting.seated(row, a, look), turn) for row, a, look, turn in (*NEAR.values(), *CREW)]
    for person, turn in crew:
        person.put(Vector(person.root.location) + Vector((0, 0, person.drop * person.style.height)), person.root.rotation_euler.z + turn * 0.25)
    for person, _ in crew:
        person.neck.rotation_mode = "XYZ"  # their heads go back whichever way they are turned
    crowd = casting.audience((0, 1), [(row, a) for row, a, *_ in (*NEAR.values(), *CREW)])
    kit.lamp("SPOT", ((1.6, -9.5, 8.5), (PERCH[0], PERCH[1], 1.8)), (4400, "#FFF0D8", 9))
    kit.lamp("AREA", ((1.2, -6.6, 4.2), (1.0, -9.2, 2.1)), (70, "#E8E4F4", 1.6))
    heads = [(pair[0], pair[0].location.z, pair[1]) for pair in crowd]

    def show(t):
        slate.at(t * FPS)
        shake = math.sin(t * 21)
        for person, turn in crew:
            casting.laugh(person, t)  # the one exact unison in the film
            person.look(turn * 0.68, (-0.34 if abs(turn) > 1 else -0.16) + 0.05 * shake)
        for root, _, head in heads:
            head.rotation_euler = (-0.16 + 0.05 * shake, 0, 0)
        turn = seg(t, 40.2, 40.75)
        s.bird(t, base="meek", at=PERCH, wear=("medal",), tail_lift=-0.45, crest=0.35, head_yaw=mix(-0.55, 0.08, turn),
               head_pitch=mix(0.12, -0.04, turn), eye=mix(0.6, 1.0, turn), breath=0.5 + 0.5 * math.sin(t * 2))
        *eye, x, z, lens = path(t, FLY)
        s.cam(eye, (x, PERCH[1], z), lens, focus=(PERCH[0], PERCH[1] - 0.05, 1.65), fstop=8.0)
    show.blur = [(38.4, 40.2, 12)]
    return show

