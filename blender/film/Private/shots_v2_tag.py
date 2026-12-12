"""The tag: the Chief walks out on the meeting, which goes on. His chair turns, empty, and the curve has left the board."""

import math

from mathutils import Vector

from . import casting, kit, meeting, people, rescale, room, steps, tempo2
from .clock import lin, mix, pulse, seg, talk
from .registry import shot

PUSH, SPIN, FAST = 0.25, 4.2, 5.0              # seconds he pushes, seconds it turns after, radians a second when he lets go
AIM = 0.45                                     # how the chair is turned when he lets go
GO = Vector((0.87, -0.5, 0)).normalized()      # the way he walks out
START = Vector((2.4, 0.42, 0))                 # where he stands first
LETS_GO = tempo2.TAG + 3 * tempo2.BEAT         # the first three beats are his: he has had enough
TURNS = (1, 5, 0, 4)                           # who has the floor, four beats each, counted from the end


def _left(beats):
    """The time so many beats before verse 2."""
    return tempo2.START - beats * tempo2.BEAT


LANDS = _left(1)                               # when the chart's new axis is in place


def turn(t):
    """How far the swivel chair has turned. He rocks it, it speeds up in his hand, then friction stops it."""
    since = t - LETS_GO
    if since < 0:
        rock = 0.1 * math.sin(math.pi * lin(t, tempo2.TAG, LETS_GO - PUSH) * 2) ** 2
        return AIM + FAST * PUSH / 2 * (1 - max(since / PUSH + 1, 0) ** 2) - rock
    x = min(since / SPIN, 1.0)
    return AIM - FAST * SPIN / 3 * (1 - (1 - x) ** 3)


def walked(t):
    """Metres walked: he gathers speed, then keeps it."""
    since = max(t - LETS_GO + 0.3, 0)
    return 0.6 * since ** 2 if since < 1 else 0.6 + 1.2 * (since - 1)


def _leave(cast, t):
    """He tells them, waves it away, turns and walks off. His right hand is on the chair's back until it swings out of it."""
    chief, legs = cast
    since = t - LETS_GO
    away = seg(since, -0.45, 0.0)
    waves = seg(t, tempo2.TAG + 0.35, tempo2.TAG + 0.6) * (1 - away)
    swing = 0.2 * math.sin(walked(t) / 0.56 * math.pi) * away
    chief.put(START + GO * walked(t), mix(0.35, math.atan2(GO.x, -GO.y), away), 0.04)
    legs.walk(START, GO, walked(t))
    chief.look(mix(-1.0, 0.1, away), 0.1 - 0.06 * waves).mood(-0.7 + 0.4 * away, -0.5).speak(talk(t, 2) * (since < -0.5))
    chief.arm(1, mix(0.15, 1.25 + 0.2 * math.sin(t * 11), waves) + swing, -0.3 * waves)
    off = seg(since, 0.0, 0.3)
    if off == 1:
        chief.arm(0, 0.15 - swing)
        return
    hand = meeting.grip(turn(min(t, LETS_GO))).lerp(chief.place() @ Vector((-0.3, 0.05, 0.85)), off)
    chief.bring(0, hand, (0.0, -0.07, -0.01), way=(-0.8, 0.3, -0.5 - 0.5 * off), palm=(-0.3, 0.2, -1), pole=(0.2, -0.6, -1), hand="relaxed")


def _gesture(person, t, amount):
    """A hand comes up off the table and beats the argument out."""
    side = 1
    _, rest, ahead = people.rest(person.style, "sit")[people.SIDES[side]]
    high = Vector((0.27, -0.44, 1.46 + 0.05 * math.sin(t * 7.4)))
    way = Vector(ahead).lerp(Vector((0.35, -0.5, 0.75)), amount)
    person.bend(side, Vector(rest).lerp(high, amount), {"way": way, "palm": Vector((-0.9, -0.3, -0.6)).lerp(Vector((0, 0, -1)), 1 - amount),
                                                        "pole": Vector((0.8, 0.4, -0.7)), "hand": "relaxed"})


def _toward(person, spot):
    """How far a head must turn to face a spot."""
    to = person.inside(spot)
    return max(min(math.atan2(to.x, -to.y), 1.0), -1.0)


def _argue(crew, t):
    """They talk in turn and look at whoever does. When the chart fits again, the far side nods."""
    nod = 0.2 * math.sin(math.pi * lin(t, LANDS, _left(0.1))) ** 2
    pleased = seg(t, LANDS - 0.4, LANDS)
    for i, person in enumerate(crew):
        far, yaw, speaks = i < 3, 0.0, 0.0
        for k, who in enumerate(TURNS):
            opens, shuts = _left(16 - 4 * k), _left(12 - 4 * k)
            share = seg(t, opens - 0.2, opens + 0.2) * (1 - seg(t, shuts - 0.2, shuts + 0.2))
            spot = crew[TURNS[k - 1]] if who == i else crew[who]
            yaw += share * _toward(person, spot.root.location)
            speaks = max(speaks, share * (who == i))
        person.look(0.75 * yaw + 0.04 * math.sin(t * 1.1 + i), 0.06 + 0.03 * math.sin(t * 2.6 + i) + nod * far)
        person.mood(mix(0.25 * speaks - 0.1, 0.4, pleased * far), mix(-0.2, 0.5, pleased * far)).speak(speaks * talk(t, i))
        casting.rest_hands(person)
        _gesture(person, t, speaks)


@shot("E1", tempo2.TAG, tempo2.START)
def e1(s):
    room.hall(s, "dusk", written=True)
    chart = rescale.drawn()
    meeting.table()
    crew = []
    for i, place in enumerate(meeting.PLACES):
        meeting.chair(place)
        crew.append(people.Person(i, "sit").put(*meeting.seat_of(place)))
    swivel, chief = meeting.swivel(), people.Person("chief")
    cast, light = (chief, steps.Legs(chief)), meeting.lamp()
    kit.lamp("AREA", ((3.4, -1.2, 2.6), meeting.HINGE), (45, "#FFCF9A", 1.0))
    kit.lamp("AREA", ((-1.5, -3.0, 4.0), (-0.7, 1.5, 0.6)), (150, "#8E98E0", 2.5))

    def show(t):
        _argue(crew, t)
        _leave(cast, t)
        swivel.rotation_euler = (0, 0, turn(t))
        chart.show(rescale.LANDS + round((t - LANDS) * 24))
        dips = [pulse(t, _left(beats) + late, 16) for beats in (13, 12, 9, 8, 5, 4) for late in (0, 0.11)]
        light.data.energy = 260 * (1 - 0.45 * max(dips))
        s.cam((1.95, -4.6, 1.75), (0.05, 4.0, 2.19), 30, focus=(0.2, 1.5, 1.2), fstop=8)
    return show
