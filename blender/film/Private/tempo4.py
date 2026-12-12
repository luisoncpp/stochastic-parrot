"""Chorus 2's clock, read from docs/specs/song-map.md: beats between its measured knots, and words. Beat 0 is chorus 1's drop."""

import math

KNOTS = ((160, 125.367), (220, 150.505), (248, 162.196))
STO, WATCH, HE, SAY, STEP, BUILT, KEEP, JUST = 133.10, 137.06, 140.22, 143.25, 146.53, 150.08, 153.37, 156.75   # the first sound of each line: the cuts
DROP, YEAH, IMITATION = 133.75, 135.00, 135.98
BRING, DOWN, EVERY, NATION = 138.35, 138.77, 139.19, 139.61
THING, COPYING, SOUND = 141.29, 142.12, 142.96
LOUDER, KNEES, GROUND = 143.80, 144.64, 145.48
HUSH, BACK, DARK, CROWN, HEAVY, HEAD = 146.94, 147.15, 147.99, 148.36, 148.83, 149.67                           # HUSH: everything stops, until "back"
EMPIRE, WORDS, SAID = 150.92, 152.18, 152.50
TRICK, NEVER, STING, BITE = 154.60, 155.52, 156.14, 156.35                                                     # "sting": its S, its vowel
PARROT, OUT, DRUMS, NOW, EVERYTHING = 157.19, 158.02, 158.86, 159.19, 159.69                                   # OUT: "dark". DRUMS: the last kick
ROLL = (145.48, 145.69, 145.90, 146.11, 146.32, 146.42)                                                        # the kicks under "ground"


def beat(k):
    """The time of beat k. 180 is the drop, 212 the second drop, 240 where the drums stop, 244 the bridge."""
    (a, start), (b, end) = next(pair for pair in zip(KNOTS, KNOTS[1:]) if k <= pair[1][0])
    return start + (end - start) * (k - a) / (b - a)


END = beat(244)                    # the bridge's downbeat, where H8 ends


def count(t):
    """Which beat it is at a time, fractions included: the inverse of beat()."""
    (a, start), (b, end) = next((pair for pair in zip(KNOTS, KNOTS[1:]) if t <= pair[1][1]), (KNOTS[-2], KNOTS[-1]))
    return a + (b - a) * (t - start) / (end - start)


def throb(t):
    """Decaying pulse on every beat."""
    return math.exp(-6 * 0.42 * (count(t) % 1))
