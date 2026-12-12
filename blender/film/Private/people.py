"""A person on the stage: seats the pieces of `human`, turns the head, acts with the face, reaches with the hands."""


from mathutils import Euler, Matrix, Vector

from . import human, kit
from .build import Build

SKIN = [look.skin for look in human.LOOKS]
SIDES = (-1, 1)  # its right, its left
DOWN = Vector((0, 0, -1))


class Person:
    def __init__(self, look=0, stance="stand", loose=False):
        """look: index of the panel, "chief" or "general". stance: stand, sit or kneel. loose: the glasses can come off."""
        self.style = human.find(look)
        self.root = kit.add(None)
        self.root.scale = [self.style.height] * 3
        self.drop = human.DROP[stance]
        self.body = self._part(human.body(self.style, stance))
        self.neck = self._part((human.bare_head if loose else human.head)(self.style), (0, -0.006, human.NECK))
        self.glasses = self._part(human.glasses(self.style), (0, 0, 0), self.neck) if loose else self.neck
        self.eyes = self._part(human.pupils(), (0, 0, 0), self.glasses)
        self.brows = [self._part(human.brow(self.style, side), human.brow_spot(side), self.neck) for side in SIDES]
        self.lips = self._part(human.lips(self.style), human.mouth_spot(), self.neck)
        self.mouth = self._part(human.gape(), human.mouth_spot(), self.neck)
        self.arms = [self._part(human.upper(self.style)) for _ in SIDES]
        self.fores = [self._part(human.fore(self.style)) for _ in SIDES]
        self.hands = [self._part(human.hand(self.style, side, "relaxed")) for side in SIDES]
        for thing in (*self.arms, *self.fores, *self.hands):
            thing.rotation_mode = "QUATERNION"
        self.neck.rotation_mode = "ZXY"
        self.speak(0).mood(0).arm(0, 0.2).arm(1, 0.2)

    def _part(self, mesh, at=(0, 0, 0), parent=None):
        thing = kit.add(mesh, at)
        thing.parent = parent or self.root
        return thing

    def put(self, at, yaw=0.0, lean=0.0):
        """at: the floor under them. lean: radians forward."""
        self.root.location = (at[0], at[1], at[2] - self.drop * self.style.height)
        self.root.rotation_euler = (lean, 0, yaw)
        return self

    def look(self, yaw=0.0, pitch=0.0, tilt=0.0):
        """pitch positive looks down."""
        self.neck.rotation_euler = (pitch, tilt, yaw)
        return self

    def glance(self, x=0.0, z=0.0):
        """Moves the pupils, -1 to 1 each way."""
        self.eyes.location = (x * 0.026, 0, z * 0.02)
        return self

    def mood(self, brow=0.0, smile=0.0):
        """brow: -1 a frown, 0 unimpressed, 1 raised. smile: -1 to 1."""
        for side, thing in zip(SIDES, self.brows):
            thing.location = human.brow_spot(side, 0.014 * brow)
            thing.rotation_euler = (0, side * (0.1 + 0.22 * max(-brow, 0)), 0)
        self.lips.scale = (1, 1, -smile if abs(smile) > 0.05 else 0.05)
        return self

    def speak(self, amount):
        """0 shuts the mouth."""
        self.mouth.hide_render, self.lips.hide_render = amount < 0.06, amount >= 0.06
        self.mouth.scale = (1 - 0.15 * amount, 1, max(0.15 + 1.1 * amount, 0.01))
        return self

    def inside(self, spot):
        """A world point in the body's own space."""
        return self._turn().transposed() @ (Vector(spot) - self.root.location) / self.style.height

    def _turn(self):
        return self.root.rotation_euler.to_matrix()

    def place(self):
        """From the body's own space to the world."""
        return Matrix.Translation(self.root.location) @ (self._turn() * self.style.height).to_4x4()

    def bring(self, side, target, spot, **how):
        """Puts a point of a hand (in the hand's own space, its thumb's side mirrored) on a world point. how: as reach()."""
        way, palm = Vector(how["way"]).normalized(), Vector(how["palm"])
        mine = Vector((-SIDES[side] * spot[0], spot[1], spot[2]))
        origin = Vector(target) - human.aim(way, palm) @ mine * self.style.height
        return self.reach(side, origin - way * 0.018 * self.style.height, **how)

    def reach(self, side, wrist, **how):
        """Puts a wrist on a world point. how: way (fingers point), palm (faces), pole (elbow), world-space; hand (its shape)."""
        turn = self._turn().transposed()
        local = {name: turn @ Vector(how[name]) for name in ("way", "palm", "pole") if name in how}
        return self.bend(side, self.inside(wrist), local | {"hand": how.get("hand", "relaxed")})

    def bend(self, side, target, how):
        """Like reach(), in the body's own space. how: way, palm, pole, hand."""
        start = human.shoulder(self.style, SIDES[side])
        pole = how.get("pole", Vector((SIDES[side] * 0.55, 0.35, -1.0)))
        elbow, wrist = human.solve(start, Vector(target), pole)
        way = how.get("way", wrist - elbow).normalized()
        hand = self.hands[side]
        for thing, at, turn in ((self.arms[side], start, human.hang(elbow - start)), (self.fores[side], elbow, human.hang(wrist - elbow)),
                                (hand, wrist + way * 0.018, human.aim(way, how.get("palm", DOWN if abs(way.z) < 0.95 else Vector((0, 1, 0)))))):
            thing.location, thing.rotation_quaternion = at, turn
        hand.data = human.hand(self.style, SIDES[side], how.get("hand", "relaxed"))
        return self

    def arm(self, side, lift, spread=0.0):
        """A loose gesture. side: 0 its right (-X), 1 its left. lift: radians forward and up."""
        swing = Euler((-lift, spread if side == 0 else -spread, 0)).to_matrix()
        wrist = human.shoulder(self.style, SIDES[side]) + swing @ Vector((0, -0.2, -0.44))
        pole = swing @ Vector((SIDES[side] * 0.3, 0.7, -0.6))
        return self.bend(side, wrist, {"pole": pole, "hand": "relaxed"})

    def hold(self, thing, side=0):
        """Parents a flat prop, built round the origin, to a hand: it lies under the thumb, against the palm."""
        thing.parent, thing.location = self.hands[side], (-SIDES[side] * 0.1, -0.1, 0.02)
        thing.rotation_euler = (0, 0, 0)
        return thing

    def show(self, shown):
        for thing in (self.body, self.neck, self.eyes, *self.brows, *self.arms, *self.fores, *self.hands):
            thing.hide_render = not shown
        self.lips.hide_render = not shown or not self.mouth.hide_render
        self.mouth.hide_render = self.mouth.hide_render or not shown


