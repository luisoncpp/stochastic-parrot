"""The paved square at the foot of the tower: wet flags, lamp posts, and the tower's steps and door."""

import math
import random

from ... import finish, kit
from ...build import Build
from . import tower

FLAG, REACH = 1.5, 24          # metres of a flag; flags to each side
MIDDLE = 28.6                  # y of the square's middle, where he comes down
POSTS = tuple((x, y) for x in (-13.0, 13.0) for y in (9.0, 22.0, 35.0, 48.0)) + tuple((x, y) for x in (-27.0, 27.0) for y in (15.0, 42.0))


def _flags(ground):
    """Each a hair higher or lower than the next, and more or less worn, so the light breaks between them."""
    dice, shape = random.Random(3), Build()
    pale, dark = ([finish.plaster(code) for code in codes] for codes in (("#8A8494", "#948E9A", "#7C7788"), ("#4C4759", "#544F61", "#46424F")))
    for i in range(-REACH, REACH):
        for j in range(-REACH, REACH):
            x, y = (i + 0.5 + 0.5 * (j % 2)) * FLAG, MIDDLE + (j + 0.5) * FLAG
            if y < tower.FACE + 1.0:
                continue
            shape.box((x, y, -0.1 - dice.uniform(0, 0.004)), (FLAG - 0.018, FLAG - 0.018, 0.2), dice.choice(pale if math.hypot(x, y - MIDDLE) % 9 < 2.4 else dark))
    shape.obj("landing_square", (0, 0, ground))
    size = REACH * FLAG
    Build().box((0, MIDDLE, -0.66), (2 * size + 4, 2 * size + 4, 1.2), kit.mat("#0E0D14", rough=0.15)).obj("landing_joints", (0, 0, ground))


def _post(at):
    iron, glow = kit.mat("#16151E", rough=0.4, metal=0.6), kit.mat("#FFC98A", glow=7.0)
    shape = Build()
    shape.tube([(0, 0, 0), (0, 0, 0.5), (0, 0, 0.6), (0, 0, 3.6)], [0.16, 0.13, 0.07, 0.05], iron, sides=12)
    for side in (-1, 1):
        shape.tube([(0, 0, 3.4), (side * 0.3, 0, 3.62), (side * 0.55, 0, 3.6)], 0.03, iron)
        shape.ball((side * 0.55, 0, 3.4), (0.17, 0.17, 0.2), glow)
    shape.obj("landing_post", at)
    return kit.lamp("POINT", ((at[0], at[1] + 0.5, at[2] + 3.3), (0, 0, 0)), (900, "#FFB870", 0.2))


def _door(ground):
    stone, oak, shape = finish.plaster("#6A6270"), kit.wood("#4A2E1C"), Build()
    for k in range(5):
        shape.box((0, tower.FACE + 1.4 - 0.25 * k, 0.09 + 0.18 * k), (6.4 - 0.4 * k, 2.8 - 0.5 * k, 0.18), stone)
    shape.box((0, tower.FACE + 0.05, 2.6), (2.2, 0.2, 3.4), oak)
    for x in (-1.35, 1.35):
        shape.box((x, tower.FACE + 0.1, 2.7), (0.5, 0.5, 3.8), stone)
    shape.box((0, tower.FACE + 0.1, 4.7), (3.4, 0.6, 0.5), stone)
    shape.obj("landing_door", (0, 0, ground))


def build(ground):
    """Returns its lamps."""
    _flags(ground)
    _door(ground)
    return [_post((x, y, ground)) for x, y in POSTS]
