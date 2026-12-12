"""Build-up: "Good little human, now prove it again". His own form comes back to the Chief through the bars, with one box still empty."""

import math

import stochastic
from mathutils import Matrix, Quaternion, Vector

from . import clawing, holding, j12, kit, people, pictures
from .arena import plan
from .build import Build
from .clock import mix, pulse, seg
from .registry import shot
from .tempo5 import BACK_IN, HUMAN, J1, J2, NOW_PROVE, SILENT

AT = 61.875                                       # where round the cage the board comes in, degrees
FEET, YAW = 1.48, math.radians(AT - 90)           # how far from the cage's axis he stands; he faces that axis
STAND, LEAN = (0.08, -2.7), 0.17                 # the Chief
REST, PUSH = (1.17, 0.2305), 0.1                                     # where its middle ends: it lies on the cage's ring at the lintel; how far it is pushed
TAKE = (185.0, 185.75)                            # the Chief turns it round to himself
SLIDE = (0.34, 0.3)                               # how far in and how long he draws it along itself before it may turn: its far end clears the ring
GRIP, CLAW = (0.085, -0.146), (0.1, 0.15)       # on the board: the hand's place, the claw's
SHEET = (0.21, 0.297)
ON_PALM = Vector((0.2, -0.33, 1.05))              # the page's middle, in his own space: forearm level, forward, at his left
EMPTY = 4                                         # the row nobody has ticked
NEAR, FAR, HIGH = 0.72, 1.06, 0.17                # the lens from the cage's axis, at the end and before; its height


def still(t):
    """The shot's time, which stands still between the last word and "now". Only his breath doesn't follow it."""
    return min(t, SILENT) if t < NOW_PROVE else t


def _radial(share, z=0.0):
    a = math.radians(AT)
    return Vector((plan.PIT[0][0] + share * math.cos(a), plan.PIT[0][1] + share * math.sin(a), z))


def board_at(t):
    """(middle, turn) of the board."""
    out = (_radial(1) - _radial(0)).normalized()
    first = Matrix((Vector((0, 0, -1)), out, Vector((0, 0, -1)).cross(out))).transposed().to_quaternion()
    up = Vector((0, 0.45, 0.893))
    last = Matrix((Vector((1, 0, 0)), up, Vector((1, 0, 0)).cross(up))).transposed().to_quaternion()
    pushed = seg(t, J1 - 0.35, HUMAN)
    drawn = seg(t, TAKE[0], TAKE[0] + SLIDE[1])                                # straight in along itself, over the ring, until its far end is clear
    share, turned = seg(t, TAKE[0] + SLIDE[1], TAKE[1]), seg(t, TAKE[0] + SLIDE[1] + 0.05, TAKE[1] + 0.15)
    clear = _radial(REST[0] - SLIDE[0], REST[1] + 0.03)
    spot = _radial(REST[0] + PUSH * (1 - pushed), REST[1]).lerp(clear, drawn).lerp(Vector((0.38, -2.36, -0.13)), share)
    return spot, Quaternion(first).slerp(last, turned)


class Form:
    """The panel's form on its board: every box ticked but one."""

    def __init__(self, chief):
        self.board = holding.clipboard()
        self.thing = holding.Thing(self.board, chief)
        for row in range(5):
            x, y, z = holding.form_box(row)
            for piece in holding.tick(1.0)[0] if row != EMPTY else ():
                piece.parent, piece.location = self.board, (x, y, z + 0.0002)

    def show(self, t):
        spot, turn = board_at(t)
        self.thing.put(spot, turn @ Vector((1, 0, 0)), turn @ Vector((0, 1, 0)))


def _page(chief):
    """The one paper he has left."""
    wide, tall = SHEET
    rows = [[(wide * (k / 8 - 0.5), tall * (j / 8 - 0.5), 0.012 * math.sin(math.pi * k / 8)) for k in range(9)] for j in range(9)]
    return holding.Thing(Build().sheet(rows, (pictures.printed("proof", SHEET), True)).obj("page"), chief)


