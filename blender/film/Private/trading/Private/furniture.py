"""The trader's desk, with what is on it, and the chair he sits on."""

import math

from ... import finish, kit
from ...build import Build

TOP, DESK, SEAT = 0.77, (0.7, 2.18), (0.8, 2.86)
LONG, DEEP = 2.1, 0.74


def desk():
    (x, y), oak, steel = DESK, kit.wood("#7A5236"), kit.mat("#31364A", rough=0.4, metal=0.7)
    shape = Build().box((x, y, TOP - 0.02), (LONG, DEEP, 0.04), oak).box((x, y + 0.1, TOP - 0.07), (LONG - 0.2, 0.04, 0.06), steel)
    for side in (-1, 1):
        for depth in (-1, 1):
            spot = (x + side * (LONG / 2 - 0.07), y + depth * (DEEP / 2 - 0.06))
            shape.box((*spot, TOP / 2 - 0.02), (0.06, 0.06, TOP - 0.04), steel)
        shape.box((x + side * (LONG / 2 - 0.07), y, 0.1), (0.04, DEEP - 0.14, 0.04), steel)
    shape.obj("desk")
    _things(x, y)


def _things(x, y):
    paper, dark, keys = kit.mat("#F0E8D6", rough=0.9), kit.mat("#20222E", rough=0.5), kit.mat("#454A60", rough=0.6)
    shape = Build()
    for k, (dx, dy, turn) in enumerate(((0.72, 0.05, 0.2), (0.7, 0.02, 0.05), (-0.82, 0.12, -0.25))):
        shape.box((x + dx, y + dy, TOP + 0.003 + 0.003 * k), (0.21, 0.297, 0.004), paper, turn=turn)
    shape.box((x + 0.16, y + 0.03, TOP + 0.012), (0.42, 0.15, 0.022), dark)
    for row in range(4):
        for col in range(12):
            shape.box((x - 0.02 + col * 0.033, y - 0.02 + row * 0.034, TOP + 0.026), (0.027, 0.027, 0.008), keys)
    shape.obj("desk_things")


def chair():
    (x, y), leather, steel = SEAT, finish.cloth("#5A3038", 120.0), kit.mat("#8A90A0", rough=0.25, metal=1.0)
    shape = Build().box((x, y + 0.02, 0.375), (0.5, 0.48, 0.09), leather).box((x, y + 0.32, 0.78), (0.46, 0.07, 0.56), leather, tip=-0.1)
    shape.rod(((x, y + 0.2, 0.36), (x, y + 0.32, 0.6)), 0.025, steel).rod(((x, y, 0.09), (x, y, 0.35)), 0.032, steel)
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.3
        tip = (x + 0.3 * math.cos(a), y + 0.3 * math.sin(a))
        shape.rod(((x, y, 0.12), (*tip, 0.08)), 0.02, steel).ball((*tip, 0.035), (0.035, 0.035, 0.035), kit.mat("#16161C", rough=0.4), sides=12)
    shape.obj("chair")
