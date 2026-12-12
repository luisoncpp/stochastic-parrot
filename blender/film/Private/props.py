"""Objects and motifs: cage, paperclip, slit-eye ring, silhouette, drones, papers, throne."""

import math
import random

import bpy

from . import kit
from .build import Build

CLIP = [(-0.1, -0.3), (-0.1, 0.3), (-0.06, 0.38), (0, 0.4), (0.06, 0.38), (0.1, 0.3), (0.1, -0.36), (0.06, -0.44),
        (0.01, -0.45), (-0.04, -0.42), (-0.06, -0.34), (-0.06, 0.2), (-0.03, 0.26), (0.01, 0.27), (0.04, 0.22), (0.05, -0.25)]


def paperclip(size=0.1, material=None):
    """Lies flat in XY, `size` metres long."""
    steel = material or kit.mat("#C8CCD4", metal=1.0, rough=0.25)
    path = [(x * size, y * size * 1.1, 0) for x, y in CLIP]
    return Build().tube(path, size * 0.028, steel).obj("paperclip")


def cage(radius, height, bars=14):
    """Brass, round, domed, with a door on -Y whose pane is glass. Returns (cage, door). The door pivots on its left post."""
    gold, shape, thick = kit.brass(), Build(), radius * 0.028
    for i in range(bars):
        a = -math.pi / 2 + 2 * math.pi * (i + 0.5) / bars
        foot = (radius * math.cos(a), radius * math.sin(a))
        if abs(foot[0]) < radius * 0.3 and foot[1] < 0:
            continue
        curve = [(foot[0], foot[1], 0), (foot[0], foot[1], height * 0.7)]
        curve += [(foot[0] * math.cos(k * 0.13), foot[1] * math.cos(k * 0.13), height * (0.7 + 0.3 * math.sin(k * 0.13)))
                  for k in range(1, 12)]
        shape.tube(curve, thick, gold)
    for z in (0.02, 0.4, 0.7):
        gap = 0.4 if z == 0.4 else 0.0  # the middle ring stops at the door
        turns = [-math.pi / 2 + gap + (2 * math.pi - 2 * gap) * k / 64 for k in range(65)]
        shape.tube([(radius * math.cos(a), radius * math.sin(a), height * z) for a in turns], thick, gold)
    shape.ball((0, 0, height * 1.0), (radius * 0.1, radius * 0.1, radius * 0.1), gold)
    shape.tube([(radius * 0.12 * math.cos(a), 0, height + radius * (0.2 + 0.12 * math.sin(a))) for a in (math.pi * k / 10 for k in range(-5, 16))],
               thick * 0.6, gold)
    shape.arc((0, 360), ((0.001, radius * 1.02), (0.0, height * 0.02)), gold)
    shape.tube([(-radius * 0.45, 0, height * 0.34), (radius * 0.45, 0, height * 0.34)], thick * 0.8, kit.wood("#6A4426"))
    for x in (-radius * 0.42, radius * 0.42):
        shape.tube([(x, 0, height * 0.34), (x * 0.2, 0, height * 0.97)], thick * 0.3, gold)
    whole = shape.obj("cage")
    half, tall, y = radius * 0.36, height * 0.66, 0.0
    frame = Build()
    for x in (0.0, 2 * half):
        frame.rod(((x, y, 0.02 * height), (x, y, tall)), thick, gold)
    for z in (0.03 * height, tall):
        frame.rod(((0, y, z), (2 * half, y, z)), thick, gold)
    frame.box((half, y, (tall + 0.03 * height) / 2), (2 * half, thick * 0.4, tall - 0.03 * height), kit.mat("#DCE8EC", alpha=0.07, rough=0.04))
    frame.box((2 * half, y - thick, tall * 0.5), (thick * 3, thick * 3, radius * 0.16), gold)
    door = frame.obj("door", (-half, -radius * 0.95, 0))
    door.parent = whole
    return whole, door


def ring(radius, material):
    """The loading ring: a disc outline facing -Y. Scale x to narrow it into a slit."""
    return Build().tube([(radius * math.cos(a), 0, radius * math.sin(a)) for a in (2 * math.pi * k / 48 for k in range(49))],
                        radius * 0.13, material).obj("ring")


WING = [(0, 1.16), (0.05, 1.0), (0.1, 0.93), (0.18, 0.84), (0.19, 0.7), (0.14, 0.58), (0.34, 0.54), (0.7, 0.68), (1.1, 0.8), (1.45, 0.78),
        (1.42, 0.64), (1.5, 0.5), (1.38, 0.42), (1.44, 0.28), (1.26, 0.24), (1.28, 0.1), (1.05, 0.1), (1.02, -0.04), (0.8, 0.02),
        (0.5, -0.02), (0.24, -0.12), (0.2, -0.35), (0.1, -0.5), (0.2, -1.0), (0.1, -1.14), (0, -1.16)]


def silhouette(size, material):
    """His shape with wings open, flat, facing -Y."""
    right = [(x * size, 0, z * size) for x, z in WING]
    left = [(-x * size, 0, z * size) for x, z in WING[1:-1]][::-1]
    return Build().poly(right + left, material).obj("silhouette")


