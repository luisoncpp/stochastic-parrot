"""Verse 1, 13.74-20.59: the medal he ignores, and the proof nobody looks at."""

import math

import stochastic
from mathutils import Vector

from . import drawing, holding, kit, people, room, scribble, writing
from .clock import BEAT, FPS, lin, mix, moves, seg
from .registry import shot

FOOT, POSTURE = ((-1.605, 4.797), (-1.66, 4.857)), 0.3  # his planted foot on the bench, while they decorate him and as he writes
DOWN = (0.25, 0.58)                             # how his head turns and bends to look at what he writes
FACING = (math.pi + 0.95, math.pi + 0.4)        # his yaw while they decorate him, and as he writes
BACK = (15.1, 15.55)                            # he goes back to writing
HELD, LET_GO = 0.28, 14.86                     # how high the ribbon starts, when the hands leave it
GIVER = ((-1.2, 4.24, writing.BENCH / 2), math.pi + 0.62)  # he stands on the lower step behind the bird: where, his yaw


def _board(s, *layers):
    _, slate = room.hall(s, "day", written=("scribble", *layers))
    writing.bench()
    writing.lectern()
    writing.wash()
    return slate


def _target(t):
    x, z, off = scribble.tip(t)
    return (x, drawing.FACE - 0.001 - off, z)


def _place(yaw, foot=FOOT[1]):
    """Where his root is for his planted foot to stay put."""
    dx, dy = writing.turned(writing.PLANTED, yaw)
    return (foot[0] - dx, foot[1] - dy, writing.BENCH), yaw


def _writing(t, pose):
    """(place, fields of his pose) while he writes at the board."""
    x, _, z = _target(t)
    middle = scribble.spot(*scribble.RING[0])
    fields = {"posture": POSTURE, "head_yaw": DOWN[0] - 1.4 * (x - middle[0]), "head_pitch": DOWN[1] - 1.6 * (z - middle[1]), "breath": 0.5 + 0.5 * math.sin(t * 1.6), "tail_sway": -0.25, "crest": 0.35, "foot_turn": 1.1}
    place = _place(FACING[1])
    return place, writing.touching((x, _target(t)[1], z), place, fields | pose)


def _decorated(t):
    """(place, pose) in B1: he stands for it with his eyes on the board, then hops round and goes on writing."""
    turned = seg(t, *BACK)
    _, pose = _writing(t, {"posture": mix(0.42, POSTURE, seg(t, BACK[0] - 0.05, BACK[1]))})
    pose |= {"reach": tuple(v * seg(t, BACK[0] + 0.1, BACK[1] + 0.12) for v in pose["reach"]), "foot_turn": 1.1 * turned, "tail_sway": mix(-0.45, -0.25, turned),
             "head_yaw": mix(0.1, pose["head_yaw"], turned), "head_pitch": pose["head_pitch"] * turned, "crest": mix(-0.9, 0.35, seg(t, 14.95, 15.3)), "medal_lift": HELD * (1 - seg(t, 13.8, LET_GO - 0.06))}
    air = lin(t, BACK[0] + 0.08, BACK[1] - 0.06)
    hop, foot = math.sin(math.pi * air), mix(*FOOT, seg(air, 0, 1))
    (x, y, z), yaw = _place(mix(*FACING, turned) + 0.08 * math.sin(math.pi * lin(t, BACK[0] - 0.22, BACK[0] + 0.06)), foot)
    return ((x, y, z + 0.03 * hop), yaw), pose


def _ribbon(t, side):
    """Where a hand holds the ribbon. side: -1 his right, 1 his left."""
    place, pose = _decorated(t)
    (x, y, z), _ = stochastic.ribbon_spot(stochastic.Pose(**pose))
    return Vector(writing.seen(place, (side * x, y, z)))


