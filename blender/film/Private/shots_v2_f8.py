"""Verse 2, Thursday: the panel that still debates, on a small screen he barely looks at."""

import math

from . import kit, monitor, parliament, tempo2
from .clock import darkness, mix, seg
from .registry import shot

DESK = parliament.TOP
PERCH = (-0.2, 0.0, DESK)              # where he stands on the desk
SCREEN = (0.5, 0.2, DESK + 0.105)    # the foot of the set, at its front
TURN = -0.42                           # its front looks between him and the lens
# After AWAY he holds still to the cut: the storyboard holds its dismissals.
LOOK, AWAY = (114.98, 115.3), (115.6, 115.96)  # his head is on the screen at "panel" (115.28), and leaves it on "still"


@shot("F8", tempo2.cut(7), tempo2.cut(8))
def f8(s):
    chamber = parliament.Chamber(s)
    screen = monitor.Monitor(SCREEN, TURN, DESK)
    glow = (SCREEN[0] - 0.06, SCREEN[1] - 0.12, SCREEN[2] + 0.16)
    kit.lamp("AREA", (glow, (PERCH[0], PERCH[1], DESK + 0.34)), (0.5, "#A8C4FF", 0.2))
    chamber.light_him(PERCH, (0, -1))
    start = tempo2.cut(7)

    def show(t):
        beat = (t - start) / tempo2.BEAT
        screen.show(beat)
        chamber.murmur(t)
        seen = seg(t, *LOOK) * (1 - seg(t, *AWAY))
        s.bird(t, base="upright", at=PERCH, yaw=math.pi - 0.2, breath=0.5 + 0.5 * math.sin(t * 1.9),
               posture=0.8, crest=mix(0.45, 0.3, seen), eye=mix(0.72, 0.4, seen), dark=darkness(t),
               head_yaw=mix(0.3, -1.3, seen), head_pitch=mix(0.02, 0.1, seen), tail_sway=0.06 * math.sin(t * 1.4))
        s.cam((-0.03, -0.86, 1.32), (0.0, 1.2, 1.12), 24, focus=(0.1, 0.1, 1.2), fstop=2.2)
    return show
