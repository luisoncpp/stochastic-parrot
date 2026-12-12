"""The bridge's clock, read from docs/specs/song-map.md and docs/plans/bridge.md: beats between measured knots, and words. Beat 0 is chorus 1's drop."""

KNOTS = ((220, 150.505), (248, 162.196), (280, 175.483), (300, 183.763))
NOW, THROWS, SCREAMING, YOU, TILTS, FLIPS, HEAVY, SNAP, GOOD = 160.53, 164.25, 166.61, 170.10, 173.20, 174.56, 177.14, 179.48, 182.93  # the cuts. GOOD is J1's
BURSTS, RIGHT, DOOR, FLOOR_ = 162.20, 162.40, 163.02, 166.11
JUST, ECHO, GUESS = 167.20, 167.80, 169.27                        # ECHO: its K
CONFESS, FESS = 172.28, 172.55
TILT, HEAD, SLOW, FLIP, STAGE = 173.37, 173.82, 174.12, 175.05, 175.48
DROP, BARS, GOLDEN, CAGE = 176.30, 177.60, 177.97, 178.80                         # CAGE: the downbeat under its vowel, where it lands
LOCK, SHUT, GRIN = 180.46, 180.72, 182.11


def beat(k):
    """The time of beat k. 244 is the bridge's downbeat, 272 the emptiest bar, 276 where the kicks come back, 284 the cage."""
    (a, start), (b, end) = next(pair for pair in zip(KNOTS, KNOTS[1:]) if k <= pair[1][0])
    return start + (end - start) * (k - a) / (b - a)


def count(t):
    """Which beat it is at a time, fractions included: the inverse of beat()."""
    (a, start), (b, end) = next((pair for pair in zip(KNOTS, KNOTS[1:]) if t <= pair[1][1]), (KNOTS[-2], KNOTS[-1]))
    return a + (b - a) * (t - start) / (end - start)
