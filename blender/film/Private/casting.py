"""Who sits where, and things drawn over time."""

import math
import random

from mathutils import Matrix, Vector

from . import kit, people, props
from .build import Build
from .clock import lin, talk
from .room import facing, row_spot

SPACING = 1.0  # metres between sitters


def seated(row, degrees, look):
    """Someone on a bench, hands free, facing the stage."""
    spot = row_spot(row, degrees)
    return people.Person(look, "sit").put(spot, facing(spot))


def panel(row=0, angles=(246, 254, 262, 278, 286, 294)):
    return [seated(row, a, i) for i, a in enumerate(angles)]


def audience(rows, taken=()):
    """Sitters in linked copies that fill rows. taken: (row, degrees) already occupied. Returns (root, head) pairs."""
    dice, places = random.Random(4), [[] for _ in range(6)]
    for row in rows:
        x, y, z = row_spot(row, 270)
        step = math.degrees(SPACING / abs(y))
        for k in range(int(148 / step)):
            degrees = 196 + (k + 0.5 * (row % 2)) * step
            if any(r == row and abs(a - degrees) < step * 0.8 for r, a in taken):
                continue
            x, y, z = row_spot(row, degrees + dice.uniform(-0.12, 0.12) * step)
            places[dice.randrange(6)].append((x, y, z, facing((x, y)) + dice.uniform(-0.08, 0.08)))
    return [pair for look, spots in enumerate(places) for pair in people.crowd(spots, look, "sit")]


def rest_hands(person):
    """Both hands on the desk in front of a sitter, wherever the body leans."""
    yaw, low = person.root.rotation_euler.z, Vector((0, 0, -1))
    flat = Matrix.Translation(person.root.location) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(person.style.height, 4)
    for side, (_, wrist, way) in enumerate(people.rest(person.style, "sit").values()):
        ahead, out = Matrix.Rotation(yaw, 3, "Z") @ way, Matrix.Rotation(yaw, 3, "Z") @ Vector((people.SIDES[side] * 0.55, 0.35, -1.0))
        person.reach(side, flat @ wrist, way=ahead, palm=low, pole=out)


def laugh(person, t, amount=1.0):
    """Shaking shoulders, head back, mouth open. Everyone who laughs at the same t laughs the same. Their hands stay on the desk."""
    shake = amount * math.sin(t * 21)
    yaw = person.root.rotation_euler.z
    person.root.rotation_euler = (-0.05 * amount + 0.022 * shake, 0, yaw)
    person.look(0, -0.2 * amount + 0.05 * shake, 0).speak(amount * (0.6 + 0.3 * shake / max(amount, 0.01))).mood(0.8 * amount, 0.8)
    rest_hands(person)


def chatter(person, t, seed=0):
    person.look(0.25 * math.sin(t * 1.7 + seed * 2), 0.05 * math.sin(t * 5 + seed)).speak(talk(t, seed))
    person.arm(0, 0.5 + 0.35 * math.sin(t * 3.1 + seed)).arm(1, 0.4 + 0.3 * math.sin(t * 2.3 + seed * 3))


class Stroke:
    """A line drawn over time: short rods shown up to a share of the length."""

    def __init__(self, path, radius, material):
        self.path = path
        self._bits = [Build().rod((a, b), radius, material).obj("stroke") for a, b in zip(path, path[1:])]

    def draw(self, share):
        for i, bit in enumerate(self._bits):
            bit.hide_render = i >= share * len(self._bits)

    def tip(self, share):
        place = min(max(share, 0.0), 1.0) * (len(self.path) - 1)
        i = min(int(place), len(self.path) - 2)
        a, b = self.path[i], self.path[i + 1]
        return tuple(p + (q - p) * (place - i) for p, q in zip(a, b))


class Frame:
    """The recognition box in the XZ plane: four strokes, one per beat."""

    def __init__(self, centre, size, material):
        (x, y, z), (w, h) = centre, (size[0] / 2, size[1] / 2)
        corners = [(x - w, y, z + h), (x - w, y, z - h), (x + w, y, z - h), (x + w, y, z + h), (x - w, y, z + h)]
        self._sides = [Stroke([tuple(a + (b - a) * k / 8 for a, b in zip(p, q)) for k in range(9)], size[2], material)
                       for p, q in zip(corners, corners[1:])]

    def draw(self, t, start, beat=60 / 140):
        for i, side in enumerate(self._sides):
            side.draw(lin(t, start + i * beat, start + i * beat + beat * 0.5))

    def tip(self, t, start, beat=60 / 140):
        i = min(max(int((t - start) / beat), 0), 3)
        return self._sides[i].tip(lin(t, start + i * beat, start + i * beat + beat * 0.5))


class Bars:
    """A projected bar chart in the XZ plane: rescale() shrinks everything until it looks ordinary."""

    def __init__(self, at, size, heights):
        self.root, (w, h) = kit.add(None, at), size
        light, red = kit.mat("#F3EBDC", glow=2.2), kit.mat("#E8AA38", glow=2.6)
        self._bars = []
        for i, level in enumerate(heights):
            thing = Build().box((0, 0, 0.5), (w / len(heights) * 0.55, 0.01, 1), red if i == len(heights) - 1 else light).obj("bar")
            thing.parent, thing.location = self.root, ((i + 0.5) / len(heights) * w - w / 2, 0, 0)
            thing.scale = (1, 1, level * h)
            self._bars.append(thing)
        axis = Build().box((0, 0, -0.02), (w * 1.06, 0.01, 0.03), light).box((-w * 0.53, 0, h / 2), (0.03, 0.01, h), light)
        axis.obj("axis").parent = self.root
        self._levels, self._height = heights, h

    def rescale(self, factor):
        for thing, level in zip(self._bars, self._levels):
            thing.scale[2] = max(level * self._height * factor, 0.01)


def falling_sheets(count, seed, region):
    """Pages that drift. region: (low corner, high corner). Returns show(t) -> None."""
    (low, high), dice = region, random.Random(seed)
    pages = [(props.sheet(), [dice.uniform(a, b) for a, b in zip(low, high)], dice.uniform(0, 6)) for _ in range(count)]
    tall = high[2] - low[2]

    def show(t, speed=0.6):
        for page, (x, y, z), seed_ in pages:
            page.location = (x + 0.25 * math.sin(t * 1.8 + seed_), y + 0.2 * math.sin(t * 1.3 + seed_ * 2),
                             low[2] + (z - low[2] - t * speed) % tall)
            page.rotation_euler = (0.6 * math.sin(t * 2 + seed_), 0.5 * math.sin(t * 1.6 + seed_ * 3), seed_ + t * 0.5)
    return show
