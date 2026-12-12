"""Chorus 3: "Just a parrot in the dark, now I'm running everything!". He walks up and takes the seat as the lights go. On the last word every eye opens."""

import math

import bpy
import stochastic
from mathutils import Vector

from . import k1_court, kit, parked, rooftops
from .build import Build
from .clock import lin, mix, path, pulse, seg
from .registry import shot
from .shots_k1 import levels as blaze
from .tempo5 import EVERYTHING, K8, L1, NOW, OUT

HIGH, STEPS, PACE = k1_court.HIGH, 4, 0.4                              # the walk: steps, and metres of the model a step
START = -0.31 - STEPS * PACE * stochastic.SCALE
LEAP = (OUT - 0.5, OUT)                                                # his feet touch the seat as the lights go
SITS = (OUT + 0.08, OUT + 0.6)
SPOT = ((-1.1, -4.6, 8.0), (0, 0, 1.8))
# where the watchers hang behind the throne
WATCHERS = tuple((x, 3.7 - 0.09 * x * x, 2.55 + 0.34 * ((k * 3) % 4) + 0.06 * x) for k, x in enumerate(v * 0.62 - 3.4 for v in range(10)))


def walked(t):
    """Steps he has taken, as a share. He walks from the first frame, and slows on the last step."""
    x = lin(t, K8 - 0.25, LEAP[0] - 0.06)
    return STEPS * (x if x < 0.75 else 0.75 + 0.25 * math.sin(math.pi / 2 * (x - 0.75) / 0.25) * 1.0)


def place(t, chair):
    """(where his feet's level is, his yaw, how far he has sat down)."""
    x, sit = lin(t, *LEAP), seg(t, *SITS)
    if x <= 0:
        return Vector((0, START + walked(t) * PACE * stochastic.SCALE, HIGH)), math.pi, 0.0
    weight = seg(t, OUT - 0.02, OUT + 0.05) * 0.4 + 0.6 * sit + 0.35 * math.sin(18 * max(t - OUT, 0)) * pulse(t, OUT, 7)
    top = HIGH + chair.press(min(max(weight, 0), 1.2))
    at = Vector((0, mix(START + STEPS * PACE * stochastic.SCALE, 0.0, x ** 2.2), mix(HIGH, top, 1 - (1 - x) ** 2) + 0.5 * x * (1 - x) + 0.0015 * sit))
    return at, math.pi * (1 + seg(x, 0.3, 0.95)), sit


def pose(s, t, chair):
    at, yaw, sit = place(t, chair)
    x = lin(t, *LEAP)
    air = math.sin(math.pi * min(x * 1.02, 1)) ** 0.7 if 0 < x < 0.98 else 0.0
    still = 1 - seg(t, NOW - 0.3, NOW)
    crouch = 0.45 * seg(t, LEAP[0] - 0.16, LEAP[0]) * (1 - seg(x, 0.0, 0.2)) + 0.4 * pulse(t, OUT, 8) * (1 - sit)
    folded = 1 - 0.62 * air - 0.1 * air * math.sin(26 * (t - LEAP[0])) - 0.12 * seg(t, OUT - 0.03, OUT + 0.1) * (1 - seg(t, OUT + 0.15, OUT + 0.75))
    s.bird(t, base="king", at=at, yaw=yaw, sit=sit, crest=0.9, dark=1.0, brow=1.0, stride=walked(t), pace=PACE * (1 - seg(x, 0, 0.3)), crouch=max(crouch, 0), fold=min(folded, 1.0),
           tail_lift=0.32 * seg(t, LEAP[0], OUT) * (1 - seg(t, OUT + 0.45, NOW - 0.02)) - 0.1 * sit, head_pitch=0.06 + 0.14 * sit * (1 - 0.8 * seg(t, EVERYTHING - 0.1, EVERYTHING + 0.04)),
           eye=lid(t), breath=0.5 + 0.4 * still * math.sin(2.1 * (t - NOW)))


def lid(t):
    return 0.55 * (1 - seg(t, OUT + 0.3, OUT + 0.65)) + 0.85 * seg(t, EVERYTHING - 0.03, EVERYTHING + 0.09)


