"""What joins the halves of the open beak: the mouth's lining over the skull, and a fold of skin at each corner. Shut, all of it is inside the skull."""

import numpy as np

from . import vec
from .head import RADII
from .parts import Shell, Sweep, both_sides

ROWS, COLUMNS = 17, 25
UPPER, LOWER = (0.064, -0.19, -0.002), (0.05, -0.185, -0.092)  # in each half's own space, shut: half width, y, z of the corner
DEEPER = 0.022                                                  # how much higher inside the upper half the lining's middle starts
OPEN = 0.16                                                     # radians of jaw at which it has come out of the skull


def _over(points, height):
    """Points pushed along their radius to a share of the skull's size, which is drawn at 0.97."""
    far = np.linalg.norm(points / RADII, axis=-1, keepdims=True)
    return points * height / far


def _surface(opened, jaw):
    """Rows from the upper half's edge down to the lower half's, in head space. opened: turns points with the jaw."""
    across, down = np.linspace(-1, 1, COLUMNS)[None, :, None], np.linspace(0, 1, ROWS)[:, None, None]
    x = across[0, :, 0]
    upper = np.column_stack([UPPER[0] * x, np.full(COLUMNS, UPPER[1]), UPPER[2] - DEEPER * (1 - x**2)])
    lower = opened(np.column_stack([LOWER[0] * x, np.full(COLUMNS, LOWER[1]), np.full(COLUMNS, LOWER[2])]))
    bow = np.array([-0.006, 0.0, 0.0]) * across * np.sin(np.pi * down) * vec.ease(jaw / OPEN)
    return upper * (1 - down) + lower * down + bow


def parts(head, opened, jaw):
    """opened: turns points in head space with the jaw."""
    loose, share = _surface(opened, jaw), float(vec.ease(jaw / OPEN))
    lining, edge = _over(loose, 0.93 + 0.08 * share), _over(loose[:, -1], 0.89 + 0.13 * share)
    grid = np.arange(ROWS * COLUMNS).reshape(ROWS, COLUMNS)
    faces = np.stack([grid[:-1, :-1], grid[:-1, 1:], grid[1:, 1:], grid[1:, :-1]], axis=-1).reshape(-1, 4)
    down = np.linspace(0, 1, ROWS)
    thick = 0.0035 + 0.0075 * np.sin(np.pi * (0.12 + 0.76 * down))
    lip = Sweep("gape", "mouth", edge, np.column_stack([thick, thick * 0.85]), vec.X)
    made = [Shell("mouth_lining", "mouth", head.place(lining.reshape(-1, 3)), faces)]
    for part in both_sides([lip]):
        made.append(Sweep(part.name, part.material, head.place(part.centres), part.radii, head.turn @ part.side))
    return made