def rest(style, stance):
    """Where the elbows and wrists of someone who sits (hands on the desk) or kneels (hands on the thighs) are."""
    pose = {}
    for side in SIDES:
        start = human.shoulder(style, side)
        spot = Vector((side * 0.15, -0.46, 1.215)) if stance == "sit" else Vector((side * 0.2, -0.16, 1.0))
        elbow, wrist = human.solve(start, spot, Vector((side * 0.8, 0.4, -0.7)))
        pose[side] = (elbow, wrist, Vector((-side * 0.35, -1.0, -0.06)))
    return pose


def crowd(spots, look, stance="kneel"):
    """Many linked copies. spots: (x, y, floor, yaw). look: panel index. Returns (root, head) pairs."""
    style = human.find(look)
    body, head, made = human.statue(style, stance, rest(style, stance)), human.head(style), []
    for x, y, z, yaw in spots:
        root = kit.add(body, (x, y, z - human.DROP[stance] * style.height))
        root.rotation_mode, root.rotation_euler, root.scale = "ZXY", (0, 0, yaw), [style.height] * 3
        top = kit.add(head, (0, -0.006, human.NECK))
        top.name, top.parent, top.rotation_mode = "crowd_head", root, "ZXY"
        for mesh, at in ((human.pupils(), (0, 0, 0)), (human.lips(style), human.mouth_spot()), *((human.brow(style, s), human.brow_spot(s)) for s in SIDES)):
            kit.add(mesh, at).parent = top
        made.append((root, top))
    return made


def clipboard():
    paper, board, tick = kit.mat("#FFF5E2", rough=0.85), kit.wood("#6B4A2C"), kit.mat("#33261C")
    shape = Build().box((0, 0, 0), (0.24, 0.32, 0.008), board).box((0, -0.01, 0.0055), (0.21, 0.27, 0.003), paper)
    shape.box((0, 0.145, 0.01), (0.1, 0.035, 0.014), kit.mat("#9A9A9A", metal=1.0, rough=0.3))
    for i in range(4):
        for (x, y), size in (((0, 0.011), (0.026, 0.003)), ((0, -0.011), (0.026, 0.003)), ((0.0115, 0), (0.003, 0.02)), ((-0.0115, 0), (0.003, 0.02))):
            shape.box((-0.07 + x, 0.085 - i * 0.06 + y, 0.0074), (*size, 0.0008), tick)
        shape.box((0.025, 0.085 - i * 0.06, 0.0074), (0.1, 0.006, 0.0008), kit.mat("#B8A890"))
    return shape.obj("clipboard")


def tick_mark(scale=1.0):
    ink = kit.mat("#B5302A", rough=0.4)
    path = [(-0.02, 0.005, 0), (-0.004, -0.016, 0), (0.03, 0.03, 0)]
    thing = Build().tube(path, [0.002, 0.0026, 0.001], ink).obj("tick")
    thing.scale = [scale] * 3
    return thing
