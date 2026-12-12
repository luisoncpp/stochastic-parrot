"""Pre-chorus 1 into the chorus, 49.49-60.05. He walks out to the window over the city, leaps on "dark", and lands on the drop."""

import math

import stochastic
from mathutils import Vector

from . import city, flight, kit, landing
from .clock import lin, mix, moves, pulse, seg, spring
from .registry import shot
from .tempo import BEAT, DARK, DROP, HITS, STO, beat, pulses

PACE, STEPS = 0.55, 5.0                              # the model's metres a step, steps a second
STAND = flight.START
JUMP, UP = 52.42, beat(12)                           # off the floor, onto the sill
TAKEOFF = Vector((0.0, -0.34, 0.0))
OPEN = beat(8) - 0.06                                # the wings start; they are past the frame's edges as the drums roll


def walk(t):
    """(where he is on the floor, steps taken)."""
    steps = STEPS * (min(t, JUMP - 0.12) - 49.49)
    last = STEPS * (JUMP - 0.12 - 49.49)
    return TAKEOFF - Vector((0, PACE * stochastic.SCALE * (last - steps), 0)), steps


def hop(t):
    """His place in the jump from the floor to the ledge."""
    u = lin(t, JUMP, UP)
    spot = TAKEOFF.lerp(STAND, u)
    spot.z += 0.42 * 4 * u * (1 - u)
    return spot


def body(t):
    """His place and pose on the landing and on the ledge, up to the leap."""
    ground, steps = walk(t)
    going = 1 - seg(t, JUMP - 0.16, JUMP - 0.06)
    sway = math.sin(math.pi * steps) * going
    coil = 0.9 * seg(t, beat(9.6), beat(8.6)) * (1 - min(spring(t, OPEN - 0.04, 12), 1.0))
    spur = 0.85 * seg(t, DARK - 0.3, DARK - 0.08) * (1 - seg(t, DARK - 0.06, DARK + 0.06))
    sunk = 0.7 * seg(t, JUMP - 0.14, JUMP - 0.02) * (1 - seg(t, JUMP, JUMP + 0.08)) + 0.75 * seg(t, UP - 0.03, UP + 0.05) * (1 - seg(t, UP + 0.08, UP + 0.34))
    opened = spring(t, OPEN, 7.6)
    air = math.sin(math.pi * lin(t, JUMP, UP))
    return {"at": ground if t < JUMP else hop(t), "roll": 0.05 * sway, "stride": steps, "pace": PACE * (1 - seg(t, JUMP + 0.02, JUMP + 0.2)),
            "lean": flight.pose(t)["lean"], "crouch": max(coil, sunk, spur, 0.0), "fold": 1 - opened if opened <= 1 else -0.35 * (opened - 1),
            "posture": mix(0.0, 0.55, seg(t, 50.8, 52.3)) + 0.25 * seg(t, 52.7, 53.1) + 0.2 * seg(t, OPEN, OPEN + 0.4),
            "crest": 0.1 + 0.2 * seg(t, 52.4, 53.1) + 0.5 * seg(t, OPEN, OPEN + 0.25),
            "tail_lift": 0.2 * air + 0.1 * seg(t, OPEN, OPEN + 0.3) + flight.pose(t)["tail_lift"], "tail_sway": -0.16 * sway}


def flying(t):
    """His place and pose from the leap on."""
    return {"at": flight.place(t)} | flight.pose(t)


def head(t):
    """Where he looks: the city; over his left shoulder at us; the city; the street; and on the ground, us."""
    back = seg(t, beat(11.2), beat(10.4)) * (1 - seg(t, beat(9.2), beat(8.5)))
    stoop = seg(t, DARK + 0.4, DARK + 0.9) * (1 - seg(t, STO - 0.1, STO + 0.3))
    risen = seg(t, DROP + 0.5, DROP + 1.2)
    return {"head_yaw": 1.6 * back + 0.14 * math.sin((t - 49.5) * 1.5) * (1 - seg(t, 51.7, 52.2)) - 0.12 * risen,
            "head_pitch": 0.25 * seg(t, beat(9.6), beat(8.8)) * (1 - seg(t, OPEN, OPEN + 0.2)) - 0.02 * back - 0.5 * stoop
            + 0.3 * seg(t, DROP - 0.1, DROP) * (1 - 0.45 * risen),
            "eye": mix(0.55, 0.42, risen), "brow": 1.0, "breath": 0.5 + 0.5 * math.sin(t * 2.2)}


