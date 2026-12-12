"""F1's yawn: head back, eyes squeezed shut behind the glasses, chest up, a hand at the mouth, the other arm stretching."""

import math

from mathutils import Euler, Matrix, Vector

from . import finish, human, kit
from .build import Build
from .clock import mix, seg

KNUCKLES = (0.0, -0.085, 0.022)            # the back of a hand, in its own space
WIDE, TALL = 0.053, 0.0455                 # half a lens
HIPS = Vector((0, 0, 0.86))                # in the body's own space: he leans about them
LEAN = -0.11
REST = 1.275                               # a typing wrist's height, in the body's own space: the fingers are on the keys
SIDES = (-1, 1)


def _outline(share):
    spots = []
    for k in range(32):
        c, s = math.cos(math.tau * k / 32), math.sin(math.tau * k / 32)
        spots.append((share * WIDE * math.copysign(abs(c) ** 0.4, c), -0.0115 + 0.0045 * share ** 2,
                      -TALL + share * TALL * math.copysign(abs(s) ** 0.4, s)))
    return spots


def _lids(person):
    """Two eyelids over the lenses, hung from the lenses' top edges: scale z opens and shuts them."""
    flesh, line, made = finish.skin(person.style.skin), kit.mat("#1C1210", rough=0.7), []
    for side in SIDES:
        shape = Build().shut([_outline(s) for s in (1.0, 0.75, 0.45, 0.15, 0.02)], (flesh, True))
        crease = [(side * x, -0.0125, z - TALL) for x, z in ((0.032, 0.024), (0.006, 0.008), (-0.028, 0.0), (0.006, -0.008), (0.032, -0.02))]
        shape.tube(crease, 0.0056, line, round=True)
        x, y, z = human.lens_spot(side)
        lid = shape.obj("lid", (x, y, z + TALL))
        lid.parent = person.neck
        made.append(lid)
    return made


def mouth(person):
    """Where the lips are in the world, with the head turned as it is."""
    neck = Matrix.Translation((0, -0.006, human.NECK)) @ Euler(person.neck.rotation_euler, "ZXY").to_matrix().to_4x4()
    return person.place() @ neck @ Vector(human.mouth_spot())


class Yawn:
    def __init__(self, person, seat, times):
        """seat: (the floor under him, yaw). times: when the head goes back, when the hand is there. The mouth stays open."""
        self._person, self._seat, self._times, self._lids = person, seat, times, _lids(person)
        person.put(*seat)
        self._hips = person.place() @ HIPS
        self._wrists = [person.place() @ Vector((s * 0.15, -0.46, REST)) for s in SIDES]
        self._turn = person.place().to_3x3().normalized()

    def show(self, t):
        person, (start, wide) = self._person, self._times
        back, up = seg(t, start, start + 0.6), seg(t, start + 0.1, wide)
        shut = seg(t, start + 0.22, start + 0.42)
        self._lean(back)
        person.look(-0.1 - 0.06 * up + 0.02 * math.sin(t * 1.7), 0.16 - 0.5 * back, 0.05 * back)
        person.mood(0.1 - 0.35 * shut + 0.2 * back, -0.2).speak(1.5 * back).glance(0, -0.5 * (1 - back))
        for lid in self._lids:
            lid.scale = (1, 1, max(shut, 0.01))
        self._cover(up)
        self._stretch(up)

    def _lean(self, back):
        """He leans back about his hips, and his chest and shoulders rise as he breathes in."""
        self._person.put(*self._seat, LEAN * back)
        self._person.root.location += self._hips - self._person.place() @ HIPS + Vector((0, 0, 0.011 * back))

    def _cover(self, up):
        """The back of the right hand comes off the desk and up to the mouth, low enough to see it gape."""
        person, turn = self._person, self._turn
        if up <= 0:
            person.reach(0, self._wrists[0], way=turn @ Vector((0.35, -1, -0.06)), palm=(0, 0, -1), pole=turn @ Vector((-0.55, 0.35, -1)))
            return
        way = turn @ Vector(mix((0.35, -1.0, -0.06), (0.95, -0.12, 0.3), up))
        palm = turn @ Vector(mix((0, 0, -1), (0.12, -1.0, 0.05), up))
        off = Vector((0, -0.24 * math.sin(math.pi * up), 0.0))  # it goes round, not through the chin
        resting = self._wrists[0] + turn @ Vector((0.03, -0.1, 0.02))
        target = resting.lerp(mouth(person) + turn @ Vector((0, -0.024, -0.05)), up) + turn @ off
        person.bring(0, target, KNUCKLES, way=way, palm=palm, pole=turn @ Vector(mix((-0.55, 0.35, -1.0), (-0.7, -0.1, -0.9), up)))

    def _stretch(self, up):
        """The left arm goes out and up to the side, its fist shut."""
        person, turn, share = self._person, self._turn, up ** 1.3
        high = person.place() @ Vector((0.54, -0.2, 1.36))
        spot = self._wrists[1].lerp(high, share) + turn @ Vector((0.08, -0.06, 0.05)) * math.sin(math.pi * share)
        way = turn @ Vector(mix((-0.35, -1.0, -0.06), (0.55, -0.25, 0.8), share))
        palm = turn @ Vector(mix((0, 0, -1), (-0.6, -0.75, 0.2), share))
        pole = turn @ Vector(mix((0.55, 0.35, -1.0), (0.25, 0.1, -1.0), share))
        person.reach(1, spot, way=way, palm=palm, pole=pole, hand="relaxed" if share < 0.35 else "fist")
