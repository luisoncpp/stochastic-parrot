"""Pre-chorus 1, 42.88-49.49: the turn. He drops the medal, then the harmless face."""

import math

import bpy
import stochastic
from mathutils import Vector

from . import casting, kit, prize, room, turning, writing
from .build import Build
from .clock import FPS, lin, mix, moves, path, pulse, seg
from .registry import shot
from .shots_b4 import PERCH, _perch

SNIP, HIT = 43.865, 44.42                         # the beak cuts the ribbon; the medal rings on the beat
LEAP, LAND, WALK = 44.705, 45.275, 45.355
AWAY = Vector((-0.55, -0.835, 0)).normalized()    # the way he leaves
HEADING = math.atan2(AWAY.x, -AWAY.y)
FOOTFALL = Vector((PERCH[0], PERCH[1], 0)) + AWAY * 0.85
PACE, STEPS = 0.5, 5.0                            # of his walk: the model's metres a step, steps a second
REACH = (1.0, 0.5, -0.5)                          # his head's yaw, pitch and tilt when the beak is on the ribbon
HEAD = ((42.88, (0.08, -0.04, 0.0)), (43.255, (0.12, 0.0, 0.0)), (43.575, REACH), (43.675, REACH), (SNIP - 0.02, (0.9, 0.36, -0.42)),
        (44.105, (0.4, 0.42, -0.1)), (44.425, (0.2, 0.5, 0.0)), (44.655, (0.0, 0.15, 0.0)), (46.655, (0.0, 0.05, 0.0)))
JAW = ((42.88, (0.0,)), (43.375, (0.0,)), (43.555, (0.4,)), (43.655, (0.14,)), (SNIP - 0.06, (0.16,)), (SNIP, (0.0,)), (44.255, (0.0,)))
# the camera: close on the beak, then it falls with the medal and stays on the boards. Eye and lens; what it looks at
FALL = (((42.88, (2.74, 3.46, 1.6, 50)), (SNIP + 0.06, (2.75, 3.47, 1.6, 50))),
        ((SNIP + 0.06, (2.75, 3.47, 1.6, 50)), (44.235, (2.86, 3.66, 1.0, 34)), (HIT, (2.96, 3.9, 0.12, 25)), (HIT + 0.1, (2.97, 3.9, 0.055, 24))),
        ((HIT + 0.1, (2.97, 3.9, 0.055, 24)), (46.655, (2.97, 3.9, 0.055, 24))))
LOOK = (((42.88, (2.12, 4.02, 1.6)), (SNIP + 0.02, (2.13, 4.01, 1.595))),
        ((SNIP + 0.02, (2.13, 4.01, 1.595)), (44.055, (2.13, 3.88, 1.36)), (44.235, (2.12, 3.78, 0.88)), (HIT, (2.07, 3.65, 0.16)), (HIT + 0.12, (2.05, 3.62, 0.12))),
        ((44.705, (2.05, 3.62, 0.12)), (45.055, (1.85, 3.56, 0.4)), (LAND + 0.2, (1.68, 3.42, 0.2)), (46.655, (1.62, 3.34, 0.2))))
STILL = {"base": "meek", "wear": ("medal",), "crest": 0.35}


def walked(t, begin):
    """Steps taken since `begin`, from rest."""
    u = max(t - begin, 0)
    return STEPS * (u * u / 0.3 if u < 0.15 else u - 0.075)


def _leaving(t):
    """His place and pose in C1: on the stand, hopping off it, walking away."""
    air, steps = lin(t, LEAP, LAND), walked(t, WALK)
    ground = Vector((PERCH[0], PERCH[1], 0)).lerp(FOOTFALL, air) + AWAY * PACE * stochastic.SCALE * steps
    u, span = air * (LAND - LEAP), LAND - LEAP
    height = PERCH[2] + (4.9 * span - PERCH[2] / span) * u - 4.9 * u * u
    flying = seg(t, LEAP, LEAP + 0.1) * (1 - seg(t, LAND - 0.12, LAND + 0.06))
    sunk = 0.85 * seg(t, 44.505, 44.655) * (1 - seg(t, LEAP, LEAP + 0.08)) + 0.75 * seg(t, LAND - 0.04, LAND + 0.04) * (1 - seg(t, LAND + 0.06, LAND + 0.22))
    sway = math.sin(math.pi * steps) * min(steps, 1)
    return {"at": (ground.x, ground.y, max(height, 0.0)), "yaw": HEADING * seg(t, LEAP - 0.05, LAND - 0.15), "lean": 0.25 * flying,
            "roll": 0.05 * sway, "crouch": sunk, "fold": 1 - flying * (0.17 + 0.13 * math.cos((t - LEAP) * 24)), "stride": steps,
            "pace": PACE * seg(t, LEAP + 0.1, LAND - 0.08), "tail_lift": mix(-0.45, 0.08, seg(t, LEAP, LAND)), "tail_sway": -0.14 * sway}


