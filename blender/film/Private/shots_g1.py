"""Pre-chorus 2, "Checkmate in three, yeah, I copied all your moves": he copies, copies, and then doesn't."""

import math

import stochastic
from mathutils import Vector

from . import chess, clawing, game, holding
from .clock import lin, mix, path, pulse, seg
from .people import Person
from .registry import shot
from .tempo3 import CHECKMATE, STOLE, beat

HOPS = ((beat(144) + 0.3, beat(144) + 0.54, 0.035, -0.045), (beat(146) + 0.36, beat(146) + 0.58, -0.045, -0.105))
ASIDE = -0.198                                  # his x: the board is in front of him
LENS = tuple((when, (x, y, chess.TOP + z, tx, ty, chess.TOP + tz, lens)) for when, (x, y, z), (tx, ty, tz), lens in (
    (CHECKMATE, (0.37, 0.46, 0.25), (-0.09, -0.03, 0.15), 28), (beat(146), (0.33, 0.3, 0.2), (-0.1, -0.06, 0.15), 27), (beat(148), (0.38, 0.16, 0.25), (-0.1, -0.085, 0.175), 27), (STOLE, (0.36, 0.12, 0.28), (-0.1, -0.095, 0.17), 27)))
SEAT = (0.1, -0.57, 0.0)


def place(t):
    """(root, yaw, how far off the table he is)."""
    y, air = HOPS[0][2], 0.0
    for start, end, a, b in HOPS:
        y = mix(y, b, seg(t, start, end))
        air = max(air, math.sin(math.pi * lin(t, start, end)))
    return (ASIDE, y, chess.TOP + 0.045 * air), math.pi / 2, air


def he(s, t):
    point, held = game.claw(t)
    where = place(t)
    hand = game.fingers(t)
    watching = 1 - held                                     # he looks at the piece he moves, and between moves at the hand
    follow = math.atan2(hand[1] - where[0][1], hand[0] - where[0][0])
    pose = vars(stochastic.POSES["writing"]) | {
        "posture": 0.28, "brow": 1.0, "crest": 0.55 + 0.35 * seg(t, game.MATE, game.MATE + 0.3), "eye": 0.72, "breath": 0.5 + 0.5 * math.sin(t * 2), "dark": 0.8,
        "grip": mix(clawing.OPEN, clawing.SHUT, held), "foot_tip": 0.75, "fold": 1 - 0.25 * where[2], "tail_lift": 0.2 * where[2], "crouch": 0.3 + 0.25 * where[2] * 0.5,
        "head_pitch": 0.42 - 0.3 * seg(t, game.MATE + 0.08, game.MATE + 0.4), "head_yaw": mix(0.5 * follow, 0.1, held) * watching, "wear": ()}
    s.bird(t, at=where[0], yaw=where[1], **clawing.toward(point, where, pose))


def grandmaster(person, t):
    nod = pulse(t, game.MATE + 0.05, 3)
    person.put(SEAT, math.pi, lean=0.15 - 0.12 * seg(t, beat(147) + 0.08, beat(148) + 0.1)).look(0.1, 0.3 + 0.12 * nod).glance(0.1, -0.4).mood(0.35, -0.1)
    grip = holding.PINCH
    person.bring(0, game.fingers(t), grip, way=(-0.3, 0.92, -0.18), palm=(0.1, -0.1, -1), pole=(0.8, -0.3, -0.5), hand="pinch")
    person.reach(1, Vector((-0.2, -0.43, chess.TOP - 0.14)), way=(0.5, 0.8, -0.2), palm=(0, 0, -1), pole=(-0.8, -0.3, -0.5), hand="relaxed")


@shot("G1", CHECKMATE, STOLE)
def g1(s):
    chess.build_room(s)
    table = chess.Table()
    person = Person("master", "sit")

    def show(t):
        game.arrange(t, table.things)
        grandmaster(person, t)
        he(s, t)
        x, y, z, tx, ty, tz, lens = path(t, LENS)
        s.cam((x, y, z), (tx, ty, tz), lens, focus=mix((-0.12, 0.0, 0.8), (-0.05, -0.11, 0.8), seg(t, beat(146), beat(148))), fstop=8.0,
              shake=0.0012 * pulse(t, game.MATE, 9), t=t)
    show.blur = ((CHECKMATE, STOLE, 12),)
    return show
