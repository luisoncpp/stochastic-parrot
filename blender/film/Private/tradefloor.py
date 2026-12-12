"""What lies on the trading floor in F2, where the lens is: a rug, a bin, a cable, order slips. Room coordinates."""

import math
import random

from . import finish, kit
from .build import Build

RUG, SIZE, THICK = (1.15, 0.45), (2.3, 1.5), 0.008
BIN, HIGH = (-0.62, 2.35), 0.34


def rug():
    (x, y), (w, d) = RUG, SIZE
    shape = Build().box((x, y, THICK / 2), (w, d, THICK), finish.cloth("#7A3A44", 90.0))
    shape.box((x, y, THICK / 2 + 0.0008), (w - 0.14, d - 0.14, THICK), finish.cloth("#B98A58", 90.0))
    shape.box((x, y, THICK / 2 + 0.0016), (w - 0.22, d - 0.22, THICK), finish.cloth("#6A3040", 90.0))
    for k in range(int(d / 0.02)):
        for side in (-1, 1):
            spot = (x + side * (w / 2 + 0.018), y - d / 2 + 0.01 + k * 0.02, 0.002)
            shape.box(spot, (0.036, 0.006, 0.003), kit.mat("#CDB99A", rough=0.95), turn=0.12 * math.sin(k * 2.3))
    return shape.obj("rug")


def bin_full():
    """A wire bin with crumpled orders in it, and one beside it."""
    (x, y), steel, dice = BIN, kit.mat("#8A90A4", rough=0.35, metal=0.9), random.Random(5)
    shape = Build()
    for z, r in ((0.006, 0.115), (HIGH * 0.5, 0.132), (HIGH, 0.15)):
        ring = [(x + r * math.cos(a), y + r * math.sin(a), z) for a in (2 * math.pi * k / 40 for k in range(41))]
        shape.tube(ring, 0.006, steel, sides=8)
    for k in range(22):
        a = 2 * math.pi * k / 22
        shape.rod(((x + 0.115 * math.cos(a), y + 0.115 * math.sin(a), 0.006), (x + 0.15 * math.cos(a), y + 0.15 * math.sin(a), HIGH)), 0.003, steel)
    for k in range(9):
        a, r, z = dice.uniform(0, 6.28), dice.uniform(0.0, 0.07), 0.05 + 0.035 * k
        _ball(shape, (x + r * math.cos(a), y + r * math.sin(a), z), dice)
    _ball(shape, (x - 0.27, y - 0.16, 0.0385), dice)
    return shape.obj("bin")


def _ball(shape, middle, dice):
    """Crumpled paper."""
    rows, n, r = [], 14, 0.04
    for j in range(9):
        b = math.pi * min(max(j / 8, 0.03), 0.97)
        rows.append([tuple(c + r * dice.uniform(0.78, 1.0) * v for c, v in zip(middle, (math.sin(b) * math.cos(2 * math.pi * i / n),
                     math.sin(b) * math.sin(2 * math.pi * i / n), -math.cos(b)))) for i in range(n)])
    shape.shut(rows, (kit.mat("#EFE7D6", rough=0.9), False))


def cable():
    """From behind the desk, along the floor, round to the wall."""
    path = [(-0.25, 2.5, 0.012), (-0.34, 2.2, 0.007), (-0.5, 1.95, 0.007), (-0.95, 1.95, 0.007), (-1.5, 2.15, 0.007), (-2.1, 1.9, 0.007),
            (-2.8, 2.1, 0.007), (-3.6, 2.9, 0.007), (-4.4, 3.9, 0.007), (-5.2, 5.0, 0.007)]
    return Build().tube(path, 0.007, kit.mat("#1C1E2A", rough=0.5), sides=10).obj("cable")


def slips():
    dice, shape = random.Random(8), Build()
    for k in range(7):
        x, y = dice.uniform(-2.3, -1.3), dice.uniform(0.1, 1.9)
        shape.box((x, y, 0.0012 + 0.0004 * k), (0.085, 0.14, 0.0012), kit.mat(("#F3EBDC", "#F0D9A8", "#E8B8B4")[k % 3], rough=0.9), turn=dice.uniform(0, 3))
    return shape.obj("slips")


def near_lens():
    """Standing things, where the lens lies: crumpled orders, slips that curl, a pen. They keep off the coin's way."""
    dice, shape = random.Random(11), Build()
    for x, y in ((0.02, 0.35), (-0.18, -0.2), (0.36, -0.28), (0.6, 0.9), (-1.45, -0.1), (-1.75, 0.5)):
        _ball(shape, (x, y, 0.0385), dice)
    for k, (x, y, turn) in enumerate(((-0.08, 0.05, 0.4), (0.3, 0.2, 1.9), (-1.35, 0.35, 2.6), (-1.6, 0.05, 0.9), (0.14, 0.7, 1.2))):
        _curled(shape, (x, y, turn), kit.mat(("#F3EBDC", "#F0D9A8", "#E8B8B4")[k % 3], rough=0.9))
    shape.obj("litter")
    return Build().rod(((0.22, -0.02, 0.0052), (0.33, 0.06, 0.0052)), 0.005, kit.mat("#1E3A7A", rough=0.3)).obj("pen")


def _curled(shape, place, paper):
    """A slip of paper curled up at both ends. place: x, y, turn."""
    x, y, turn = place
    rows = []
    for k in range(13):
        u = k / 6 - 1
        along, up = 0.07 * math.sin(u * 1.15), 0.0008 + 0.07 * (1 - math.cos(u * 1.15))
        rows.append([(x + along * math.cos(turn) - w * math.sin(turn), y + along * math.sin(turn) + w * math.cos(turn), up) for w in (-0.045, 0.045)])
    shape.sheet(rows, (paper, True))


def dress():
    for make in (rug, bin_full, cable, slips, near_lens):
        make()
