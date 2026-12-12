"""Verse 2, Monday: he flicks a coin, explains, doesn't catch it. The lens drops with it; it rolls up and becomes F3's disc."""

import math

import numpy as np
from mathutils import Matrix, Vector

from . import casting, coin, human, kit, mint, people, tempo2, tradefloor, trading
from .clock import lin, mix, pulse, seg
from .registry import shot

ORIGIN = Vector((-0.5, -0.75, 0.0))         # where the coin ends, in the room
AHEAD = Vector((math.sin(coin.SKEW), -math.cos(coin.SKEW), 0))
LEFT, UP = Vector((math.cos(coin.SKEW), math.sin(coin.SKEW), 0)), Vector((0, 0, 1))
THUMB = (0.0535 + coin.THICK / 2, -0.056, -0.014)  # on top of a fist's thumb, in the hand's own space
PALM = (0.0, -0.06, -0.02)
DIP, JERK = 0.06, 2 * 0.06 / coin.UP        # how far the fist comes up under the coin, and how long it takes to reach the coin's speed
SHRUG, FALLS = tempo2.at(1, 3.0), tempo2.at(1, 4.4)   # the shoulders go up; the arms come down
LEAVES = ORIGIN + Vector(coin.centre(coin.LEAVES))
DISC = 0.336                                # F3's first frame: the disc's radius, in frame widths, in the middle of the frame
WIDE, RISE = 18, 0.36                       # the last lens; how much the middle of its frame climbs a metre away
AHEAD_BY, GROWS = 0.26, coin.LANDS + 0.7    # how far ahead of the rolling coin the lens keeps; when it starts to let it come
DROP = coin.LEAVES + 0.3                    # it leaves with the coin's fall and is down when the coin is


class Opening:
    """The right hand, opening from a fist through a grip, with no change of shape in one frame."""
    SHAPES = ("fist", "grip", "relaxed")

    def __init__(self, person):
        meshes = [human.hand(person.style, people.SIDES[0], name) for name in self.SHAPES]
        self._spots = [self._read(mesh) for mesh in meshes]
        self._hand, self._mesh = person.hands[0], meshes[0].copy()

    @staticmethod
    def _read(mesh):
        spots = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
        mesh.vertices.foreach_get("co", spots)
        return spots

    def show(self, amount):
        step = min(int(amount * 2), 1)
        a, b = self._spots[step:step + 2]
        self._mesh.vertices.foreach_set("co", a + (b - a) * (amount * 2 - step))
        self._mesh.update()
        self._hand.data = self._mesh


def _lift(t):
    """How far the fist is from where the coin leaves it: below, then up at the coin's own speed, then it settles."""
    if t < coin.LEAVES:
        x = max(t - coin.LEAVES + JERK, 0.0) / JERK
        return DIP * (x * x - 1)
    after = t - coin.LEAVES
    return 0.05 * math.sin(min(after * 20, math.pi)) - 0.03 * seg(after, 0.15, 0.45)


def _place(thing, t):
    turn = Matrix.Rotation(coin.yaw(t), 3, "Z") @ Matrix.Rotation(coin.lean(t) + coin.flip(t) - coin.flip(coin.LANDS), 3, "Y")
    thing.rotation_euler = (turn @ Matrix.Rotation(coin.spin(t), 3, "X")).to_euler()
    thing.location = ORIGIN + Vector(coin.centre(t)) + UP * (_lift(t) if t < coin.LEAVES else 0)


def _swings(t):
    """(how much he shrugs, how far the arms have come down after it). The arms drop past their rest and come back."""
    after = max(t - FALLS - 0.42, 0.0)
    return seg(t, SHRUG, SHRUG + 0.3), seg(t, FALLS, FALLS + 0.42) + 0.1 * math.exp(-5 * after) * math.sin(13 * after)


def _grab(t):
    """The fingers shut on nothing, just after the coin has gone by."""
    return math.sin(math.pi * lin(t, coin.LANDS - 0.3, coin.LANDS + 0.2)) ** 2


def _right(person, t):
    """It flicks, opens and waits beside a coin that falls past it, shuts on nothing, shrugs, and comes down."""
    opens, (shrug, down) = seg(t, coin.LEAVES + 0.12, coin.LEAVES + 0.42), _swings(t)
    wait = LEAVES + UP * (_lift(t) - (0.04 + 0.03 * _grab(t)) * opens) - (LEFT * 0.16 - AHEAD * 0.02) * opens
    out, rest = person.place() @ Vector((-0.36, -0.27, 1.13)), person.place() @ Vector((-0.255, -0.08, 0.735))
    beat = math.sin(math.pi * (t - SHRUG) / tempo2.BEAT) ** 2 * shrug * (1 - min(down, 1))
    target = wait.lerp(out, shrug).lerp(rest, down) + UP * (0.012 * math.sin(t * 4.1) * opens - 0.035 * beat)
    way = AHEAD.lerp(AHEAD * 0.75 - LEFT * 0.7 + UP * 0.1, shrug).lerp(AHEAD * 0.35 - UP, down)
    palm = LEFT.lerp(UP + AHEAD * 0.55 + LEFT * 0.2, opens).lerp(LEFT, down)
    person.bring(0, target, mix(THUMB, PALM, opens), way=way, palm=palm, pole=-LEFT * 0.75 - UP - AHEAD * 0.15)


