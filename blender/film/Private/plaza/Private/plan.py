"""Who kneels where, and which of them are part of the tick that the forms draw. numpy only."""

import numpy as np

from ...tempo4 import KNEES, ROLL

FORM = (0.48, 0.595)                                # the form: a sheet on a board
STEP = (1.28, 1.5)                                   # between neighbours, across and deep
SQUARE, AVENUE = (44.0, 3.6, 62.0), (10.0, 190.0)    # half its width, its first and last row; half the avenue's width, its last row
TICK, STROKE = ((-17.0, 37.0), (-6.0, 21.0), (23.0, 59.0)), 3.5   # its three corners on the ground; half the stroke's width
UP = 0.14                                            # seconds a form takes to go up
CLEAR = ((0.0, 2.6, 1.3), (0.78, 3.45, 1.15))        # nobody stands here: (x, y, radius): the lens, and the child


FRONT = (2.6, 8.2)                                   # half the width and the depth of what is acted, not instanced


def people():
    """(x, y) of everyone, the acted front included."""
    dice, found = np.random.default_rng(44), []
    for row in range(int((AVENUE[1] - SQUARE[1]) / STEP[1])):
        y = SQUARE[1] + row * STEP[1]
        half = SQUARE[0] if y < SQUARE[2] else AVENUE[0]
        x = np.arange(-half, half, STEP[0]) + 0.5 * STEP[0] * (row % 2)
        found.append(np.column_stack([x, np.full(len(x), y)]) + dice.uniform(-0.12, 0.12, (len(x), 2)))
    spots = np.vstack(found)
    keep = np.all([np.hypot(spots[:, 0] - x, spots[:, 1] - y) > r for x, y, r in CLEAR], axis=0)
    return spots[keep]


def is_front(spots):
    return (np.abs(spots[:, 0]) < FRONT[0]) & (spots[:, 1] < FRONT[1])


def tick_share(spots):
    """How far along the tick each person is, 0 to 1. -1: not in it."""
    ends = np.array(TICK)
    lengths = np.linalg.norm(np.diff(ends, axis=0), axis=1)
    share, best, before = np.full(len(spots), -1.0), np.full(len(spots), STROKE), 0.0
    for a, b, long in zip(ends, ends[1:], lengths):
        along = np.clip((spots - a) @ (b - a) / long ** 2, 0, 1)
        off = np.linalg.norm(spots - a - along[:, None] * (b - a), axis=1)
        share = np.where(off < best, (before + along * long) / lengths.sum(), share)
        best, before = np.minimum(best, off), before + long
    return share


def raised(t, share):
    """How far up each form is, 0 to 1. One stretch of the tick a kick."""
    when = np.array(ROLL)[np.clip((share * len(ROLL)).astype(int), 0, len(ROLL) - 1)]
    u = np.clip((t - when + 0.6 * UP) / UP, 0, 1)
    return np.where(share < 0, 0.0, u * u * (3 - 2 * u))


def sunk(t, late):
    """How far each person still is above their knees, 1 standing. late: 0 to 1, how much after the word."""
    u = np.clip((t - KNEES + 0.03 - 0.07 * late) / 0.2, 0, 1)
    return 1 - u * u
