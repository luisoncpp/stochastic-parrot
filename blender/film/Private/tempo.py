"""Pre-chorus 1's and chorus 1's beats and words, measured on the recording. clock.BEAT's 140 BPM isn't the song's: here it is off by up to 0.2 s."""

import math

BEAT, DROP = 0.4222, 57.92       # seconds a beat; the kick that opens chorus 1
DARK, HELD = 55.19, 56.15        # "dark": its onset, and where its long note ends
HITS = (56.24, 56.45, 56.65, 56.87, 57.08)  # the five lone drum hits of the empty bar
STO = 57.30                      # the S of "Stochastic". Its second syllable is on the drop


def beat(before):
    """The time of the beat that comes so many beats before the drop."""
    return DROP - before * BEAT


def pulses(t):
    """Decaying pulse on every beat."""
    return math.exp(-6 * ((t - DROP) % BEAT))


# chorus 1: 64 beats, eight lines of eight
KICK, STEP, TAG = 57.945, 0.42262, 84.97      # the grid its kicks sit on; the kick after the bar of voice alone
WATCH, BRING, EVERY, NATION = 61.33, 62.57, 63.40, 63.86
COPYING, SOUND, SAY, KNEES, GROUND = 66.45, 67.02, 67.48, 68.93, 69.80
HUSH = (71.20, 71.45)                          # everything stops
CROWN, HEAVY, HEAD, EMPIRE = 72.64, 73.14, 74.00, 75.25
STING, BITE = 80.53, 80.73                     # its S; its vowel, on the snare
ALONE, NOW = 82.46, 83.58                      # "dark", held; the drums have stopped and the voice goes on by itself
CUTS = {"D2": 8, "D3": 16, "D4": 23, "D5": 32, "D6": 39, "D7": 47, "D8": 55}  # the beat each shot starts on


def chorus(k):
    """The time of chorus 1's beat k. 0 is the drop."""
    return KICK + k * STEP


def cut(name):
    return chorus(CUTS[name])


def throb(t):
    """Decaying pulse on every beat of chorus 1."""
    return math.exp(-6 * ((t - KICK) % STEP))