class Beak:
    """The hooked tip of his upper beak, read from the posed mesh."""

    def __init__(self, root):
        self._root = root
        self._mesh = next(o for o in bpy.data.objects if o.name.startswith("beak_upper")).data
        self._tip = min(range(len(self._mesh.vertices)), key=lambda i: self._mesh.vertices[i].co.z)

    def tip(self):
        return self._root.matrix_basis @ self._mesh.vertices[self._tip].co


def _undress(root):
    """Hides the medal he wears: the loose one stands in for it. Returns (its middle, gold, the ribbon's material)."""
    worn = {o.name.split(".")[0]: o for o in bpy.data.objects if o.parent == root and o.name.startswith(("medal", "ribbon"))}
    for thing in worn.values():
        thing.hide_render = True
    corners = [root.matrix_basis @ v.co for v in worn["medal"].data.vertices]
    return sum(corners, Vector()) / len(corners), worn["medal"].active_material, worn["ribbon"].active_material


class Medal:
    """The ribbon and the disc, from his neck to the floor and past the lens."""

    def __init__(self, root):
        middle, gold, cloth = _undress(root)
        pose = stochastic.Pose(**vars(stochastic.POSES["meek"]) | {"wear": ("medal",), "breath": 0.5})
        self._ribbon = prize.Ribbon(pose, root.matrix_basis.copy(), (SNIP, 0.0, Vector((0.12, -1, 0)).normalized())).build(cloth)
        self._disc, self._beak = prize.disc(gold), Beak(root)
        fall = Vector((middle.x + 0.06, middle.y - 0.3, 0))
        way = (fall, Vector((2.5, 3.72, 0)), Vector((3.6, 3.92, 0)), 0.95)
        self._roll = prize.Roll((middle, self._ribbon.medal_spot()[1]), (SNIP, HIT), way)

    def show(self, t):
        held = self._beak.tip() if 43.535 < t < SNIP else None
        self._ribbon.show(t, held and self._ribbon.cut_spot().lerp(held, seg(t, 43.555, 43.635)))
        self._roll.show(t, self._disc)


@shot("C1", 42.88, 46.1)
def c1(s):
    _, slate = room.hall(s, "cool", written=("scribble", "box"))
    writing.bench()
    writing.lectern()
    _perch()
    casting.audience(range(6))
    kit.lamp("SPOT", ((1.6, -9.5, 8.5), (PERCH[0], PERCH[1], 1.8)), (4400, "#FFF0D8", 9))
    kit.lamp("AREA", ((3.9, 2.6, 2.4), (PERCH[0], PERCH[1], 1.4)), (70, "#FFE2BC", 0.9))
    kit.lamp("AREA", ((3.2, 2.2, 1.7), (1.7, 3.4, 0.1)), (30, "#FFD8A8", 0.7))
    medal = Medal(s.bird(0.0, **STILL, **_leaving(42.88)))

    def show(t):
        slate.at(t * FPS)
        yaw, pitch, tilt = path(t, HEAD)
        s.bird(t, **STILL, **_leaving(t), head_yaw=yaw, head_pitch=pitch, head_tilt=tilt, jaw=max(path(t, JAW)[0], 0.0), eye=mix(1.0, 0.8, seg(t, 43.255, 43.555)))
        medal.show(t)
        *eye, lens = moves(t, *FALL)
        look = moves(t, *LOOK)
        s.cam(eye, look, lens, focus=mix(look, (2.75, 3.85, 0.04), seg(t, 45.055, 45.455) * (1 - seg(t, 45.755, 46.055))), fstop=mix(4.0, 9.0, seg(t, 44.055, 44.555)),
              shake=0.01 * pulse(t, HIT) + 0.004 * pulse(t, LAND), t=t)
    show.blur = [(43.555, 44.155, 8), (44.155, 44.505, 14), (44.655, 46.565, 12)]
    return show


STOOD = FOOTFALL + AWAY * 1.05                    # where he has stopped in C2


@shot("C2", 46.1, 49.49)
def c2(s):
    _, slate = room.hall(s, "cool", written=("scribble", "box"))
    writing.bench()
    writing.lectern()
    _perch()
    kit.lamp("SPOT", ((1.6, -9.5, 8.5), STOOD + Vector((0, 0, 0.3))), (4400, "#FFF0D8", 9))
    turn = turning.Turn(s, STOOD, HEADING + 0.5)

    def show(t):
        slate.at(t * FPS)
        slate.projector(turning.projected(t))
        turn.show(t)
    show.blur = [(47.8, 49.49, 8)]
    return show


def medal():
    gold = kit.mat("#E8B93C", metal=0.5, rough=0.3)
    shape = Build().ball((0, 0, 0), (0.07, 0.01, 0.07), gold).ball((0, -0.004, 0), (0.045, 0.012, 0.045), gold)
    return shape.tube([(0.0, 0, 0.07), (0.03, 0.01, 0.11), (0.0, 0.02, 0.13)], 0.008, kit.mat("#B5302A")).obj("medal")
