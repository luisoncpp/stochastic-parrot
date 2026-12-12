"""H1's throne: the experts' papers in reams, held by clips, as D6's towers are. It faces -Y until it is turned; its floor is z = 0.

The back is an arch, so that his tail has somewhere to go.
"""

import math
import random

from . import kit, paper, props
from .build import Build

SEAT, DEEP = 0.78, (-0.055, 0.155)        # the seat's top, and where it starts and ends
ARM, PILLAR, BACK = 0.36, 0.36, 0.36      # x of the arms and of the back's pillars; y of the back
SPRING, HIGH = 1.3, 1.9                   # where the arch's lintel lies; the back's top
CUSHION = 0.05                            # the loose ream he sits on


def _pile(shape, dice, block):
    """Reams in layers. block: (middle x, middle y, width, depth, low z, high z, how many side by side)."""
    x, y, wide, deep, z, high, across = block
    tones = [paper._edges(code) for code in paper.TONES]
    while z < high - 0.01:
        tall = min(dice.uniform(0.045, 0.09), high - z)
        for k in range(across):
            spot = (x + (k - (across - 1) / 2) * wide / across + dice.uniform(-0.003, 0.003), y + dice.uniform(-0.003, 0.003), z + tall / 2)
            shape.box(spot, (wide / across - 0.004, deep, tall - 0.0012), dice.choice(tones), turn=dice.uniform(-0.012, 0.012))
        z += tall


def _frame():
    """Pedestal, arms, pillars, the plank that carries the top of the back, and the top."""
    dice, shape, middle = random.Random(19), Build(), sum(DEEP) / 2
    _pile(shape, dice, (0, middle, 0.93, DEEP[1] - DEEP[0], 0.0, SEAT - CUSHION, 3))
    for side in (-1, 1):
        _pile(shape, dice, (side * ARM, middle, 0.21, DEEP[1] - DEEP[0] + 0.02, SEAT - CUSHION, SEAT + 0.17, 1))
        _pile(shape, dice, (side * PILLAR, BACK, 0.23, 0.3, 0.0, SPRING, 1))
        _pile(shape, dice, (side * PILLAR, BACK, 0.23, 0.3, SPRING + 0.03, HIGH - 0.25, 1))
    _pile(shape, dice, (0, BACK, 0.47, 0.28, SPRING + 0.03, HIGH, 2))
    shape.box((0, BACK, SPRING + 0.015), (1.02, 0.32, 0.03), kit.wood("#4A3322"))
    return shape.obj("throne")


def _dress(root):
    press = paper.Press()
    for k, (x, y, z) in enumerate(((-0.31, DEEP[0], 0.66), (0.0, DEEP[0], 0.69), (0.31, DEEP[0], 0.64), (-0.155, DEEP[0], 0.33), (0.155, DEEP[0], 0.32),
                                   (-0.12, BACK - 0.14, 1.82), (0.12, BACK - 0.14, 1.8), (-PILLAR, BACK - 0.15, 1.645), (PILLAR, BACK - 0.15, 1.64), (-PILLAR, BACK - 0.15, 1.2), (PILLAR, BACK - 0.15, 1.17))):
        press.hang(k % 6, ((x, y, z), 0.0), root)


def _crest(root):
    """A fan of great clips on the back, each with its foot in the reams."""
    steel = kit.mat("#C8CCD4", metal=1.0, rough=0.25)
    for k in range(-3, 4):
        clip = props.paperclip(0.42 - 0.03 * abs(k), steel)
        clip.parent, clip.location = root, (0.105 * k, BACK, HIGH + 0.1 - 0.075 * abs(k))
        clip.rotation_euler = (math.pi / 2, 0.16 * k, 0)
    for side in (-1, 1):
        clip = props.paperclip(0.16, steel)
        clip.parent, clip.location, clip.rotation_euler = root, (side * ARM, DEEP[0] + 0.005, SEAT + 0.12), (math.pi / 2, 0, 0)


class Throne:
    def __init__(self, spot, yaw):
        self.root = _frame()
        self.root.location, self.root.rotation_euler = spot, (0, 0, yaw)
        _dress(self.root)
        _crest(self.root)
        shape, middle = Build(), sum(DEEP) / 2
        for k in range(8):
            shape.box((0.001 * (k % 3), 0, CUSHION * (k + 0.5) / 8), (0.31, DEEP[1] - DEEP[0] + 0.01, CUSHION / 8 - 0.0006), paper._edges(paper.TONES[k % 2 + 1]), turn=0.012 * ((k * 5) % 3 - 1))
        self.cushion = shape.obj("throne_cushion", (0, middle, SEAT - CUSHION))
        self.cushion.parent = self.root

    def press(self, amount):
        """How far down he has pushed the ream he sits on, 0 to 1. Returns how high its top is."""
        self.cushion.scale.z = 1 - 0.26 * amount
        return SEAT - 0.26 * CUSHION * amount


def dais(steps=((1.7, 0.16), (1.25, 0.32))):
    shape, low = Build(), 0.0
    for radius, high in steps:
        shape.arc((0, 360), ((0.001, radius), (low, high)), kit.wood("#3A2A24"))
        shape.arc((0, 360), ((radius - 0.03, radius + 0.015), (high - 0.035, high + 0.003)), kit.brass())
        low = high
    shape.obj("dais")
    return low