def _round(degrees, far, height):
    """A place round him on the ledge: degrees from straight behind, toward his left."""
    a = math.radians(degrees)
    return (STAND.x - far * math.sin(a), STAND.y - far * math.cos(a), height)


EYE = (((49.49, (0.3, -4.3, 0.36)), (51.1, (0.26, -2.75, 0.3)), (52.4, (0.0, -1.6, 0.36)), (beat(11), _round(34, 0.8, 0.48)),
        (beat(10), _round(32, 0.62, 0.47)), (beat(8.2), _round(0, 0.46, 0.37)), (DARK, (-0.12, -0.02, 0.56)), (DARK + 0.25, (-0.12, 0.42, 0.78)),
        (DARK + 0.45, (-0.05, 0.85, 1.0)), (DARK + 0.85, (0.1, 1.7, 1.3)), (56.5, (0.1, 2.2, 1.3))),)
LOOK = (((49.49, (0.0, 0.0, 0.62)), (52.4, (0.0, 0.3, 0.46)), (beat(11), (-0.08, 0.45, 0.6)), (beat(10), (-0.08, 0.47, 0.66)),
         (beat(8.2), (0.0, 0.5, 0.58)), (DARK, (0.0, 0.6, 0.7))),)
LENS = (((49.49, (24,)), (53.0, (24,))), ((53.0, (24,)), (54.4, (18,))), ((DARK, (18,)), (DARK + 0.8, (15,))))
# beside him in the dive, from his feet
BESIDE = (((DARK, (0.05, -1.0, 1.2)), (HITS[0], (0.18, -0.32, 1.05)), (HITS[3], (-0.18, -0.26, 0.92)), (STO + 0.1, (-0.4, -0.45, 0.65))),)


def awake(t):
    """How far the city's lights have come on: a block further on every beat."""
    beats = (t - beat(20)) / BEAT
    return 60 + 75 * (math.floor(beats) + seg(beats % 1, 0, 0.35)) + 1200 * lin(beats, 5, 10) ** 2


class Take:
    """The set and the lights, and everything that moves in it, from the door to the ground."""

    def __init__(self, s, blur):
        self.show = self._show_with(blur)
        self._s, self._city = s, city.City(s, ground=landing.GROUND)
        self._hall, self._neon = ([(lamp.data, lamp.data.energy) for lamp in lamps] for lamps in landing.build())
        self._outside = landing.Outside()
        self._face = kit.lamp("AREA", ((-1.5, -0.5, 0.75), STAND + Vector((0, 0, 0.36))), (0, "#9FB4FF", 0.5))
        self._follow = [kit.lamp("POINT", ((0, 0, 0), (0, 0, 0)), (0, code, 0.5)) for code in ("#FF6A9E", "#6E8CFF")]

    def _show_with(self, blur):
        def show(t):
            self._show(t)
        show.blur = blur
        return show

    def _show(self, t):
        hits = sum(pulse(t, hit, 9) for hit in HITS)
        self._city.show(t, awake=awake(t), pulse=pulses(t) * (1 - seg(t, 56.0, 56.3)))
        self._outside.show(flash=hits)
        for lamp, energy in self._hall:
            lamp.energy = energy * (1 - seg(t, 52.7, 55.0))
        for lamp, energy in self._neon:
            lamp.energy = energy * (1 + 0.8 * seg(t, OPEN, OPEN + 0.3))
        self._face.data.energy = 26 * seg(t, beat(11.4), beat(10.8))
        now = flying(t) if t > DARK else body(t)
        self._s.bird(t, base="upright", yaw=math.pi, **now, **head(t))
        for lamp, (x, y, z) in zip(self._follow, ((1.5, 0.4, 0.5), (-1.3, -0.6, 1.0))):
            lamp.location = now["at"] + Vector((x, y, z))
            lamp.data.energy = 130 * seg(t, DARK, DARK + 0.6)
        self._shoot(t, now["at"], hits)

    def _shoot(self, t, where, hits):
        """Behind him until he has gone over the ledge, then falling with him."""
        gone = seg(t, DARK + 0.45, HITS[0] + 0.1)
        eye = Vector(moves(t, *EYE)).lerp(where + Vector(moves(t, *BESIDE)), gone)
        aim = Vector(moves(t, *LOOK)).lerp(where + Vector((0, 0.16, 0.12)), seg(t, DARK - 0.1, DARK + 0.3))
        self._s.cam(eye, aim + Vector((0, 0.12, -0.9)) * gone, moves(t, *LENS)[0], focus=(0, where.y, where.z + 0.2),
                    fstop=mix(mix(2.8, 4.0, seg(t, 53, 54.5)), 6.0, gone), roll=0.3 * gone, shake=0.004 * pulse(t, OPEN + 0.16) + 0.01 * gone + 0.04 * hits, t=t)


