"""I2: the papers the Chief throws. Each has one flight, pure in t: out of his arms, up, then down like a leaf, and it stays where it lands."""

import math
import random

from mathutils import Euler, Vector

from . import kit, paper, pictures, revolve
from .build import Build
from .clock import lin, seg
from .tempo_bridge import THROWS

COUNT, WIDE, TALL = 46, 0.21, 0.297
GONE = THROWS + 0.12                       # when they leave his hands
REST, HALF = 0.0035, 0.19                  # how high one lies; half a page, corner to corner
HANDS, WAY = Vector((0.0, 3.75, 1.24)), Vector((0.0, -1.0, 0.0))   # the middle of the pile he holds in I2, the way he throws


def _page(number):
    """Flat in XY, face up, a little curled."""
    rows = [[(WIDE * (k / 6 - 0.5), TALL * (j / 8 - 0.5), 0.012 * (abs(k / 3 - 1) ** 2) * (0.4 + 0.6 * j / 8)) for k in range(7)] for j in range(9)]
    return Build().sheet(rows, (pictures.printed(f"words{number}", paper.PAGE, (0, 1)), True)).mesh(f"armful{number}")


def _clear(spot):
    """Where a page may lie: on the disc, off the dais, wholly on the lift or wholly off it."""
    edge = math.hypot(spot.x, spot.y - revolve.AHEAD) - revolve.PIT
    return 1.95 < math.hypot(spot.x, spot.y) < 4.6 and abs(edge) > HALF


class Page:
    def __init__(self, dice, thing, layer):
        self.thing = thing
        self.start = HANDS + Vector((dice.uniform(-0.04, 0.04), dice.uniform(-0.02, 0.02), 0.001 * layer))
        self.end = Vector()
        while not _clear(self.end):
            self.end = HANDS + WAY * dice.uniform(-0.5, 2.6) + Vector((dice.uniform(-2.6, 2.6), 0, 0))
        self.end = Vector((self.end.x, self.end.y, REST + 0.0006 * (layer % 7)))
        self.leaves, self.turn = GONE + dice.uniform(0, 0.14), dice.uniform(0, 2 * math.pi)
        self.peak, self.down = dice.uniform(2.2, 3.3), dice.uniform(1.2, 3.0)           # how high it flies, how long it takes to come down
        self.swing = (dice.uniform(0, 6.28), dice.uniform(4.0, 6.5), dice.uniform(0.35, 0.8))

    def at(self, t):
        """(place, turn)."""
        if t <= self.leaves:
            return self.start.copy(), Euler((0, 0, math.pi))
        top = self.leaves + 0.42
        up, fall = lin(t, self.leaves, top), lin(t, top, top + self.down)
        rise, (phase, speed, wide) = 1 - (1 - up) ** 2, self.swing
        loose = seg(t, self.leaves + 0.1, self.leaves + 0.5) * (1 - fall ** 4)
        rock = math.sin(phase + speed * (t - self.leaves)) * loose
        spot = self.start.lerp(self.end, 0.62 * rise + 0.38 * fall) + Vector((math.cos(self.turn), math.sin(self.turn), 0)) * 0.16 * rock
        high = self.start.z + (self.peak - self.start.z) * rise
        flat = seg(t, self.leaves, self.leaves + 0.5)
        turn = Euler((wide * rock, 0.5 * wide * rock, math.pi + (self.turn + 1.5 * (1 - fall)) * flat))
        spot.z = high + (self.end.z - high) * fall
        if fall < 1:                                                                    # a tilted page's corner stays off the floor
            spot.z = max(spot.z, self.end.z + 0.15 * abs(math.sin(turn.x)) + 0.11 * abs(math.sin(turn.y)))
        return spot, turn


class Armful:
    """The papers, whether held, in the air or on the floor."""

    def __init__(self):
        dice, self.pages = random.Random(12), []
        meshes = [_page(k) for k in range(6)]
        for k in range(COUNT):
            thing = kit.add(meshes[k % 6])
            thing.name = f"armful_{k:02d}"
            self.pages.append(Page(dice, thing, k))

    def show(self, t, shift=Vector()):
        """shift: how far the hands that hold them are from HANDS."""
        for page in self.pages:
            spot, turn = page.at(t)
            page.thing.location, page.thing.rotation_euler = spot + shift * (1 - lin(t, page.leaves, page.leaves + 0.4)), turn
        return self

    def sink(self, floor):
        """The pages that lie on the lift go down with it."""
        for page in self.pages:
            if math.hypot(page.end.x, page.end.y - revolve.AHEAD) < revolve.PIT:
                page.thing.location.z += floor

    def dock(self):
        """Turned half way round with the disc."""
        for page in self.pages:
            page.thing.location.x, page.thing.location.y = -page.thing.location.x, -page.thing.location.y
            page.thing.rotation_euler.z += math.pi
