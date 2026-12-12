"""How G1's game is played: who holds which piece when, and where. Every hand and claw follows the piece it holds."""

import math

from mathutils import Vector

from . import chess
from .clock import lin, mix, path, seg
from .tempo3 import beat

UP = Vector((0, 0, 1))
LIFT = 0.038                        # how high a piece is carried
WHITE = {"lands": (beat(143), beat(145), beat(147)), "way": ("d1", "a4", "c6", "c5"), "back": 0.24, "over": 0.2}
BLACK = {"lands": (beat(144), beat(146), beat(148)), "way": ("d8", "a5", "c3", "c1"), "back": 0.1, "over": 0.1}    # back, over: seconds a hand takes to leave and to come
FLIGHT = 0.27                       # seconds a move lasts
MATE, RESIGN = BLACK["lands"][2], beat(148) + 0.2   # his queen is down; the grandmaster lays his king over
TAKEN = {"c5": ("c5", (1.0, -0.12), WHITE["lands"][2], 0.004, 0.0), "c1": ("c1", (0.0, -1.0), MATE, 0.024, 0.012)}  # square: where, falls which way, when, rolls, drops


def queen(t, side):
    """Where the base of a side's queen is."""
    at = chess.spot(side["way"][0])
    for end, landed in zip(side["way"][1:], side["lands"]):
        share = seg(t, landed - FLIGHT, landed)
        arc = LIFT * math.sin(math.pi * lin(t, landed - FLIGHT, landed)) ** 0.7
        goal = chess.spot(end)
        at = at + (goal - at) * share
        if 0 < share < 1:
            return at + UP * arc
    return at


def crown(t, side):
    return queen(t, side) + UP * chess.grip_height("q")


def _holding(t, side):
    """How firmly a side's queen is held, 0 to 1."""
    return max(seg(t, end - FLIGHT - 0.1, end - FLIGHT - 0.02) * (1 - seg(t, end, end + 0.06)) for end in side["lands"])


def _between(t, side, aside):
    """Follows the queen while it is held; between moves it waits at `aside(k)` before move k."""
    lands = side["lands"]
    for k, end in enumerate(lands):
        start = end - FLIGHT - 0.04
        before = lands[k - 1] + 0.02 if k else -1
        if t < start:
            waits, gone, back = aside(k), seg(t, before, before + side["back"]) if k else 1.0, seg(t, start - side["over"], start)
            return crown(t, side).lerp(waits, min(gone, 1 - back))
        if t <= end + 0.02:
            return crown(t, side)
    return crown(t, side).lerp(aside(len(lands)), seg(t, lands[-1] + 0.02, lands[-1] + 0.02 + side["back"]))


WAITS = ((-0.04, 0.0, 0.07), (-0.085, 0.03, 0.06), (-0.12, 0.0, 0.05), (-0.05, 0.0, 0.07))   # off what he moves next, clear of the hand


def claw(t):
    """(where the tips of his claw meet, how firmly they hold). Between moves the claw waits above the next thing it does."""
    waits = ("d8", "a5", "c3", "c1")
    return _between(t, BLACK, lambda k: chess.spot(waits[k]) + Vector(WAITS[k])), _holding(t, BLACK)


def fingers(t):
    """Where the grandmaster's finger and thumb meet. Last, they lay his king over."""
    spot = _between(t, WHITE, lambda k: Vector((0.09, -0.17, chess.TOP + 0.1)))
    king = chess.spot("e1") + UP * chess.grip_height("k")
    push = path(t, ((MATE - 0.2, spot), (RESIGN - 0.05, king + Vector((0.004, 0.012, 0.0))), (RESIGN + 0.14, king + Vector((0.004, -0.03, -0.012))),
                    (RESIGN + 0.35, king + Vector((0.05, -0.07, 0.04))), (RESIGN + 0.7, Vector((0.24, -0.27, chess.TOP + 0.08)))))
    return mix(tuple(spot), tuple(push), seg(t, MATE - 0.2, MATE))


def arrange(t, things):
    """Puts every piece that moves where it is at t."""
    for name, side in (("d1", WHITE), ("d8", BLACK)):
        things[name][0].location = queen(t, side)
    for name, (where, way, when, rolls, drops) in TAKEN.items():
        share = lin(t, when - 0.05, when - 0.05 + chess.FELL) ** 1.6
        on = seg(t, when + 0.1, when + 0.5)
        chess.topple(things[name][0], things[name][1], (chess.spot(where), way, share, rolls * on, drops * on))
    share = lin(t, RESIGN, RESIGN + chess.FELL) ** 1.6
    on = seg(t, RESIGN + 0.12, RESIGN + 0.5)
    chess.topple(things["e1"][0], "k", (chess.spot("e1"), (0.12, -1.0), share, 0.03 * on, 0.012 * on))


