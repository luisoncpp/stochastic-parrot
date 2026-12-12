"""Where every paper tower of K6 stands (no Blender). A letter is a plan of cells, 5 m each; a word is PAR | ROT with the street between. Metres, the sun is at +Y."""

import numpy as np

WORD, PITCH, WALL = "PARROT", 5.0, 4.0                # the width of a tower in its cell
COLS, ROWS, STREET, GAP = 11, 72, 13.0, 14.0          # cells of a letter; half the street; between letters
WIDE, DEEP = COLS * PITCH, ROWS * PITCH
LINE, STRIDE = DEEP + 170.0, 2 * (STREET + 3 * WIDE + 2 * GAP) + 70.0
TALL = (10.0, 15.0)                                   # how high a letter's towers are
LOW = (0.8, 2.6)                                      # and the blank ones that are not letters
LAST, LAST_SIZE, LAST_TOP, REAM = (0.0, DEEP + 78.0), (36.0, 26.0), 112.0, 9.0   # the last tower: where, how wide and deep, its height without the last ream, that ream
PLAZA = 34.0                                          # no towers this near the last one's axis
SIDE, NEAR, FAR = 760.0, -140.0, 1150.0               # the country in 5 m cells; beyond, in 20 m blocks to HORIZON
HORIZON = 3600.0


def _bowl(u, v, how):
    (straight, reach), (middle, half) = how
    bend = np.clip((u - straight) / reach, 0, None) ** 2.6 + (np.abs(v - middle) / half) ** 2.6
    return np.where(u > straight, bend < 1, np.abs(v - middle) < half)


def _p(u, v):
    return (u < 0.28) | (_bowl(u, v, ((0.5, 0.5), (0.72, 0.28))) & ~_bowl(u, v, ((0.45, 0.28), (0.72, 0.15))))


def _r(u, v):
    return _p(u, v) | ((v < 0.46) & (np.abs(u - 0.42 - 0.97 * (0.46 - v)) < 0.17))


def _a(u, v):
    off, legs = np.abs(u - 0.5), 0.36 * (1 - v)
    return (off < 0.14 + legs) & ((off > legs - 0.13) | (np.abs(v - 0.25) < 0.065))


def _o(u, v):
    def ring(a, b):
        return (np.abs(u - 0.5) / a) ** 2.5 + (np.abs(v - 0.5) / b) ** 2.5 < 1
    return ring(0.51, 0.5) & ~ring(0.24, 0.35)


def _t(u, v):
    return (v > 0.86) | (np.abs(u - 0.5) < 0.14)


SHAPES = {"P": _p, "A": _a, "R": _r, "O": _o, "T": _t}


def letter(code):
    """The cells that are on: rows from the near edge, columns from the left."""
    v, u = np.meshgrid((np.arange(ROWS) + 0.5) / ROWS, (np.arange(COLS) + 0.5) / COLS, indexing="ij")
    return SHAPES[code](u, v)


def left(number):
    """The left edge of a letter of the word."""
    return (STREET if number >= 3 else -STREET - 3 * WIDE - 2 * GAP) + (number % 3) * (WIDE + GAP)


def cells(number, line=0, word=0):
    """Middles of the towers of one letter."""
    rows, cols = np.nonzero(letter(WORD[number]))
    return np.column_stack([left(number) + word * STRIDE + (cols + 0.5) * PITCH, line * LINE + (rows + 0.5) * PITCH])


def lines():
    """Every other letter up to the horizon: (letter, line, word). The first line is only the one word."""
    return [(k, line, word) for line in range(1, 5) for word in range(-line - 1, line + 2) for k in range(6)]


def blank():
    """The low towers between the letters: near ones, and the far ones' blocks."""
    def spread(step, box):
        x0, x1, y0, y1 = box
        x, y = np.meshgrid(np.arange(x0, x1, step) + step / 2, np.arange(y0, y1, step) + step / 2)
        return np.column_stack([x.ravel(), y.ravel()])
    near = spread(PITCH, (-SIDE, SIDE, NEAR, FAR))
    near = near[np.abs(near[:, 0]) > STREET + PITCH / 2]
    near = near[np.hypot(near[:, 0], near[:, 1] - LAST[1]) > PLAZA]
    taken = np.vstack([cells(k) for k in range(6)] + [cells(*row) for row in lines() if row[1] < 3])
    far = spread(20.0, (-HORIZON, HORIZON, NEAR, HORIZON))
    far = far[(np.abs(far[:, 0]) > SIDE) | (far[:, 1] > FAR)]
    return _apart(near, taken), far[np.abs(far[:, 0]) > STREET + 10]


def _apart(spots, taken):
    """The spots whose tower can't touch one of the taken."""
    grid = set()
    for x, y in taken:
        grid.update((int((x + a) // PITCH), int((y + b) // PITCH)) for a in (-4.4, 0, 4.4) for b in (-4.4, 0, 4.4))
    return spots[[(int(x // PITCH), int(y // PITCH)) not in grid for x, y in spots]]
