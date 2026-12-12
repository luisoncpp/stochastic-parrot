"""F8's three pundits on the monitor: who has the word, and how each one turns to the next speaker (no bpy, pure in the beat).

A change of speaker is not one switch: the new speaker takes the word first, the old one yields a little later, the third
follows last, each over one to one and a half beats (10 to 16 frames) with a small anticipation and a settle. Everything is a function of
the beat: tests/test_panel.py.
"""

import math

TURNS = ((0.0, 0), (1.9, 2), (4.5, 1))   # beats into the shot, who has the word (the shot is 7.3 beats)
LOOK = 0.7                               # how far a listener's head turns to the speaker
DELAY = {"takes": 0.0, "yields": 0.3, "follows": 0.5}   # beats after the change each one starts to move
LENGTH = 1.0                             # beats a turn takes, before the per-person variation
PULL = 0.22                              # about 1.5% anticipation and overshoot; more makes the middle steeper
SWING = 0.6                              # extra beats for a head that turns from one neighbour to the other


def back(u):
    """0 to 1, flat at both ends, a touch the wrong way first and a touch past the mark (smootherstep plus a wave)."""
    u = min(max(u, 0.0), 1.0)
    return u ** 3 * (u * (6 * u - 15) + 10) - PULL * math.sin(math.pi * u) ** 2 * math.sin(2 * math.pi * u)


def timing(k, i):
    """Start (beats after change k) and length of person i's move. Varied per person and change, deterministically."""
    who, was = TURNS[k][1], TURNS[k - 1][1]
    part = "takes" if i == who else ("yields" if i == was else "follows")
    vary = ((k * 7 + i * 3) % 5) / 5
    across = abs(_aim(i, who) - _aim(i, was)) > LOOK * 1.5
    return DELAY[part] + 0.1 * vary, LENGTH + 0.3 * vary + SWING * across


def _aim(i, who):
    return 0.0 if i == who else math.copysign(LOOK, who - i)


def state(beat, i, lag=0.0):
    """(word, aim) of person i: word 1 when they have the word, aim the head's yaw. lag delays the move (beats)."""
    k = max(n for n, (start, _) in enumerate(TURNS) if start <= beat or n == 0)
    if k == 0:
        return float(TURNS[0][1] == i), _aim(i, TURNS[0][1])
    delay, length = timing(k, i)
    start = TURNS[k][0] + delay + lag
    p = back((beat - start) / length)
    was, who = TURNS[k - 1][1], TURNS[k][1]
    word = float(was == i) + (float(who == i) - float(was == i)) * p
    return word, _aim(i, was) + (_aim(i, who) - _aim(i, was)) * p


def jab(beat, i):
    """The speaker's hand beating the air once a beat, each pundit on its own phase: up in 2 frames, down over the rest."""
    u = (beat + 0.37 * i) % 1.0 / 0.2
    return u * math.exp(1 - u) * (1 - math.exp(-6 * (5 - u)))
