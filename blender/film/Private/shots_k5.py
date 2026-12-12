"""Chorus 3: "Step back, feathers dark, crown heavy on my head". The crest rises through the crown, and it isn't heavy."""

import math

from mathutils import Matrix, Vector

from . import k57_set, kit, plume
from .clock import lin, mix, pulse, seg
from .registry import shot
from .tempo5 import BACK, CROWN, DARK, HEAD, HUSH, K5, K6, count, throb

STANDS = Vector((0.0, -0.5, k57_set.FLOOR))     # his feet: the top of the steps, before the throne
FACE = STANDS + Vector((0.0, -0.01, 0.40))
YAW, AROUND = 0.2, math.radians(-30)            # how he is turned; where the lens is: on D5's side, his right profile a little
FAR, LOW, LENS = 1.75, math.radians(-21), 100
STARTS = (CROWN - 0.04, CROWN + 0.37, CROWN + 0.78)   # left, right, middle: one a beat
LONG = 0.46


def still_at(t):
    """Everything's time but the light's: it stands still from HUSH to BACK."""
    return t if t < HUSH else max(t - (BACK - HUSH), HUSH)


def rise(t):
    """How far each feather has unrolled. It goes a little slower at the end, like a thing that has weight."""
    return tuple(1 - (1 - lin(t, start, start + LONG)) ** 2.2 for start in STARTS)


def pose_at(t):
    """He is ink since the bridge: DARK changes the light, not him."""
    now, up = still_at(t), seg(t, CROWN - 0.15, HEAD)
    return {"base": "king", "crest": 1.0, "dark": 1.0, "eye": mix(0.5, 0.72, seg(t, CROWN + 0.7, HEAD)), "brow": 1.0,
            "head_pitch": mix(0.16, -0.02, up), "head_yaw": -0.1, "crouch": 0.1 * (1 - up), "breath": 0.5 + 0.3 * math.sin(2.2 * now)}


def show_bird(s, t, crest):
    """crest: the plume.Crest of this bird, or None to leave it standing."""
    how = pose_at(t)
    root = s.bird(t, at=STANDS, yaw=YAW, **how)
    root.update_tag()
    if crest:
        _, make, named = s._maker
        fields = vars(named["king"]) | {k: v for k, v in how.items() if k != "base"}
        crest(make(**fields)).bend(plume.mesh_of(root), rise(t))
    return root


def _lamps():
    """(those that go out, the one that stays). Off the set, so that only he takes them."""
    front, turn = Matrix.Rotation(AROUND, 3, "Z"), FACE
    warm = kit.lamp("AREA", (turn + front @ Vector((1.0, -1.3, 0.7)), turn), (20, "#FFC27A", 0.5))
    cold = kit.lamp("AREA", (turn + front @ Vector((-1.3, -0.6, 0.2)), turn), (14, "#7F9CFF", 0.6))
    kiss = kit.lamp("AREA", (turn + front @ Vector((-0.5, 1.0, 1.2)), turn), (16, "#FF6A9E", 0.4))
    rims = [kit.lamp("AREA", (turn + front @ Vector((side, 0.9, 0.55)), turn + Vector((0, 0, 0.1))), (0, "#FFD27A", 0.18)) for side in (0.55, -0.45)]
    return (warm, cold, kiss), rims


def lens_at(t):
    """(eye, target). One slow move in, held dead in the hush."""
    now = still_at(t)
    push = seg(now, K5 - 0.8, K6 + 0.4)
    far = FAR - 0.14 * push
    way = Matrix.Rotation(AROUND, 3, "Z") @ Vector((0, -math.cos(LOW), math.sin(LOW)))
    side = Matrix.Rotation(AROUND, 3, "Z") @ Vector((1, 0, 0))
    up = 0.02 + 0.035 * seg(t, CROWN - 0.1, HEAD)
    return FACE + way * far + side * -0.03, FACE + side * -0.045 + Vector((0, 0, up))


@shot("K5", K5, K6)
def k5(s):
    place, chief = k57_set.build(s)
    dimmer = k57_set.Dimmer(s)
    fills, rims = _lamps()
    watts = [lamp.data.energy for lamp in fills]
    spots = getattr(place, "spots", None)

    def show(t):
        night, held = seg(t, DARK - 0.04, DARK + 0.05), HUSH <= t < BACK
        beat = 0.0 if held else throb(t)
        dimmer.level(mix(0.35 + 0.1 * beat, 0.03, night), mix(0.6, 0.16, night), mix(1.0, 0.25, night))
        for lamp, power, trace in zip(fills, watts, (0.45, 0.08, 0.12)):      # the warm key keeps a trace: his eye and beak stay out of the black
            lamp.data.energy = power * mix(0.8 + 0.2 * beat, trace, night)
        flare = 1 + 0.5 * pulse(t, DARK, 5) + 0.25 * max(pulse(t, start + 0.1, 5) for start in STARTS)
        for rim, high in zip(rims, (150, 130)):                                    # behind him, both edges: the outline reads, not a cut-out
            rim.data.energy = high * night * flare
        if spots:
            spots.show([mix(0.5 + 0.3 * beat, 1.0 if k == 5 else 0.0, night) for k in range(16)])
        show_bird(s, t, plume.Crest)
        eye, target = lens_at(t)
        s.cam(eye, target, LENS, focus=FACE + Vector((0, -0.05, 0.0)), fstop=4.5, shake=0.002 * pulse(t, DARK, 9), t=t)
    show.count = count
    return show