def _watcher(k, eye):
    """A drone that hangs in the dark behind the throne, its nose toward the rows."""
    body = kit.add(rooftops._body(), WATCHERS[k])
    body.name, body.scale, body.rotation_euler = "watcher", [0.42] * 3, (0.06, 0, 0.1 * WATCHERS[k][0])
    slit = Build().ball((0, 0, 0), (0.075, 0.014, 0.115), eye, sides=20).obj("watcher_eye", parked.EYE)
    rotors = [kit.add(rooftops._blades(), (dx, dy, 0.125)) for dx in (-0.34, 0.34) for dy in (-0.34, 0.34)]
    for part in (kit.add(parked._housing()), slit, *rotors):
        part.parent = body
    return body, slit, rotors


class Dark:
    """Every lamp of the set that isn't the rig's, and the sky: all out on OUT. Then the one spot."""

    def __init__(self, s, set_):
        self._back, self._set = next(n for n in s.scene.world.node_tree.nodes if n.type == "BACKGROUND"), set_
        self._air = self._back.inputs[1].default_value
        lamps = [o for o in bpy.data.objects if o.type == "LIGHT"]
        set_.levels([0.0] * 16)
        low = {o.name: o.data.energy for o in lamps}
        set_.levels([1.0] * 16)
        self._lamps = [(o, o.data.energy) for o in lamps if o.data.energy == low[o.name]]
        self.spot = kit.lamp("SPOT", SPOT, (0, "#FFD9A8", 13))
        self.rows = kit.lamp("AREA", ((0.8, -3.4, 2.2), (0, 0, 1.95)), (0, "#FFB25E", 0.8))

    def show(self, t):
        on = 1.0 if t < OUT else 0.0
        self._set.levels([v * on for v in blaze(t)])
        for lamp, power in self._lamps:
            lamp.data.energy = power * on
        self._back.inputs[1].default_value = self._air * mix(0.03, 1.0, on)
        self.spot.data.energy = mix(2300, 1600, seg(t, OUT, NOW))
        self.rows.data.energy = 9 * seg(t, EVERYTHING - 0.02, EVERYTHING + 0.25)


def _watch(t, them, light):
    """Their eyes come on from the throne outward, after his."""
    kit.glow_level(light, 4.0 if t > EVERYTHING else 0.0)
    for k, (body, slit, rotors) in enumerate(them):
        late = EVERYTHING + 0.04 + 0.05 * abs(WATCHERS[k][0])
        slit.scale = (max(seg(t, late, late + 0.12), 0.02), 1, 1)
        for n, rotor in enumerate(rotors):
            rotor.rotation_euler = (0, 0, 0.6 * n + k + 47 * t * (1 if n % 2 else -1))


@shot("K8", K8, L1)
def k8(s):
    set_ = k1_court.court(s)
    light, chief = kit.mat("#FFB25E", glow=0.01, key="watcher_eyes"), k1_court.chief()
    set_.chief(chief)
    them = [_watcher(k, light) for k in range(len(WATCHERS))]
    dark = Dark(s, set_)
    kit.lamp("AREA", ((1.4, 1.2, 3.4), (0, 0, 1.9)), (26, "#7F9CFF", 0.5))

    def show(t):
        pose(s, t, set_.throne)
        dark.show(t)
        _watch(t, them, light)
        set_.tallies(0.0 if OUT <= t < EVERYTHING + 0.3 else 1.0)
        down = path(t, ((K8 - 0.6, (0.0,)), (OUT + 0.4, (0.72,)), (L1 + 0.9, (1.0,))))[0]
        s.cam(mix((1.8, -5.1, 4.0), (1.1, -2.3, 1.6), down), mix((-0.1, 0, 1.45), (-0.08, 0, 1.86), down), 50, focus=(0, -0.1, 1.9), fstop=5.6,
              shake=0.008 * pulse(t, OUT, 9) + 0.003 * pulse(t, EVERYTHING, 8), t=t)
    return show