def _hands(chief, things, t):
    """things: (form, page). The page lies on his open left palm at the waist, tilted up to him. The board: fingers up its face while it is up at the bars."""
    form, page = things
    place = chief.place()
    turn = place.to_3x3().normalized()
    page.put(place @ ON_PALM, turn @ Vector((-1, 0, 0)), turn @ Vector((0, -0.85, 0.5)))
    chief.bring(1, page.spot(-0.03, -0.06, -0.002), holding.PALM, way=page.way(0.3, 1.0), palm=page.way(0, 0, 1), hand="relaxed", pole=turn @ Vector((0.6, 0.4, -0.7)))
    up = 1 - seg(t, TAKE[0] + SLIDE[1], TAKE[1])                    # while the board is up at the bars: fingers up its face, on our side, the thumb behind
    holding.grasp(form.thing, 0, (GRIP, (mix(-0.15, -0.5, up), mix(1.0, 0.85, up))), thick=0.008, front=up < 0.5, pole=turn @ Vector((-0.8, 0.1, -0.8)))


def _chief(chief, t, frozen):
    breath = 0.004 * math.sin(2 * math.pi * t / 2.9)
    reads = seg(frozen, TAKE[0] + 0.1, TAKE[1])
    chief.put((*STAND, plan.PIT[0][2]), math.pi, lean=LEAN + breath)
    chief.look(mix(-0.5, -0.28, reads), mix(-0.28, 0.2, reads)).glance(-0.15 * (1 - reads), mix(0.3, -0.5, reads)).mood(mix(0.6, -0.6, reads), -0.5).speak(0)


def _bird(s, t):
    """He holds the board by its clip until the Chief has it, and then draws the foot in."""
    place = (tuple(_radial(FEET)), YAW)
    out = seg(t, NOW_PROVE + 0.25, TAKE[0] - 0.05)
    spot, turn = board_at(min(t, TAKE[0] - 0.05))
    claw = spot + turn @ Vector((*CLAW, 0))
    tilt = seg(t, NOW_PROVE - 0.04, NOW_PROVE + 0.42)
    pose = vars(stochastic.POSES["writing"]) | {
        "posture": 0.3, "brow": 1.0, "crest": 0.35 + 0.25 * tilt, "eye": 0.7, "dark": 1.0, "grip": mix(clawing.SHUT, clawing.OPEN, seg(t, NOW_PROVE + 0.2, NOW_PROVE + 0.35)),
        "foot_tip": 0.4, "grin": 0.5, "head_pitch": 0.22, "head_tilt": 0.5 * tilt, "head_yaw": 0.1, "raise_foot": 1 - seg(t, TAKE[0], TAKE[0] + 0.5), "wear": (), "breath": 0.5}
    s.bird(t, at=place[0], yaw=YAW, **clawing.toward(claw, (*place, out), pose))


def lens(out, t):
    """(eye, what it looks at, millimetres). It rests until the voice is back, then comes in over his shoulder."""
    x = seg(t, BACK_IN - 0.25, J2 + 0.25) / seg(J2, BACK_IN - 0.25, J2 + 0.25)
    return j12.along(out, mix(FAR, NEAR, x), mix(HIGH, HIGH + 0.07, x)), Vector(mix((0.2, -1.95, 0.02), (0.22, -2.1, -0.03), x)), mix(35, 38, x)


def lamps():
    """What lights the cage in J1 and while the lens leaves it."""
    made = (((1.2, -3.9, 2.3), (0.15, -2.4, 0.0), 60, "#FFD9A8", 0.8), ((1.6, -0.9, 1.3), tuple(_radial(FEET, 0.2)), 45, "#7F9CFF", 0.5),
            ((-0.2, -1.3, 1.3), (0.05, -2.6, -0.1), 22, "#FFCE94", 0.4), ((0.2, -2.9, 1.2), tuple(_radial(FEET, 0.25)), 12, "#FFCE94", 0.3))
    return [kit.lamp("AREA", (spot, target), (watts, code, size)) for spot, target, watts, code, size in made]


@shot("J1", J1, J2)
def j1(s):
    here = j12.stage(s, crowd=False)
    out = j12.way_out(here.cage)
    chief = people.Person("chief")
    form, page = Form(chief), _page(chief)
    lamps()
    here.cage.mirror()
    s.camera.data.clip_start = 0.01

    def show(t):
        frozen = still(t)
        _chief(chief, t, frozen)
        form.show(frozen)
        _hands(chief, (form, page), frozen)
        _bird(s, frozen)
        eye, aim, wide = lens(out, t)
        s.cam(eye, aim, wide, focus=_radial(1.3, 0.2).lerp(form.thing.spot(0, 0), seg(t, *TAKE)), fstop=4.0, shake=0.003 * pulse(t, HUMAN, 14) * (t < SILENT), t=t)
    return show
