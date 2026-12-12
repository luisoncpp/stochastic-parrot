"""The generals' eyes and brows. They are sure of themselves: heavy lids and low brows, each in his own way."""

from ... import finish, human, kit
from ...build import Build

# how far over the eye's middle the lid's edge is, in the eye's half heights: at the nose's side, and at the temple
LIDS = {0: (0.03, 0.05), 1: (0.0, 0.22), 2: (0.16, 0.2)}
# a brow's rest, metres over a person's usual one, and its tilt (negative: the inner end is lower)
BROWS = {0: (-0.02, -0.04), 1: (-0.024, -0.17), 2: (-0.006, -0.08)}
WHITE, LID, GLASS = (0.033, 0.017, 0.036), (0.0375, 0.0265, 0.0405), (0.05, 0.0125, 0.05)   # half sizes


def eyes():
    """The whites of eyes that need no glasses, where the pupils already are."""
    shape = Build()
    for side in (-1, 1):
        x, y, z = human.lens_spot(side)
        shape.ball((x, y + 0.013, z), WHITE, kit.mat("#F4EEE0", rough=0.4))
    return shape.mesh("eyes")


def lids(who, skin):
    """Upper lids: the top of a ball over each eye, shut down to a slanted edge."""
    shape, flesh = Build(), finish.skin(skin)
    inner, outer = LIDS[who]
    for side in (-1, 1):
        rows = []
        for j in range(9):
            row = []
            for k in range(25):
                a = k / 24 * 2 - 1                                     # -1 at its right, 1 at its left
                edge = inner + (outer - inner) * (1 + side * a) / 2
                row.append(_on(who, side, (a, edge + (1 - edge) * j / 8)))
            rows.append(row)
        shape.sheet(rows, (flesh, True))
    return shape


def _on(who, side, share):
    """A point of the lid's front. share: across and up, -1 to 1. With glasses the lid is drawn on the lens."""
    (x, y, z), (across, up) = human.lens_spot(side), share
    (wide, deep, tall), back = (GLASS, 0.0) if who == 2 else (LID, 0.013)
    narrow = max(1 - up * up, 0.0) ** 0.5
    return (x + wide * across * narrow, y + back - deep * max(1 - across * across, 0.0) ** 0.5, z + tall * up)


def brow(who, side, lift):
    """Where a brow is, and its turn. lift: as in Person.mood()."""
    rest, tilt = BROWS[who]
    return human.brow_spot(side, rest + 0.012 * lift), (0, side * (tilt - 0.22 * max(-lift, 0)), 0)
