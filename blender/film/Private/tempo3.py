"""Pre-chorus 2's clock, read from docs/specs/song-map.md: beats between its measured knots, and words. Beat 0 is chorus 1's drop."""

import math

KNOTS = ((128, 111.933), (160, 125.367), (220, 150.505))
CHECKMATE, STOLE, KEEP, EVERY, STO = 117.95, 120.76, 124.27, 127.46, 133.10  # the first sound of each line. STO is H1's: the S of "Stochastic"
DRONE, SKY, HUSH = 127.84, 130.40, 132.07                                    # words, and the bar that empties
PLAYBOOK, BROKE, RULES = 122.0, 122.86, 123.70                               # read by a recogniser, within about 0.1 s
WRITING, PAPERS, TRYING, DENY, CITY, TOOK = 124.5, 125.25, 126.02, 126.68, 128.7, 129.47
HITS = (132.07, 132.28, 132.49, 132.70, 132.91)                              # the five lone hits of that bar, half a beat apart
DROP = 133.75


def beat(k):
    """The time of beat k. 144 is pre-chorus 2's first downbeat, 160 its lift, 176 the empty bar, 180 chorus 2's drop."""
    (a, start), (b, end) = next(pair for pair in zip(KNOTS, KNOTS[1:]) if k <= pair[1][0])
    return start + (end - start) * (k - a) / (b - a)


def throb(t):
    """Decaying pulse on every beat."""
    k = next(n for n in range(219, 128, -1) if beat(n) <= t)
    return math.exp(-6 * (t - beat(k)) / (beat(k + 1) - beat(k)) * 0.42)