def _left(person, t):
    shrug, down = _swings(t)
    up = shrug * (1 - down)
    low, high = person.place() @ Vector((0.255, -0.08, 0.735)), person.place() @ Vector((0.37, -0.27, 1.13))
    beat = math.sin(math.pi * (t - SHRUG) / tempo2.BEAT) ** 2 * max(up, 0)
    way = (AHEAD * 0.35 - UP).lerp(AHEAD * 0.75 + LEFT * 0.7 + UP * 0.1, up)
    palm = (-LEFT).lerp(UP + AHEAD * 0.55 - LEFT * 0.2, up)
    target = low.lerp(high, up) + UP * (0.01 * math.sin(t * 3.3) - 0.035 * beat)
    person.bring(1, target, PALM, way=way, palm=palm, pole=LEFT * 0.75 - UP - AHEAD * 0.15)


def _face_of(person, t):
    """He watches it go up, then turns to whoever he is explaining it to, and never sees it come down."""
    away, shrug = seg(t, coin.LEAVES + 0.35, coin.LEAVES + 0.75), seg(t, SHRUG, SHRUG + 0.3)
    up = seg(t, coin.LEAVES, coin.LEAVES + 0.25) * (1 - away)
    nod = 0.06 * math.sin(t * 5.2) * away
    person.look(0.05 + 0.5 * away, 0.1 - 0.3 * up - 0.1 * away + nod, 0.1 * shrug * (1 - seg(t, SHRUG + 1.5, SHRUG + 2.1)))
    person.glance(0.3 * away, 0.4 * up).mood(0.25 + 0.5 * shrug, 0.4).speak(casting.talk(t) * (1 - 0.9 * up))


def _lens(s, piece, t):
    """Beside him at chest height, down with the coin, then backing away in front of it, and it comes nearer by an even factor until it stops.
    The lens stays level and is shifted up, so the coin, upright, is a circle when it ends."""
    rim, half = (coin.RADIUS - 0.0004 * mint.SCALE) * WIDE / 36 / DISC, mint.HALF * mint.SCALE  # how far the near rim is, half its thickness
    grown, (x, y, _) = seg(t, GROWS, coin.END + 0.02), ORIGIN + Vector(coin.centre(t))
    ahead = (ORIGIN.x + 0.8 * (x - ORIGIN.x), y - AHEAD_BY * ((rim + half) / AHEAD_BY) ** grown)
    start, low = LEAVES + Vector((0.34, -1.1, 0.0)), ORIGIN + Vector(coin.centre(coin.LANDS)) + Vector((0.17, -0.5, 0))
    drop = lin(t, DROP, coin.LANDS)
    flat = mix(tuple(start.xy), tuple(low.xy), seg(t, DROP, coin.LANDS))
    backs = seg(t, coin.LANDS, coin.LANDS + 0.55)
    flat = mix(flat, ahead, backs)
    eye, lens = Vector((*flat, mix(start.z, ORIGIN.z + coin.RADIUS - rim * RISE, drop * drop))), mix(24, WIDE, seg(t, DROP, coin.LANDS))
    face = piece.location - Vector((0, half * grown, 0))
    s.cam(eye, eye + Vector((0, 1, 0)), lens, focus=face, fstop=mix(5.6, 13, grown), shake=0.004 * pulse(t, coin.LANDS, 12), t=t)
    high = 0.06 * (backs - grown)  # his head, while he shrugs
    s.camera.data.shift_y = (mix(0.2, RISE, seg(t, DROP, coin.LANDS)) + high) * lens / 36


@shot("F2", coin.START, coin.CUT)
def f2(s):
    room = trading.Room(s)
    tradefloor.dress()
    spot = LEAVES - AHEAD * 0.42 + LEFT * 0.16
    trader = people.Person(1).put((spot.x, spot.y, room.floor), coin.SKEW)
    piece, hand = mint.mint(), Opening(trader)
    kit.lamp("AREA", (ORIGIN + Vector((0.5, -0.6, 0.55)), ORIGIN), (2.2, "#FFDDAE", 0.35))
    kit.lamp("AREA", (ORIGIN + Vector((0.9, 0.6, 2.2)), spot + UP * 1.3), (26, "#FFE0BC", 0.8))
    kit.lamp("AREA", (LEAVES + Vector((-0.75, -0.7, 0.75)), LEAVES + UP * 0.25), (16, "#FFF0D0", 0.6))
    kit.lamp("AREA", (LEAVES + Vector((-0.35, -1.0, -0.6)), LEAVES - LEFT * 0.16), (9, "#FFE6C8", 0.7))      # under the raised hand
    kit.lamp("AREA", (ORIGIN + Vector((-0.5, 0.5, 1.1)), ORIGIN + Vector((-0.3, 0.8, 0))), (7, "#FFE0B0", 0.5))  # the coin's way

    def show(t):
        room.show(t)
        _right(trader, t)
        hand.show(max(seg(t, coin.LEAVES, coin.LEAVES + 0.4) - 0.6 * _grab(t), 0))
        _left(trader, t)
        _face_of(trader, t)
        _place(piece, t)
        _lens(s, piece, t)
    show.blur = [(coin.LEAVES - 0.1, coin.CUT, 16)]
    return show
