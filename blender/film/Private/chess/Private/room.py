"""The club room round the table, at night: panelled walls, a tall window with the city beyond, bookshelves, a hanging lamp."""

import math
import random

from ... import finish, kit
from ...build import Build
from . import board

LAMP = (0.05, 0.16)
HALF, HIGH = (2.5, 2.5), 2.9     # half of it along X and Y, its ceiling


def _walls():
    (x, y), oak, dark = HALF, kit.wood("#4E2E1C"), kit.wood("#2E1A12")
    Build().box((0, 0, -0.05), (2 * x, 2 * y, 0.1), finish.planks("#5A3A26")).obj("floor")
    green, shape = finish.plaster("#2C4034"), Build()
    shape.box((0, 0, HIGH + 0.05), (2 * x, 2 * y, 0.1), finish.plaster("#3A3530"))
    for side in (-1, 1):
        shape.box((side * (x + 0.05), 0, HIGH / 2), (0.1, 2 * y, HIGH), green).box((0, side * (y + 0.05), HIGH / 2), (2 * x, 0.1, HIGH), green)
    shape.obj("wall")
    panel = Build()
    for side in (-1, 1):
        panel.box((side * (x - 0.012), 0, 0.5), (0.024, 2 * y, 1.0), oak).box((0, side * (y - 0.012), 0.5), (2 * x, 0.024, 1.0), oak)
        panel.box((side * (x - 0.03), 0, 1.02), (0.06, 2 * y, 0.05), dark).box((0, side * (y - 0.03), 1.02), (2 * x, 0.06, 0.05), dark)
        for k in range(9):
            panel.box((side * (x - 0.03), -y + 0.25 + k * 0.54, 0.52), (0.02, 0.05, 0.9), dark).box((-x + 0.25 + k * 0.58, side * (y - 0.03), 0.52), (0.05, 0.02, 0.9), dark)
    panel.obj("panelling")


def _shelves():
    """Bookshelves along the wall behind the grandmaster."""
    dice, x, dark, shape = random.Random(4), -HALF[0] + 0.16, kit.wood("#2E1A12"), Build()
    for y0, y1 in ((-2.2, -0.75), (0.75, 2.2)):
        for z in (1.06, 1.42, 1.78, 2.14, 2.5):
            shape.box((x, (y0 + y1) / 2, z), (0.28, y1 - y0, 0.025), dark)
        for y in (y0, y1):
            shape.box((x, y, 1.78), (0.28, 0.03, 1.5), dark)
        for z in (1.0725, 1.4325, 1.7925, 2.1525):
            y = y0 + 0.03
            while y < y1 - 0.08:
                wide, tall = dice.uniform(0.02, 0.05), dice.uniform(0.2, 0.3)
                shape.box((x + 0.01, y + wide / 2, z + tall / 2), (0.2, wide * 0.94, tall), kit.mat(dice.choice(("#6E2F2A", "#2E4A56", "#7A5A2A", "#3A2E4A", "#4A5A38", "#8A7050")), rough=0.8))
                y += wide
    shape.obj("shelves").rotation_euler.z = math.pi / 2


def _window():
    """Between the shelves, behind the grandmaster: the city's lights, out of focus."""
    x, dice, trim, shape = -HALF[0] + 0.01, random.Random(9), kit.wood("#2E1A12"), Build()
    shape.box((x, 0, 1.75), (0.012, 1.2, 1.5), kit.mat("#151B3E", glow=0.35))
    for _ in range(90):
        high = dice.uniform(1.02, 2.1)
        shape.box((x + 0.008, dice.uniform(-0.58, 0.58), high), (0.004, 0.018, 0.026), kit.mat(dice.choice(("#FFC27A", "#FFD9A0", "#8FB4FF", "#FF7A9A")), glow=3.0))
    for y in (-0.62, 0.0, 0.62):
        shape.box((x + 0.03, y, 1.75), (0.06, 0.05, 1.56), trim)
    for z in (0.98, 1.75, 2.52):
        shape.box((x + 0.03, 0, z), (0.06, 1.29, 0.05), trim)
    shape.obj("window").rotation_euler.z = math.pi / 2


def _lamp():
    shade, shape = kit.mat("#1E4034", rough=0.3, metal=0.2), Build()
    x, y = LAMP
    shape.tube([(x, y, 1.95), (x, y, 1.83), (x, y, 1.75)], [0.03, 0.12, 0.25], shade, sides=40)
    shape.disc((x, y, 1.755), 0.2, kit.mat("#FFE2B4", glow=3.0))
    shape.rod(((x, y, 1.95), (x, y, HIGH)), 0.006, kit.brass())
    shape.obj("lamp")
    light = kit.lamp("SPOT", ((x, y, 1.74), (x, y, board.TOP)), (62, "#FFCF96", 105))
    light.data.shadow_soft_size = 0.05


def build(s):
    s.air("#0E1228", 0.35)
    for make in (_walls, _shelves, _window, _lamp):
        make()
    kit.lamp("AREA", ((0.7, 0.9, 1.5), (-0.1, 0.0, 0.85)), (17, "#FFD3A0", 0.3))
    kit.lamp("AREA", ((-1.5, -0.6, 1.5), (-0.1, 0, 0.9)), (13, "#7F94FF", 0.35))
    kit.lamp("AREA", ((-0.6, -1.3, 2.7), (-0.6, -2.5, 1.3)), (75, "#FFC890", 1.6))