def _present(person, t):
    """He lowers the ribbon over the bird's head with both hands, lets go, and brings them together to clap."""
    gone, turn = seg(t, LET_GO, LET_GO + 0.45), person.place().to_3x3().normalized()
    gap = holding.clapping(LET_GO + 0.45, BEAT, 0.1)
    for side, sign in enumerate(people.SIDES):
        meet = _chest(person) + turn @ Vector((sign * gap / 2, 0, 0))
        spot = _ribbon(min(t, LET_GO), sign).lerp(meet, gone) + turn @ Vector((sign * 0.1, 0.06, 0.06)) * math.sin(math.pi * gone)
        way, palm, pole = (Vector(x).lerp(Vector(y), gone) for x, y in (
            ((-sign * 0.25, -0.9, -0.1), (sign * 0.2, -0.75, 0.66)), ((-sign * 0.25, 0.0, -0.95), (-sign, 0.0, 0.0)), ((sign, 0.1, -0.45), (sign * 0.6, 0.2, -1.0))))
        person.bring(side, spot, holding.PINCH.lerp(Vector(holding.PALM), gone), way=turn @ way, palm=turn @ palm, pole=turn @ pole,
                     hand="pinch" if gone < 0.12 else "relaxed" if gone < 0.6 else "clap")


def _chest(person):
    """Where a standing person's palms meet."""
    ahead = person.place().to_3x3().normalized() @ Vector((0, -1, 0))
    return Vector(person.root.location) + ahead * 0.36 + Vector((0, 0, 1.2 * person.style.height))


JUDGES = ((4, (-2.0, 3.4), -0.1, 0.35), (1, (-0.45, 3.85), -0.5, 0.6))  # look, place, turn from facing the board, seed


def _judges():
    return [(people.Person(look).put((x, y, 0), math.pi - turn), seed) for look, (x, y), turn, seed in JUDGES]


def _applaud(person, t, seed):
    """Two palms meet, politely, once a beat."""
    holding.clap(person, _chest(person), holding.clapping(t, BEAT, seed))


@shot("B1", 13.74, 17.17)
def b1(s):
    slate = _board(s, "bars")
    judges = _judges()
    giver = people.Person(2)
    place, pose = _decorated(13.74)
    spot, out = stochastic.ribbon_spot(stochastic.Pose(**pose), 0.55)
    strand, off = Vector(writing.seen(place, spot)), Vector((*writing.turned(out, place[1]), 0))
    near = (-2.14, 4.83, 1.35, -1.6, 4.765, 1.27, 33)
    keys = (((13.74, (*(strand + off * 0.026), *(strand - off * 0.3), 46)), (14.5, near)),
            ((15.05, near), (16.2, (-2.94, 3.76, 1.46, -1.52, 4.9, 1.5, 26)), (17.17, (-3.06, 3.62, 1.48, -1.42, 4.9, 1.52, 26))))

    def show(t):
        slate.at(t * FPS)
        (root, yaw), pose = _decorated(t)
        s.bird(t, at=root, yaw=yaw, **pose | {"wear": ("medal", "chalk")})
        giver.put(*GIVER, lean=mix(0.36, 0.42, seg(t, 13.8, 14.8)) * (1 - seg(t, 14.95, 15.5)))
        giver.look(0, 0.35 - 0.2 * seg(t, 15.0, 15.5)).glance(0, -0.3).mood(-0.2, -0.2)
        if t < LET_GO + 0.45:
            _present(giver, t)
        else:
            _applaud(giver, t, 0.1)
        for person, seed in judges:
            person.look(0.0, 0.1).glance(0.0, -0.2).mood(0.0, -0.3)
            _applaud(person, t, seed)
        *eye, x, y, z, lens = moves(t, *keys)
        s.cam(eye, (x, y, z), lens, focus=(-1.62, 4.78, 1.3), fstop=mix(16.0, 11.0, seg(t, 14, 15)))
    show.blur = [(13.7, 14.3, 12), (14.3, 14.75, 6), (14.95, 16.1, 8)]
    return show


