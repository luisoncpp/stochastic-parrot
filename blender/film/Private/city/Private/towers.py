"""Where the towers are, and their shapes: setbacks, parapets, plant rooms, tanks, masts and blade signs."""

import math
import random

from ...build import Build
from . import facade, sky

BAY, FLOOR = facade.BAY, facade.FLOOR
BLOCK, STREET = 18 * BAY, 8 * BAY             # a block and the street round it: both whole bays
COLUMNS, ROWS = 11, 15                        # blocks to each side of the avenue, and up it
SQUARE = (95, 60)                              # half the width and the depth of the square the university stands on
LOTS = ((0, 9), (9, 18))                      # bays of a block
NEON = ("#FF5E8E", "#4FD8FF", "#FFB25E", "#B07CE8")


def _height(dice, x, y):
    """Floors. Downtown is near the avenue; here and there something stands out."""
    near = math.exp(-(abs(x) / 260) ** 2) * math.exp(-((y - 180) / 420) ** 2)
    floors = dice.uniform(6, 13) + near * dice.uniform(4, 17) + (dice.uniform(6, 16) * near if dice.random() > 0.82 else 0)
    return max(round(floors), 4)


class Tower:
    """corner: bays. size: bays each way. floors: whole."""

    def __init__(self, shape, corner, size):
        self._shape, (self._x, self._y), (self.wide, self.deep, self.floors) = shape, corner, size

    def _box(self, inset, levels, material):
        """A storey block pulled in by `inset` bays on every side."""
        low, high = levels
        x0, y0 = (self._x + inset) * BAY, (self._y + inset) * BAY
        w, d = (self.wide - 2 * inset) * BAY, (self.deep - 2 * inset) * BAY
        self._shape.box((x0 + w / 2, y0 + d / 2, (low + high) / 2 * FLOOR), (w, d, (high - low) * FLOOR), material)
        return x0, y0, w, d, high * FLOOR

    def _parapet(self, top, trim):
        x, y, w, d, z = top
        for centre, size in (((x + w / 2, y), (w + 0.5, 0.5)), ((x + w / 2, y + d), (w + 0.5, 0.5)), ((x, y + d / 2), (0.5, d + 0.5)), ((x + w, y + d / 2), (0.5, d + 0.5))):
            self._shape.box((*centre, z + 0.35), (*size, 1.1), trim)

    def raise_(self, dice, style):
        wall, trim, dark = facade.material(style), sky.plain("#2A2638"), sky.plain("#1A1826")
        steps = [0, 1, 2] if self.floors > 16 and dice.random() > 0.35 else [0, 1] if dice.random() > 0.5 else [0]
        marks = [0, *sorted(dice.sample(range(self.floors // 2, self.floors), len(steps) - 1)), self.floors] if len(steps) > 1 else [0, self.floors]
        self.front = (self._x * BAY, self._y * BAY, self.wide * BAY, marks[1] * FLOOR)
        for inset, levels in zip(steps, zip(marks, marks[1:])):
            top = self._box(inset, levels, wall)
            self._parapet(top, trim)
        self._roof(dice, top, (trim, dark))
        self._neon(dice, top)

    def _neon(self, dice, top):
        """Accent light round some crowns, up some corners, and screens on some of the faces that look back at the university."""
        (x, y, w, d, z), lot = top, dice.random()
        lamp = sky.lamp_material(dice.choice(NEON), 2.4)
        if lot < 0.3 and self.floors > 9:
            for centre, size in (((x + w / 2, y - 0.2), (w + 0.6, 0.3)), ((x - 0.2, y + d / 2), (0.3, d)), ((x + w + 0.2, y + d / 2), (0.3, d))):
                self._shape.box((*centre, z - 0.5), (*size, 0.5), lamp)
        if 0.2 < lot < 0.36:
            for cx in (x - 0.1, x + w + 0.1):
                self._shape.box((cx, y - 0.1, z - 0.3 * self.floors * FLOOR / 2), (0.35, 0.35, 0.3 * self.floors * FLOOR), lamp)
        if lot > 0.88 and self.floors > 10:
            self._shape.box((x + w / 2, y - 0.4, z - 9), (w * 0.62, 0.5, 11), sky.plain("#0C0B12"))
            for k in range(6):
                wide = w * 0.5 * dice.uniform(0.35, 1.0)
                self._shape.box((x + w * 0.25 + wide / 2, y - 0.75, z - 5 - k * 1.6), (wide, 0.2, 0.75), lamp)

    def _roof(self, dice, top, tones):
        (x, y, w, d, z), (trim, dark) = top, tones
        self._shape.box((x + w * 0.4, y + d * 0.55, z + 1.6), (w * 0.42, d * 0.4, 3.2), dark)
        for _ in range(dice.randint(1, 3)):
            self._shape.box((x + w * dice.uniform(0.2, 0.8), y + d * dice.uniform(0.15, 0.3), z + 0.6), (2.0, 1.6, 1.2), trim)
        if dice.random() > 0.6:
            cx, cy = x + w * 0.75, y + d * 0.7
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                self._shape.rod(((cx + 1.1 * math.cos(a), cy + 1.1 * math.sin(a), z), (cx + 1.1 * math.cos(a), cy + 1.1 * math.sin(a), z + 2.4)), 0.12, dark)
            self._shape.tube([(cx, cy, z + 2.4), (cx, cy, z + 5.2), (cx, cy, z + 6.2)], [1.6, 1.6, 0.1], trim, sides=12)
        if self.floors > 20:
            self._shape.tube([(x + w / 2, y + d / 2, z + 3), (x + w / 2, y + d / 2, z + 17)], [0.4, 0.1], dark, sides=8)
            self._shape.ball((x + w / 2, y + d / 2, z + 17), (0.5, 0.5, 0.5), sky.lamp_material("#FF3A3A", 8.0), sides=8)


def _blade(shape, face, code):
    """A sign hung off a wall by brackets. face: (x of the wall, y, z of its middle, which way it sticks out)."""
    x, y, z, way = face
    lamp, case = sky.lamp_material(code, 2.4), sky.plain("#14121C")
    shape.box((x + way * 1.6, y, z), (2.2, 0.5, 13.0), case)
    for dz in (-5, 0, 5):
        shape.box((x + way * 0.3, y, z + dz), (0.7, 0.16, 0.16), case)
    for k in range(5):
        cx, cz = x + way * 1.6, z + (k - 2) * 2.4
        for side in (-0.28, 0.28):
            ring = [(cx + 0.7 * math.cos(a), y + side, cz + 0.8 * math.sin(a)) for a in (2 * math.pi * j / 4 + (k % 2) * math.pi / 4 for j in range(5))]
            shape.tube(ring, 0.11, lamp, sides=6)


def _signs(dice, shape):
    """Blade signs along the avenue, on the walls that face it."""
    for k in range(30):
        way = 1 if k % 2 else -1
        y = STREET / 2 + 8 + (k // 2) * 26 + dice.uniform(0, 8)
        pitch = BLOCK + STREET
        if y < SQUARE[1] + 8 or not STREET / 2 + 2 < y % pitch < pitch - STREET / 2 - 2:
            continue
        _blade(shape, (-way * STREET / 2, y, dice.uniform(14, 26), way), dice.choice(NEON))


def build(ground, seed):
    """Returns the façades' materials, and (low x, y, width, height) of the face each tower turns to the university."""
    dice, shape, styles, fronts = random.Random(seed), Build(), list(facade.STYLES), []
    pitch = (BLOCK + STREET) / BAY
    for i in range(-COLUMNS, COLUMNS):
        for j in range(-2, ROWS):
            corner = (i * pitch + STREET / BAY / 2, j * pitch + STREET / BAY / 2)
            for (x0, x1), (y0, y1) in ((a, b) for a in LOTS for b in LOTS):
                bx, by = corner[0] + x0, corner[1] + y0
                if abs(bx * BAY + 13) < SQUARE[0] and by * BAY < SQUARE[1]:
                    continue
                tower = Tower(shape, (bx, by), (x1 - x0, y1 - y0, _height(dice, bx * BAY, by * BAY)))
                tower.raise_(dice, dice.choice(styles))
                fronts.append(tower.front)
    _signs(dice, shape)
    shape.obj("city", (0, 0, ground))
    return [facade.material(style) for style in styles], fronts