@shot("C3", 49.49, 52.86)
def c3(s):
    return Take(s, [(49.49, 52.86, 8)]).show


@shot("C4", 52.86, 55.19)
def c4(s):
    return Take(s, [(54.4, 54.9, 16), (54.9, 55.19, 8)]).show


@shot("C5", 55.19, 57.3)
def c5(s):
    s.camera.data.clip_start = 0.1
    return Take(s, [(55.19, 57.3, 14)]).show


HERO = flight.SPOT + Vector((0.2, 0.8, 0.11))       # the lens he comes down at
OUT = tuple(DROP + k * BEAT for k in (1, 2, 3, 4))    # a quarter of the tower goes dark on each


def _ground_light():
    """Cold from the front, neon from both sides behind."""
    face = flight.SPOT + Vector((0, 0, 0.3))
    kit.lamp("AREA", (face + Vector((-0.8, 1.9, 0.6)), face), (60, "#B4C2FF", 0.5))
    kit.lamp("AREA", (face + Vector((2.0, -1.2, 0.9)), face), (70, "#FF6A9E", 0.6))
    kit.lamp("AREA", (face + Vector((-2.0, -1.4, 1.1)), face), (80, "#6E8CFF", 0.6))


@shot("C6", 57.3, 60.05)
def c6(s):
    town, outside = city.City(s, ground=landing.GROUND), landing.Outside()
    landing.build()
    s.camera.data.clip_start = 0.1
    _ground_light()
    wake = [kit.lamp("POINT", ((0, 0, 0), (0, 0, 0)), (0, "#8FA6FF", 0.4))]

    def show(t):
        for lamp in wake:
            lamp.location = flight.place(t) + Vector((-0.3, 1.1, -0.4))
            lamp.data.energy = 170 * (1 - seg(t, DROP - 0.1, DROP + 0.1))
        town.show(t, pulse=pulses(t) * seg(t, DROP, DROP + 0.1))
        outside.show(dark=sum(seg(t, at, at + 0.16) for at in OUT) / len(OUT), flash=0.5 * pulse(t, DROP, 6))
        now = flying(t)
        s.bird(t, base="upright", yaw=math.pi, **now, **head(t))
        down, late = seg(t, STO + 0.1, DROP + 0.05), seg(t, DROP, 60.05)
        aim = (now["at"] + Vector((0, 0, 0.3))).lerp(flight.SPOT + Vector((-0.02, 0, 0.47)), down)
        s.cam(HERO + Vector((-0.1 * late, 0.12 * pulse(t, DROP, 5) - 0.06 * late, 0)), aim, 18 * 4.2 ** (1 - seg(t, STO - 0.1, DROP - 0.04)), focus=now["at"] + Vector((0, 0.1, 0.25)), fstop=6.0,
              shake=0.03 * pulse(t, DROP, 8), t=t)
    show.blur = [(57.3, 58.1, 16)]
    return show
