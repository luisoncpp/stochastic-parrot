"""What hands do with things: hold a sheet by its edge, write with a pen, clap. Every touch is a point of the hand on a point of the thing."""

import math

from mathutils import Matrix, Vector

from . import finish, kit, people, pictures, props
from .build import Build

# in a hand's own space, thumb toward +X: between fingers and thumb, the palm, a fingertip
EDGE, PALM, TIP = (0.0, -0.05, -0.0195), (0.0, -0.05, -0.0185), (0.0, -0.16, -0.012)
PINCH = Vector((0.027, -0.089, -0.042))           # where thumb and index meet in "pinch"
NIB = Vector((0.0, -0.62, -0.785))                # the way a pen points there
NEWS, PROOF, FORM, COVER = (0.76, 0.56), (0.36, 0.468), (0.21, 0.27), (0.17, 0.238)


class Thing:
    """Something flat a person holds. Its own space: x right and y up as its front is read, z out of the front."""

    def __init__(self, thing, person):
        self.thing, self.person, self.at = thing, person, Matrix.Identity(4)
        thing.parent, thing.rotation_mode = person.root, "QUATERNION"

    def put(self, spot, across, up):
        """spot: its middle. across, up: which way its x and y go, in the world."""
        x = Vector(across).normalized()
        y = (Vector(up) - x * x.dot(Vector(up))).normalized()
        z = x.cross(y)
        self.at = Matrix.Translation(spot) @ Matrix((x, y, z)).transposed().to_4x4()
        local = self.person.place().inverted() @ self.at
        self.thing.location, self.thing.rotation_quaternion = local.to_translation(), local.to_quaternion()
        self.thing.scale = local.to_scale()
        return self

    def spot(self, x, y, z=0.0):
        return self.at @ Vector((x, y, z))

    def way(self, x, y, z=0.0):
        return self.at.to_3x3() @ Vector((x, y, z))


def grasp(thing, side, edge, **how):
    """A hand takes a thing by its edge, fingers behind, thumb in front. edge: ((x, y), the way the fingers go over it, (x, y)).

    how: pole; front: True when the thumb goes on the thing's front; hand; thick and z: how thick the thing is there, how far off its middle plane.
    """
    (x, y), way = edge
    toward = thing.way(0, 0, 1 if how.get("front", True) else -1)
    extra = {"pole": how["pole"]} if "pole" in how else {}
    grip = (EDGE[0], EDGE[1], EDGE[2] - how.get("thick", 0.0) / 2)
    thing.person.bring(side, thing.spot(x, y, how.get("z", 0.0)), grip, way=thing.way(*way), palm=toward, hand=how.get("hand", "hold"), **extra)


def newspaper(edition):
    """An open broadsheet, creased down the middle, bowed a little."""
    wide, tall = NEWS
    shape, paper = Build(), pictures.printed(f"paper{edition}", NEWS)
    columns = [wide * (k / 24 - 0.5) for k in range(25)]

    def depth(x, y):
        u = abs(x) / (wide / 2)
        return -0.035 * u + (0.022 + 0.006 * math.sin(9 * x + 4 * y)) * math.sin(math.pi * u)
    rows = [[(x, tall * (j / 10 - 0.5), depth(x, tall * (j / 10 - 0.5))) for x in columns] for j in range(11)]
    return shape.sheet(rows, (paper, True)).obj("paper")


def page(bow=0.012):
    """The proof, one sheet. bow: how far its middle stands out."""
    wide, tall = PROOF
    rows = [[(wide * (k / 12 - 0.5), tall * (j / 12 - 0.5), bow * math.sin(math.pi * k / 12) * (0.4 + 0.6 * j / 12)) for k in range(13)] for j in range(13)]
    return Build().sheet(rows, (pictures.printed("proof", PROOF), True)).obj("page")