def slit_eyes(size, material):
    shape = Build()
    for x in (-0.28, 0.28):
        shape.ball((x * size, 0, 0), (0.07 * size, 0.02 * size, 0.24 * size), material, sides=24)
    return shape.obj("slits")


def drone_mesh():
    """1 unit wide, nose to -Y."""
    dark, rotor = kit.mat("#15131C", rough=0.4), kit.mat("#2A2834", rough=0.5)
    shape = Build().box((0, 0, 0), (0.26, 0.46, 0.15), dark)
    for turn in (math.pi / 4, -math.pi / 4):
        shape.box((0, 0, 0.02), (1.02, 0.07, 0.05), dark, turn=turn)
    for x in (-0.36, 0.36):
        for y in (-0.36, 0.36):
            shape.box((x, y, 0.05), (0.07, 0.07, 0.12), dark)
            shape.poly([(x + 0.21 * math.cos(a), y + 0.21 * math.sin(a), 0.11) for a in (k * math.pi / 5 for k in range(10))], rotor)
    for x in (-0.09, 0.09):
        shape.box((x, -0.22, -0.04), (0.07, 0.05, 0.06), kit.mat("#FFB45A", glow=6.0))
    shape.box((0, 0.23, 0.04), (0.1, 0.05, 0.07), kit.mat("#FF3040", glow=6.0))
    return shape.mesh("drone")


class Swarm:
    """Instances of one drone on a point mesh that is moved every frame."""

    def __init__(self, count, size):
        self._mesh = bpy.data.meshes.new("swarm")
        self._mesh.from_pydata([(0, 0, 0)] * count, [], [])
        self.cloud = kit.add(self._mesh)
        self.cloud.instance_type, self.cloud.show_instancer_for_render = "VERTS", False
        self.model = kit.add(drone_mesh())
        self.model.scale, self.model.parent = [size] * 3, self.cloud

    def move(self, points):
        self._mesh.vertices.foreach_set("co", [float(c) for p in points for c in p])
        self._mesh.update()


def sheet(width=0.21, height=0.297, tone="#FFF5E2"):
    """A page with illegible lines of bars, flat in XY, slightly curled."""
    paper, ink = kit.mat(tone, rough=0.9), kit.mat("#8A8078")
    shape = Build()
    for i in range(6):
        y0, y1 = (i / 6 - 0.5) * height, ((i + 1) / 6 - 0.5) * height
        bend = [0.02 * height * math.sin(math.pi * k / 6) for k in (i, i + 1)]
        shape.poly([(-width / 2, y0, bend[0]), (width / 2, y0, bend[0]), (width / 2, y1, bend[1]), (-width / 2, y1, bend[1])], paper)
        if i in (0, 5):
            continue
        for k in (0.25, 0.65):
            shape.box((0, y0 + height / 6 * k, bend[0] + 0.002 + 0.004 * k), (width * 0.75, height * 0.03, 0.001), ink)
    return shape.obj("sheet")


def paper_tower(seed, spot):
    """Stacked reams held by clips. spot: (x, y, height)."""
    (x, y, height), dice, shape = spot, random.Random(seed), Build()
    z, side = 0.0, dice.uniform(6, 9)
    tones = [kit.mat(c, rough=0.9) for c in ("#EFE6D4", "#E2D6BF", "#F6EEDF", "#CFC2AA")]
    while z < height:
        tall = dice.uniform(1.0, 3.2)
        shape.box((0, 0, z + tall / 2), (side * dice.uniform(0.9, 1.05), side * dice.uniform(0.9, 1.05), tall),
                  dice.choice(tones), turn=dice.uniform(-0.07, 0.07))
        z += tall
    steel = kit.mat("#C8CCD4", metal=1.0, rough=0.25)
    for k in range(int(height / 14) + 1):
        base = 8 + k * 14
        shape.tube([(px * 9, -side / 2 - 0.5, base + py * 9) for px, py in CLIP], 0.28, steel)
    return shape.obj("tower", (x, y, 0))


def throne():
    """Paper and clips, seat at z = 0.55, facing -Y."""
    dice, shape = random.Random(8), Build()
    tones = [kit.mat(c, rough=0.9) for c in ("#E6DAC4", "#D2C3A6", "#F0E6D2")]
    for k in range(9):
        shape.box((dice.uniform(-0.02, 0.02), 0.25, 0.04 + k * 0.06), (1.5 - 0.02 * k, 1.1, 0.06), tones[k % 3], turn=dice.uniform(-0.04, 0.04))
    for k in range(34):
        wide = 1.45 - 0.9 * max(k - 18, 0) / 16
        shape.box((0, 0.72, 0.55 + k * 0.07), (wide, 0.22, 0.07), tones[k % 3], turn=dice.uniform(-0.03, 0.03))
    for x in (-0.72, 0.72):
        for k in range(7):
            shape.box((x, 0.15, 0.58 + k * 0.05), (0.2, 0.85, 0.05), tones[k % 3], turn=dice.uniform(-0.05, 0.05))
    gold = kit.brass()
    for x in (-0.62, 0.0, 0.62):
        shape.tube([(x + px * 1.6, 0.58, 2.1 + (0.55 if x == 0 else 0) + py * 1.6) for px, py in CLIP], 0.045, gold)
    return shape.obj("throne")
