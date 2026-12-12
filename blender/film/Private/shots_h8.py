"""Chorus 2: "Just a parrot in the dark, now I'm running everything!". He shuts his eyes and the city goes with them. Then he looks at us."""

import math

from mathutils import Vector

from . import city, kit, landing, screens, swarm
from .build import Build
from .clock import mix, pulse, seg
from .registry import shot
from .tempo4 import END, EVERYTHING, JUST, NOW, OUT, throb

PERCH = Vector((0.0, landing.APEX[1], landing.APEX[2] + 0.11))
FACES = (1.95, 1.72)                          # his body's yaw before and after: 0 would face us
TURN = (OUT + 0.2, 158.98)                    # he turns his head, in the dark
SHUT, OPENED = (OUT - 0.1, OUT), (NOW - 0.02, NOW + 0.1)
EYE, AIM = PERCH + Vector((0.12, -1.42, 0.44)), PERCH + Vector((0.145, 0.0, 0.415))
ROOFS = ((12, 324), (39, 351), (90, 402), (39, 507), (-39, 507), (90, 636))       # low x and y of the towers that carry a billboard
HOVER = 131.5                                 # the time, on G4's clock, at which the city's drones hang where they hang here


def lit(t):
    """Whether the city has its light: its switch is his eyelid, and then the word."""
    return 0.0 if OUT - 0.02 <= t < EVERYTHING else 1.0


def lid(t):
    return 0.55 * (1 - seg(t, *SHUT)) + 0.75 * seg(t, *OPENED)


def _finial():
    ball = kit.brass()
    Build().ball((0, 0, 0), (0.11, 0.11, 0.11), ball).rod(((0, 0, -0.5), (0, 0, 0)), 0.03, ball).tube([(0, 0, 0.085), (0, 0, 0.1095)], 0.085, ball).obj("finial", PERCH - Vector((0, 0, 0.11)))


def _boards(fronts):
    """A billboard on legs on each of the roofs."""
    steel, made = kit.mat("#14121C", rough=0.5), []
    for k, (x, y) in enumerate(ROOFS):
        wide, high = next((f[2], f[3]) for f in fronts if abs(f[0] - x) < 1 and abs(f[1] - y) < 1)
        middle, roof = x + wide / 2, landing.GROUND + high
        low = roof + 3.5
        made.append(screens.Screen(k, (middle, y + 1.9, low + screens.SIZE[1] / 2), ("gaze", 0)))
        legs = Build()
        for side in (-8, 8):
            legs.box((middle + side, y + 1.9, (roof + low + 14) / 2), (0.7, 0.5, low + 14 - roof), steel)
        legs.obj("billboard_legs")
    return made


class Lamps:
    """What lights him: the city's glow while it is on, a cold rim when it is not, and something on his face when he looks."""

    def __init__(self):
        face = PERCH + Vector((0, 0, 0.36))

        def lamp(off, code, size):
            return kit.lamp("AREA", (face + Vector(off), face), (0, code, size))
        self._warm, self._pink = lamp((0.5, 0.9, 0.3), "#FFB060", 0.7), lamp((-0.9, 0.5, 0.4), "#FF6A9E", 0.5)
        self._cold, self._key = lamp((-0.6, 0.45, 0.85), "#8FA6FF", 0.4), lamp((0.75, -0.95, 0.5), "#FFD9AE", 0.3)

    def show(self, t):
        on, looks = lit(t), seg(t, *OPENED)
        back = seg(t, EVERYTHING, EVERYTHING + 0.3) if t > OUT else 1.0
        self._warm.data.energy, self._pink.data.energy = 26 * on * back, 16 * on * back
        self._cold.data.energy = mix(13, 22, 1 - on)
        self._key.data.energy = mix(6.0 * on if t < OUT else 2.0, 11.0, looks)


def _pose(s, t):
    turned = seg(t, *TURN)
    s.bird(t, base="upright", at=PERCH, yaw=mix(*FACES, turned), head_yaw=mix(0.12, -1.5, turned), head_pitch=0.05 + 0.06 * turned, head_tilt=-0.05 * turned, crest=mix(-1.0, -0.6, turned), dark=0.92,
           brow=1.0, eye=lid(t), breath=0.5 + 0.4 * math.sin(1.8 * t))


@shot("H8", JUST, END)
def h8(s):
    town = city.City(s, ground=landing.GROUND)
    landing.build()
    landing.Outside().show(dark=1.0)
    boards, sky = _boards(town.fronts), next(n for n in s.scene.world.node_tree.nodes if n.type == "BACKGROUND")
    homes = swarm.city_homes(town.fronts, landing.GROUND)
    cloud = swarm.Cloud("swarm_over_city", len(homes), 2.2)
    _finial()
    lamps = Lamps()
    s.camera.data.clip_end = 9000

    def show(t):
        on = lit(t)
        town.show(t, dark=0.0 if on else 1.7, pulse=0.7 * throb(t) * (t < OUT), awake=1e5 if t < OUT else 1600 * seg(t, EVERYTHING - 0.06, EVERYTHING + 0.75) ** 2)
        for k, board in enumerate(boards):
            power = 1.0 if t < OUT else seg(t, EVERYTHING + 0.02 * k, EVERYTHING + 0.1 + 0.02 * k)
            board.show(0, 0.85 * on * power)
            board.glow.data.energy = 0
        cloud.move(swarm.city(HOVER + 0.4 * math.sin(0.6 * t), homes))
        for name, code, level in (("swarm_red", "#FF2A34", 4.0), ("swarm_warm", "#FFB45A", 3.0)):
            kit.glow_level(kit.mat(code, glow=level, key=name), level * on)
        sky.inputs[1].default_value = 1.0 if on else mix(1.0, 0.3, seg(t, OUT - 0.04, OUT + 0.04))
        _pose(s, t)
        lamps.show(t)
        near = 0.12 * seg(t, NOW - 0.6, END + 0.6)
        s.cam(EYE.lerp(AIM, near), AIM - Vector((0.14 * near, 0, 0)), 85, focus=PERCH + Vector((0.02, -0.04, 0.4)), fstop=16.0, shake=0.002 * pulse(t, EVERYTHING, 5), t=t)
    return show
