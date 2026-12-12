"""The professor's papers, as I2 left them: on the stage's floor and round his feet in the pit."""

import math
import random

from ... import kit, paper, pictures
from ...build import Build
from .. import plan

OVER = 0.0012       # between one page and the next


def _page(number):
    """A page that lies on the floor face up, one corner lifted a little."""
    (wide, tall), rows = paper.PAGE, []
    for j in range(9):
        y = tall * (j / 8 - 0.5)
        rows.append([(wide * (k / 6 - 0.5), y, 0.0004 + 0.02 * max((k / 6) * (j / 8) - 0.45, 0) ** 2 * (1 + number % 3)) for k in range(7)])
    return Build().sheet(rows, (pictures.printed(f"words{number}", paper.PAGE, (0, 1)), True)).mesh(f"floor_page{number}")


def _spots(dice):
    """On the stage, clear of the dais and the hole, then in the pit, inside the cage."""
    (px, py, deep), radius = plan.PIT
    while True:
        r, a = plan.DISC * math.sqrt(dice.random()) * 0.96, dice.uniform(0, 2 * math.pi)
        x, y = r * math.cos(a), r * math.sin(a)
        if r > 1.95 and math.hypot(x - px, y - py) > radius + 0.22:
            yield x, y, 0.004


def pages():
    dice, meshes = random.Random(64), [_page(k) for k in range(6)]
    spots, (px, py, deep), count = _spots(dice), plan.PIT[0], 0
    places = [next(spots) for _ in range(34)]
    for _ in range(9):
        r, a = 0.92 * math.sqrt(dice.random()), dice.uniform(0, 2 * math.pi)
        places.append((px + r * math.cos(a), py + r * math.sin(a), deep + 0.004))
    for x, y, z in places:
        page = kit.add(meshes[dice.randrange(6)], (x, y, z + OVER * count * 0.4))
        page.name, page.rotation_euler = "floor_page", (0, 0, dice.uniform(0, 6.28))
        count += 1
