"""Verse 2, Monday: the crash falls down a wall of screens, the last one rescales it to a dip, and the trader yawns."""

from . import kit, people, tempo2, trading
from .clock import moves, seg
from .registry import shot
from .yawn import Yawn

START, END = tempo2.cut(0), tempo2.cut(1)
WORD = tempo2.WORDS["yawned"]
DOWN = tempo2.at(0, 4.2)                                  # the camera is down
YAWN, WIDE = WORD - 0.65, WORD - 0.1                      # the head goes back, the hand is there. The mouth is wide 0.05 before the word
SEATED = 0.12  # his yaw
EYES = ((START, (-2.6, -2.7, 3.45, -3.3, 5.4, 2.9, 24)), (tempo2.at(0, 0.9), (-2.1, -2.2, 3.42, -2.4, 5.4, 2.85, 24)),
        (tempo2.at(0, 2.35), (-0.8, -0.85, 2.95, -0.1, 5.0, 2.2, 24)), (DOWN, (0.12, 0.72, 1.3, 1.05, 3.0, 1.27, 24)))


@shot("F1", START, END)
def f1(s):
    room = trading.Room(s, gallery=True)
    yawn = Yawn(people.Person(1, "sit"), (room.seat_at, SEATED), (YAWN, WIDE))
    kit.lamp("AREA", ((-0.4, 0.6, 2.3), (0.8, 2.8, 1.2)), (26, "#FFE0BC", 0.7))

    def show(t):
        room.show(t)
        yawn.show(t)
        *eye, x, y, z, lens = moves(t, EYES)
        s.cam(eye, (x, y, z), lens, shake=0.003 * seg(t, START, DOWN), t=t)
    show.blur = [(START, DOWN, 12)]
    return show