EYE, AHEAD = Vector((-3.04, 3.8, 1.46)), Vector((0.77, 0.64, 0.0)).normalized()  # B2's camera, and the way its judge looks
ASIDE = Vector((AHEAD.y, -AHEAD.x, 0.0))
TICK = (19.72, 19.98)


def _form(t):
    """(middle, up) of the clipboard: brought up into the picture, kept there."""
    low = 0.2 * (1 - seg(t, 18.55, 19.2))
    spot = EYE + AHEAD * (0.8 - 0.1 * low) + ASIDE * 0.235 + Vector((0, 0, -0.105 - low - 0.006 * math.sin(t * 1.6)))
    return spot, AHEAD * 0.62 + Vector((0, 0, 0.78))


def _nib(t, form):
    """The world point the pen's nib is on: over the box, down, along the tick, up."""
    x, y, z = holding.form_box(1)
    pieces, at = form.mark
    share = seg(t, *TICK)
    near = seg(t, 19.3, TICK[0] - 0.05) * (1 - seg(t, TICK[1] + 0.06, TICK[1] + 0.35))
    for k, piece in enumerate(pieces):
        piece.hide_render = share * len(pieces) < k + 0.6
    spot = at(share)
    away = 1 - near
    return form.spot(x + spot.x + 0.045 * away, y + spot.y - 0.03 * away, z + 0.001 + 0.03 * away)


@shot("B2", 17.17, 20.59)
def b2(s):
    slate = _board(s)
    x, z = scribble.spot(*scribble.RING[0])
    ring = (x, drawing.FACE, z)
    shaft = kit.lamp("SPOT", ((-2.4, -13.0, 9.0), ring), (0, "#FFCE88", 1.3))
    judge = people.Person(0).put(EYE + AHEAD * 0.4 + ASIDE * 0.42 - Vector((0, 0, EYE.z)), math.pi - math.atan2(AHEAD.x, AHEAD.y))
    form, pen = holding.Thing(holding.clipboard(), judge), holding.Pen(judge, 0)
    form.mark = holding.tick(1.0)
    for piece in form.mark[0]:
        piece.parent, piece.location = form.thing, holding.form_box(1)

    def show(t):
        slate.at(t * FPS)
        done = seg(t, 18.7, 19.3)
        (root, yaw), pose = _writing(t, {})
        pose["reach"] = mix(pose["reach"], (-0.05, -0.04, -0.28), done)  # down, off the circle, for the light to find it
        pose |= {"head_yaw": pose["head_yaw"] + 0.1 * done, "head_pitch": mix(pose["head_pitch"], 0.3, done), "wear": ("medal", "chalk")}
        s.bird(t, at=root, yaw=yaw, **pose)
        shaft.data.energy = 5200 * seg(t, 18.45, 18.95)
        spot, up = _form(t)
        form.put(spot, ASIDE, up)
        holding.grasp(form, 1, ((-0.117, -0.05), (0.75, 0.66)), thick=0.009, pole=-ASIDE * 0.6 - Vector((0, 0, 1)))
        pen.write(_nib(t, form), way=AHEAD * 0.75 - ASIDE * 0.5 + Vector((0, 0, 0.1)), palm=Vector((0, 0, -0.9)) - ASIDE * 0.35 + AHEAD * 0.2,
                  pole=ASIDE * 0.7 - Vector((0, 0, 1)))
        judge.look(0.15, 0.3)
        rise = seg(t, 17.2, 18.8)
        target = Vector(mix((-1.72, 4.9, 1.18), (-1.71, 4.9, 1.2), rise))
        s.cam(EYE + Vector((0, 0, mix(-0.05, 0.03, rise))), target, 48, focus=mix((-1.72, 4.9, 1.2), tuple(spot), seg(t, 19.0, 19.35)), fstop=4.5)
    return show
