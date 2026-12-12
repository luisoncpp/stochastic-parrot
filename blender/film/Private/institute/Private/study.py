"""The Chief's study: a desk against the window, heaped with papers, a green lamp, shelves behind."""

import math
import random

from mathutils import Matrix, Vector

from ... import finish, holding, kit, pictures, props
from ...build import Build
from ...people import Person
from .front import STUDY, THICK

DESK = 0.79                                      # its top, level with the sill
SEAT = (-0.95, 1.62, 0.0)
PAGE, PAPER = (-1.06, 1.13, DESK + 0.004), (0.21, 0.297)
CLIP = ((-0.47, 1.1), (-0.46, 0.235), 0.4)        # where the paperclip lies, where it meets the glass, how far it climbs
ON_GLASS = 0.235 - THICK / 2 - 0.0056
STANDS = 0.0371                                   # how much higher its middle is when it stands on end: its lower half (0.0392) less the flat lift, so it rests on the desk
LAMP = (-1.95, 1.0, DESK)


def _room():
    wall, oak, shape = finish.plaster("#7A5A40"), kit.wood("#3E2618"), Build()
    shape.box((-0.8, 2.9, -0.05), (6.0, 5.0, 0.1), finish.planks("#5A3A26")).box((-0.8, 2.9, 3.3), (6.0, 5.0, 0.1), wall)
    shape.box((-0.8, 5.2, 1.6), (6.0, 0.1, 3.3), wall)
    for x in (-3.8, 2.2):
        shape.box((x, 2.9, 1.6), (0.1, 5.0, 3.3), wall)
    shape.obj("study")
    case, dice = Build(), random.Random(6)
    for z in (0.5, 0.9, 1.3, 1.7, 2.1, 2.5):
        case.box((-0.8, 5.02, z), (5.4, 0.28, 0.03), oak)
        x = -3.4
        while x < 1.75:
            wide, tall = dice.uniform(0.03, 0.07), dice.uniform(0.22, 0.34)
            case.box((x + wide / 2, 4.98, z + 0.015 + tall / 2), (wide * 0.94, 0.2, tall),
                     kit.mat(dice.choice(("#7A2F2A", "#2E4A56", "#8A6A2A", "#3A2E4A", "#4A5A38", "#A08458")), rough=0.8))
            x += wide
    case.obj("study_shelves")


def _desk():
    oak, dark, shape = kit.wood("#6B3F22"), kit.wood("#3E2416"), Build()
    shape.box((-0.95, 0.9, DESK - 0.02), (2.5, 0.92, 0.04), oak)
    for x in (-2.0, 0.1):
        shape.box((x, 0.92, (DESK - 0.04) / 2), (0.38, 0.8, DESK - 0.04), dark)
    shape.box(((STUDY[0] + STUDY[1]) / 2, (THICK + 0.04) / 2, DESK - 0.02), (STUDY[1] - STUDY[0], THICK + 0.06, 0.04), oak)
    shape.obj("desk")
    chair, (x, y, _) = Build(), SEAT
    chair.box((x, y + 0.02, 0.44), (0.56, 0.5, 0.07), dark).box((x, y + 0.33, 0.95), (0.6, 0.08, 0.9), kit.mat("#4A1E1C", rough=0.5))
    for dx in (-0.24, 0.24):
        for dy in (-0.2, 0.24):
            chair.box((x + dx, y + dy, 0.21), (0.05, 0.05, 0.42), dark)
    chair.obj("study_chair")


def _heaps():
    """Papers on both sides of him: stacks of sheets, the top ones printed."""
    dice = random.Random(12)
    for k, (x, y, count) in enumerate(((-1.75, 1.1, 34), (-1.5, 0.78, 60), (-1.78, 0.72, 84), (-0.28, 1.0, 46), (-0.02, 0.8, 92), (0.02, 1.14, 60), (-0.3, 0.68, 16))):
        pile = Build()
        for n in range(count // 2):
            turn = dice.uniform(-0.12, 0.12)
            pile.box((x + dice.uniform(-0.006, 0.006), y + dice.uniform(-0.006, 0.006), DESK + 0.004 * n + 0.002), (*PAPER, 0.0034),
                     kit.mat(dice.choice(("#F3EBDC", "#E9DFC8", "#FBF4E6")), rough=0.9), turn=turn)
        pile.obj("papers")
        top = Build().poly([(a * PAPER[0] / 2, b * PAPER[1] / 2, 0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], pictures.printed(f"paper{k % 4}", PAPER)).obj("papers_top")
        top.matrix_world = Matrix.Translation((x, y, DESK + 0.004 * (count // 2) + 0.001)) @ Matrix.Rotation(math.pi + 0.1 * (k - 3), 4, "Z")


def _lamp():
    x, y, z = LAMP
    shape = Build().tube([(x, y, z), (x, y, z + 0.02)], 0.09, kit.brass(), sides=24).rod(((x, y, z), (x, y, z + 0.4)), 0.012, kit.brass())
    shape.tube([(x - 0.14, y, z + 0.42), (x + 0.14, y, z + 0.42)], 0.07, kit.mat("#1E6A4A", glow=0.35), sides=20).obj("desk_lamp")
    kit.lamp("POINT", ((x + 0.06, y, z + 0.32), (0, 0, 0)), (16, "#FFC27A", 0.06))
    kit.lamp("AREA", ((-0.8, 2.0, 2.9), (-0.9, 1.2, 0.8)), (46, "#FFC890", 0.6))
    kit.lamp("AREA", ((-1.5, 0.6, 2.4), (-0.95, 1.5, 1.2)), (26, "#FFD3A0", 0.4))
    kit.lamp("AREA", ((-0.8, 3.2, 3.1), (-0.8, 5.0, 1.3)), (50, "#FFC890", 1.4))


class Study:
    """The room and the man. act() moves him, clip() the paperclip."""

    def __init__(self):
        for make in (_room, _desk, _heaps, _lamp):
            make()
        self.chief = Person("chief", "sit")
        self.pen = holding.Pen(self.chief, 0)
        sheet = Build().poly([(a * PAPER[0] / 2, b * PAPER[1] / 2, 0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], kit.mat("#FBF4E6", rough=0.9)).obj("papers_page")
        sheet.matrix_world = Matrix.Translation(PAGE) @ Matrix.Rotation(math.pi, 4, "Z")
        self.steel = props.paperclip(0.075)
        self.nib = Build().rod(((0, 0, 0), (0, 0, 0.014)), 0.0022, kit.mat("#C8CCD4", metal=1.0, rough=0.25)).obj("nib")

    def spot(self, across, down):
        """A point of the page, as he reads it: across 0 to 1, down 0 to 1. He faces -Y, so his right is -X."""
        return Vector(PAGE) + Vector(((0.5 - across) * 0.17, (down - 0.5) * 0.25, 0.001))

    def clip(self, share, up, climb):
        """Shares of its way along the desk to the window, of standing up against the glass, of climbing it."""
        (a, b, high), tilt = CLIP, math.pi / 2 * up
        onto = min(climb / 0.35, 1.0) * ON_GLASS       # off the frame's rail, onto the pane above it
        spot = Vector((a[0] + (b[0] - a[0]) * share, a[1] + (b[1] - a[1]) * share - onto, DESK + 0.0035 + STANDS * math.sin(tilt) + high * climb))
        self.steel.location, self.steel.rotation_euler = spot, (tilt, 0, 0.9 * (1 - share) + 0.15 * math.sin(share * 9) * (1 - share))
