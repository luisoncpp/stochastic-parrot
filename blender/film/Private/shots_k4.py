"""Chorus 3: "Say it louder from your knees on the ground!" The rows bow in a wave, the top one first, and it reaches us on "ground". One of them ticks his form as he goes down."""

import math

from mathutils import Matrix, Vector

from . import holding, human, kit, room, sets
from .arena.Private import sitter
from .arena.Private.crowd import Crowd, look_of
from .clock import lin, mix, pulse, seg
from .registry import shot
from .tempo5 import GROUND, K4, K5, KNEES, throb

WHERE, KIND = 267.0, 2                       # the degrees of the one who ticks, in the front row, and his look
BOW = 0.62                                   # seconds a row takes to go down
FIRST, LAST = KNEES - 0.12, GROUND - 0.42    # when the top row and the front row start
TICK = (GROUND - 0.22, GROUND + 0.1)
NIB = holding.PINCH + holding.NIB * 0.05
SIZE = 1.5
LIFT = 0.035
EYES = ((1.25, -5.15, 1.66), (0.55, -5.2, 1.62))
AIMS = ((-0.2, -8.2, 1.66), (-0.42, -8.2, 1.66))


def fall(row, degrees, t):
    """How far down somebody in the rows is."""
    late = 0.05 * math.sin(7.7 * degrees + 3 * row)
    start = mix(LAST, FIRST, row / (room.ROWS - 1)) + (late if row else 0.0)
    down = seg(t, start, start + BOW)
    return down - 0.035 * math.sin(math.pi * min(max((t - start - BOW) / 0.45, 0), 1)) ** 2


class Ticker(sitter.Sitter):
    """The same body, with a pen in the right hand: its nib goes where it is told."""

    def __init__(self, look):
        self.nib = None
        super().__init__(look, ("pinch", "flat"))

    def _laid(self, side, how, pieces):
        if side > 0 or self.nib is None:
            return super()._laid(side, how, pieces)
        start, _, lift = how
        way = Vector((0.42, -0.9, -0.1)).normalized()
        turn = human.aim(way, Vector((0.12, -0.1, -0.98)))
        origin = self.nib - turn @ NIB
        elbow, wrist = human.solve(start, origin - way * 0.018, Vector((-math.cos(lift), 0.15, math.sin(lift))))
        self.grip = Matrix.Translation(wrist + way * 0.018) @ turn.to_matrix().to_4x4()
        return [sitter._moved(pieces[0], start, human.hang(elbow - start)), sitter._moved(pieces[1], elbow, human.hang(wrist - elbow)), sitter._moved(pieces[2], self.grip.translation, turn)]


class Expert:
    """Him, his form and his pen."""

    def __init__(self, degrees):
        look, spot = look_of(KIND), room.row_spot(0, degrees)
        self._degrees, self._rig = degrees, Ticker(look)
        self.body = kit.add(self._rig._mesh.copy(), (*spot[:2], spot[2] - human.DROP["sit"] * look.height))
        self.body.name, self.body.rotation_euler, self.body.scale = "ticker_body", (0, 0, room.facing(spot)), [look.height] * 3
        self.head = kit.add(sitter.face(look))
        self.head.name, self.head.parent, self.head.rotation_mode = "ticker_head", self.body, "ZXY"
        self.place = Matrix.LocRotScale(self.body.location, self.body.rotation_euler, self.body.scale)
        self.form = holding.clipboard()
        on_desk = self.place @ Vector((-0.2, -0.6, 0))
        self.form.location = (*on_desk[:2], room.desk_spot(0, degrees)[2] + 0.0042)
        self.form.rotation_euler = (0, 0, room.facing(spot) + math.pi - 0.12)
        self._sheet = Matrix.LocRotScale(self.form.location, self.form.rotation_euler, None)
        self.pen = holding.Pen(_Hands(self.body), 0).thing
        self._stroke()

    def _stroke(self):
        self._box = Vector(holding.form_box(1)) + Vector((0, 0, 0.0006))
        self.bits, self._along = holding.tick(SIZE)
        for bit in self.bits:
            bit.name, bit.parent, bit.location = "ticked", self.form, self._box

    def nib(self, t):
        """Where the pen's point is, in the world."""
        share, up = lin(t, *TICK), 1 - seg(t, TICK[0] - 0.3, TICK[0] - 0.03) + seg(t, TICK[1] + 0.05, TICK[1] + 0.4)
        spot = self._box + self._along(share)
        return self._sheet @ (spot + Vector((0.03, -0.02, 1.0)) * LIFT * up)

    def show(self, t):
        bow = 0.14 + 0.82 * fall(0, self._degrees, t)
        self._rig.nib = self.place.inverted() @ self.nib(t)
        self._rig.fill(self.body.data, bow, 0.0)
        self.pen.matrix_local = self._rig.grip
        place, pitch = self._rig.head(bow)
        self.head.location, busy = place, 1 - 0.6 * seg(t, TICK[1], TICK[1] + 0.4)
        self.head.rotation_euler = (pitch - 0.1 * busy, 0, -0.3 * busy)
        for k, bit in enumerate(self.bits):
            bit.hide_render = k + 1 > lin(t, *TICK) * len(self.bits)


class _Hands:
    """What holding.Pen needs of a person: something to hang the pen on."""

    def __init__(self, thing):
        self.hands = (thing, thing)


def _set(s):
    """(the crowd, what lights the room each frame)."""
    try:
        from .arena import Arena
    except ImportError:
        sets.hall(s, "throne")
        return Crowd(range(room.ROWS - 2)), lambda level: None
    hall = Arena(s)
    return hall.crowd, lambda level: hall.spots.show([level] * 16)


@shot("K4", K4, K5)
def k4(s):
    crowd, spots = _set(s)
    expert = Expert(crowd.clear(0, WHERE))
    s.camera.data.clip_start = 0.05
    desk = Vector(expert.form.location)
    for spot, power, code, size in (((-2.4, -4.6, 4.4), 190, "#FFCB8E", 1.2), ((2.6, -6.4, 3.0), 40, "#7F8CFF", 0.8)):
        kit.lamp("AREA", (spot, desk + Vector((0, -0.4, 0.2))), (power, code, size))
    kit.lamp("AREA", ((0, -5.5, 10.5), (0, -13, 3)), (2200, "#FFB866", 4.0))

    def show(t):
        crowd.act(bow=lambda row, degrees: fall(row, degrees, t), t=t)
        expert.show(t)
        spots(0.8 + 0.2 * throb(t))
        share = lin(t, K4, K5)
        near = seg(t, TICK[0] - 0.55, TICK[0] - 0.1)
        eye = Vector(EYES[0]).lerp(Vector(EYES[1]), share)
        s.cam(eye, Vector(AIMS[0]).lerp(Vector(AIMS[1]), share), 32, focus=mix((0.0, -11.0, 2.4), tuple(desk), near), fstop=mix(7.0, 4.0, near), shake=0.004 * pulse(t, GROUND, 7), t=t)
    return show
