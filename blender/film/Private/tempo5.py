"""The clock of the build-up, chorus 3 and the outro (J1-L4), read from docs/specs/song-map.md. Beat 0 is chorus 1's drop."""

import math

from . import tempo4

KNOTS = ((280, 175.483), (300, 183.763), (340, 200.252), (384, 218.391), (416, 231.556), (424, 234.835))


def beat(k):
    """The time of beat k. 324 is the drop, 356 the second drop, 384 where the drums stop, 388 the outro, 420 the last hit."""
    (a, start), (b, end) = next(pair for pair in zip(KNOTS, KNOTS[1:]) if k <= pair[1][0])
    return start + (end - start) * (k - a) / (b - a)


def count(t):
    """Which beat it is at a time, fractions included: the inverse of beat()."""
    (a, start), (b, end) = next((pair for pair in zip(KNOTS, KNOTS[1:]) if t <= pair[1][1]), (KNOTS[-2], KNOTS[-1]))
    return a + (b - a) * (t - start) / (end - start)


def throb(t):
    """Decaying pulse on every beat."""
    return math.exp(-6 * 0.41 * (count(t) % 1))


def third(t):
    """The same moment of chorus 2 (song seconds), in chorus 3: the choruses are the same 64 beats."""
    return beat(tempo4.count(t) + 144)


# build-up. SILENT: everything out, the voice alone from "now" (NOW_PROVE) to 185.41. GO_UP: the light ramp starts
J1, J2, J3, J4 = 182.93, 186.59, 189.80, beat(318)
HUMAN, SILENT, NOW_PROVE, BACK_IN = 183.65, 183.76, 184.35, 185.41
UP, CAMERAS, THRONE_WORD = 187.06, 187.42, 188.70
MIMIC, GO, ROLL = 189.95, 192.80, beat(322)
# chorus 3: the cuts are measured, the words are chorus 2's moved by 144 beats
K1, K2, K3, K4, K5, K6, K7, K8 = 193.02, 196.92, 200.02, 203.00, 206.24, 209.74, 213.01, 216.31
DROP, YEAH, IMITATION = beat(324), third(tempo4.YEAH), third(tempo4.IMITATION)
BRING, NATION = third(tempo4.BRING), third(tempo4.NATION)
THING, COPYING, SOUND = third(tempo4.THING), third(tempo4.COPYING), third(tempo4.SOUND)
KNEES, GROUND = third(tempo4.KNEES), third(tempo4.GROUND)
HUSH, BACK, DARK, CROWN, HEAD = 206.65, beat(356), third(tempo4.DARK), 208.04, third(tempo4.HEAD)
EMPIRE, WORDS, SAID = third(tempo4.EMPIRE), third(tempo4.WORDS), third(tempo4.SAID)
TRICK, STING, BITE = third(tempo4.TRICK), 215.72, 215.92
OUT, DRUMS_STOP, NOW, EVERYTHING = 217.54, beat(384), 218.69, third(tempo4.EVERYTHING)
# outro. Q, E, D: one a beat. The fourth stroke of the box is the beat after. END: the film's last frame
L1, L2, L3, L4, END = 220.44, 223.53, 226.82, 231.55, 235.60
MEDAL, SCREEN, NEXT, MACHINE = 221.3, 222.82, 224.75, 226.08
STO, Q, E, D, CLOSE = 226.82, 229.85, 230.32, 230.72, beat(415)
DOWN, BIRD, LAST_HIT = 231.97, 232.79, beat(420)
