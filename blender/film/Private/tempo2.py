"""The tag's and verse 2's clock, measured on the recording (docs/specs/song-map.md). Cuts are on each line's first sung word."""

START, BEAT = 91.725, 0.4209  # verse 2's first downbeat, seconds a beat
TAG = 84.97                   # E1 starts on this measured kick; D8 ends on it (agreed with chorus 1)
LINE = 8 * BEAT
# First sound of each line's first word: Monday, Lucky, Tuesday, Pundits, Wednesday, Generals, Thursday, While, and G1's Checkmate
FIRST_WORDS = (91.72, 94.68, 98.03, 101.39, 104.77, 107.91, 111.50, 114.86, 117.95)
WORDS = {"day": 91.93, "drained": 92.13, "yawned": 94.25, "coin": 95.05, "stream": 102.50, "panel": 115.28, "still": 115.60}


def cut(line):
    """Where the shot of verse 2's line starts (0 is F1's, 7 is F8's, 8 is G1's): on the first sung word, ahead of the downbeat."""
    return FIRST_WORDS[line]


def at(line, beat=0.0):
    """Song seconds of a beat of a line, counted from its downbeat. From F2 on the shot starts 0.35-0.75 s before beat 0 and ends before beat 8."""
    return START + line * LINE + beat * BEAT