def book():
    """A closed book, its cover on the front."""
    (wide, tall), thick = COVER, 0.024
    cloth, leaves = finish.cloth("#7A2F2A", 500.0), kit.mat("#EBDFC4", rough=0.9)
    shape = Build().box((0.002, 0, 0), (wide - 0.008, tall - 0.01, thick - 0.005), leaves)
    for z in (-thick / 2, thick / 2):
        shape.box((0, 0, z * 0.92), (wide, tall, 0.0028), cloth)
    shape.tube([(-wide / 2 + 0.003, y, 0) for y in (-tall / 2, tall / 2)], thick * 0.49, cloth)
    face = thick * 0.46 + 0.00155
    cover = pictures.printed("cover", COVER)
    corners = [(x * wide / 2, y * tall / 2, face) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return shape.poly(corners, cover).obj("book")


def clipboard():
    """The panel's form on a board with a steel clip, the proof's pages behind it held by a paperclip."""
    board, steel = kit.wood("#6B4A2C"), kit.mat("#9A9A9A", metal=1.0, rough=0.3)
    (wide, tall), face = FORM, 0.0046
    shape = Build().box((0, 0.012, 0), (0.235, 0.32, 0.008), board)
    shape.poly([(x * wide / 2, y * tall / 2, face) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], pictures.printed("form", FORM))
    for k, code in enumerate(("#E9DFC8", "#F4ECDA")):
        shape.box((0.004 + 0.002 * k, -0.004 - 0.001 * k, face - 0.0004 * (k + 1)), (wide, tall, 0.0005), kit.mat(code, rough=0.9))
    shape.box((0, 0.145, 0.009), (0.1, 0.032, 0.01), steel)
    whole = shape.tube([(-0.035, 0.162, 0.01), (0.035, 0.162, 0.01)], 0.008, steel, round=True).obj("clipboard")
    clip = props.paperclip(0.045)
    clip.parent, clip.location, clip.rotation_euler = whole, (0.078, 0.118, face + 0.0012), (0, 0, 0)
    return whole


def form_box(row):
    """Where a tick box of the form is, in the clipboard's own space. row 0 is the first."""
    scale = FORM[0] / 840
    return ((54 + 28) * scale - FORM[0] / 2, FORM[1] / 2 - (218 + 59 + 120 * row) * scale, 0.0048)


class Pen:
    """A pen between a person's thumb and index. write() puts its nib on a point."""

    def __init__(self, person, side):
        self.person, self.side = person, side
        flip = -people.SIDES[side]
        grip = Vector((flip * PINCH.x, PINCH.y, PINCH.z))
        self.nib = PINCH + NIB * 0.05
        ink, steel = kit.mat("#22304A", rough=0.2), kit.mat("#C8CCD4", metal=1.0, rough=0.25)
        shape = Build().tube([grip - NIB * 0.1, grip + NIB * 0.034], 0.0052, ink, round=True)
        shape.tube([grip + NIB * 0.034, grip + NIB * 0.05], [0.0046, 0.0008], steel)
        self.thing = shape.tube([grip - NIB * 0.104, grip - NIB * 0.06], 0.0058, steel).obj("pen")
        self.thing.parent = person.hands[side]

    def write(self, target, **how):
        """how: way, palm, pole, as Person.reach()."""
        self.person.bring(self.side, target, self.nib, **how, hand="pinch")


def tick(scale, count=14):
    """The pieces of a tick, flat on paper, in the order a pen makes them. Returns (pieces, where the pen is at a share)."""
    ink, knots = kit.mat("#A8281F", rough=0.6), ((-0.011, 0.004), (-0.003, -0.009), (0.017, 0.02))
    lengths = [math.dist(a, b) for a, b in zip(knots, knots[1:])]

    def at(share):
        rest = share * sum(lengths)
        for a, b, long in zip(knots, knots[1:], lengths):
            if rest <= long:
                return Vector((a[0] + (b[0] - a[0]) * rest / long, a[1] + (b[1] - a[1]) * rest / long, 0)) * scale
            rest -= long
        return Vector((*knots[-1], 0)) * scale
    pieces = []
    for k in range(count):
        a, b = at(k / count), at(min((k + 1.15) / count, 1.0))
        side = (b - a).normalized().cross(Vector((0, 0, 1))) * 0.0013 * scale
        pieces.append(Build().poly([a - side, b - side, b + side, a + side], ink).obj("tick"))
    return pieces, at


def clap(person, middle, gap):
    """Both hands in front of a chest, palms facing, `gap` metres apart. middle: a world point between them."""
    turn = person.place().to_3x3().normalized()
    right, up, ahead = turn @ Vector((-1, 0, 0)), turn @ Vector((0, 0, 1)), turn @ Vector((0, -1, 0))
    for side, out in ((0, right), (1, -right)):
        person.bring(side, Vector(middle) + out * (gap / 2), PALM, way=ahead * 0.75 + up * 0.66 + out * 0.35 * min(gap * 3, 1), palm=-out,
                     pole=out * 0.6 - up - ahead * 0.2, hand="clap")


def clapping(t, beat, seed=0.0):
    """The gap between palms over time: one slow, polite clap a `beat`."""
    phase = ((t / beat + seed) % 1.0)
    return 0.002 + 0.13 * (0.5 - 0.5 * math.cos(2 * math.pi * phase)) ** 0.8
