"""Chorus 1, 71.47-74.43 and 77.81-81.19: the crown, and the sting."""

import math
import random

import bpy
from mathutils import Vector

from . import city, finish, holding, kit, landing, people
from .build import Build
from .clock import lin, mix, path, pulse, seg
from .registry import shot
from .shots_d2 import light_square
from .tempo import BITE, HEAVY, STING, chorus, cut

FLOOR = landing.SQUARE
PLINTH = Vector((0.0, 9.2, FLOOR + 0.62))
SET = chorus(35)                                   # the crown is on his head
LET_GO = SET + 0.02
GIVER = (0.13, 8.83)


def _plinth():
    stone = finish.plaster("#7C7482")
    shape = Build().box((0, 0, -0.04), (0.46, 0.46, 0.08), stone).box((0, 0, -0.33), (0.36, 0.36, 0.5), stone)
    shape.box((0, 0, -0.6), (0.5, 0.5, 0.04), stone).obj("plinth", PLINTH)


def rim(side):
    """A point on the crown's rim, as it is now. side: 1 toward +X, -1 toward -X."""
    crown = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("crown") and "tip" not in o.name)
    bpy.context.view_layer.update()
    spots = [crown.matrix_world @ v.co for v in crown.data.vertices]
    middle = sum(spots, Vector()) / len(spots)
    level = [p for p in spots if abs(p.z - middle.z - 0.013) < 0.012]
    return max(level, key=lambda p: side * (p.x - middle.x) - 0.6 * abs(p.y - middle.y))


def _lower(person, t, rims):
    """Both hands lower the crown, let go as it lands, and leave from there: his head dips away under them. rims: where they let go."""
    gone = seg(t, LET_GO, LET_GO + 0.7)
    turn = person.place().to_3x3().normalized()
    for side, sign in enumerate(people.SIDES):
        out = turn @ Vector((sign, 0, 0))
        spot = (rims if t > LET_GO else rim)(1 if out.x > 0 else -1) + out * (0.004 + 0.15 * seg(gone, 0, 0.35)) + Vector((0, -0.12 * gone, 0.006 + 0.06 * seg(gone, 0, 0.25) - 0.34 * seg(gone, 0.4, 1.0)))
        person.bring(side, spot, holding.PINCH, way=turn @ Vector((-sign * 0.3, -0.85, 0.1)), palm=turn @ Vector((-sign * 0.5, -0.3, -0.75)),
                     pole=turn @ Vector((sign, 0.1, -0.6)), hand="pinch" if gone < 0.45 else "relaxed")


DIP = ((71.0, (0.1,)), (SET - 0.02, (0.04,)), (SET + 0.16, (0.46,)), (HEAVY + 0.1, (0.42,)), (74.35, (0.13,)), (75.0, (0.12,)))


def _crowned(s, t):
    """The crown comes down on him, and his head dips under it."""
    night = seg(t, 71.85, 72.5)
    lift = 0.52 * (1 - seg(t, 71.2, SET - 0.1)) ** 1.0 + 0.03 * (1 - lin(t, SET - 0.1, SET)) + 0.012 * pulse(t, SET + 0.05, 14) * (t < SET + 0.5)
    nod = path(t, DIP)[0]
    s.bird(t, base="king", at=PLINTH, yaw=math.pi + 0.38, crown_lift=max(lift, 0.0), crest=-1.0, head_pitch=nod, head_yaw=-0.12, eye=mix(0.62, 0.45, seg(t, SET, 74.2)), brow=1.0,
           dark=mix(0.5, 0.85, night), crouch=0.16 * seg(t, SET - 0.03, SET + 0.1) * (1 - 0.8 * seg(t, HEAVY, 74.3)), breath=0.5 + 0.4 * math.sin(2.2 * t))


@shot("D5", cut("D5"), cut("D6"))
def d5(s):
    light_square(s)
    _plinth()
    giver = people.Person(2, "kneel").put((*GIVER, FLOOR), math.pi)
    for look, x, y in ((1, 1.5, 6.4), (4, 0.75, 5.9), (5, -0.9, 6.2), (3, -1.8, 6.6)):
        people.crowd([(x, y, FLOOR, math.pi + 0.1 * x)], look)
    face = PLINTH + Vector((0, 0, 0.42))
    warm = kit.lamp("AREA", (face + Vector((0.9, 1.0, 0.55)), face), (0, "#FFC27A", 0.5))
    cold = kit.lamp("AREA", (face + Vector((-0.9, 0.5, 0.3)), face), (0, "#7F9CFF", 0.5))
    kit.lamp("AREA", (face + Vector((-0.7, -0.9, 0.7)), face), (16, "#FF6A9E", 0.4))
    kit.lamp("AREA", (face + Vector((0.8, -0.8, 0.9)), face), (14, "#8FA6FF", 0.4))

    _crowned(s, LET_GO)
    left = {side: rim(side) for side in (-1, 1)}

    def show(t):
        night = seg(t, 71.85, 72.5)
        warm.data.energy, cold.data.energy = mix(13, 5.5, night), mix(5, 10, night)
        _crowned(s, t)
        giver.look(-0.08, 0.16).glance(0, 0.1).mood(0.2, 0.3).speak(0)
        giver.put((GIVER[0], GIVER[1] - 0.28 * seg(t, LET_GO + 0.25, 74.2), FLOOR), math.pi)
        _lower(giver, t, left.get)
        push = seg(t, LET_GO + 0.05, 74.6)
        s.cam(face + Vector((-0.2, mix(2.3, 1.5, push), mix(0.02, -0.02, push))), face + Vector((mix(0.1, 0.08, push), 0, mix(0.07, 0.035, push))), 85, focus=face + Vector((0, 0.06, 0)), fstop=4.0,
              shake=0.004 * pulse(t, SET, 10), t=t)
    return show


# D7: we are inside a dark shop. He is on the sill outside, and between us there is a pane
SILL, RAYS = Vector((0.0, 0.0, 0.0)), 22
OPEN = ((77.0, (0.03,)), (78.6, (0.05,)), (80.1, (0.34,)), (STING, (0.44,)), (BITE - 0.07, (0.47,)), (BITE, (0.0,)), (82.0, (0.0,)))


def _lunge(t):
    """He draws back as the beak opens, strikes on the vowel of "sting", and stays near."""
    back, hit = seg(t, 79.4, 80.5) * (1 - lin(t, BITE - 0.09, BITE)), lin(t, BITE - 0.09, BITE) ** 2
    return hit * (1 - 0.35 * seg(t, BITE + 0.06, BITE + 0.4)) - 0.25 * back


def _strike(s, t):
    go = _lunge(t)
    s.bird(t, base="king", at=SILL + Vector((0, -0.05 * go, 0)), yaw=0.5, lean=0.2 * go, crest=-1.0, dark=0.85, jaw=path(t, OPEN)[0], head_pitch=-0.05 - 0.2 * seg(t, 78.6, 80.4) * (1 - seg(t, BITE - 0.09, BITE)) + 0.1 * max(go, 0),
           head_yaw=-0.12, eye=0.5 + 0.12 * max(go, 0), brow=1.0, breath=0.5 + 0.5 * math.sin(2 * t))


def _tip():
    """The foremost point of his beak."""
    bpy.context.view_layer.update()
    return min((o.matrix_world @ v.co for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("beak_upper") for v in o.data.vertices), key=lambda p: p.y)


def _crack(hit):
    """What a blow leaves in a pane: rays that fork, and rings between them. Flat quads just behind the glass."""
    dice, shape, light = random.Random(12), Build(), kit.mat("#DCE6FF", glow=0.55, rough=0.2)

    def line(a, b, half):
        way = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized()
        side = Vector((-way.z, 0, way.x)) * half
        p, q = (Vector((hit.x + u, hit.y - 0.0015, hit.z + v)) for u, v in (a, b))
        shape.poly([p - side, q - side * 0.6, q + side * 0.6, p + side], light)
    rays = []
    for k in range(RAYS):
        angle, spot, ray = 2 * math.pi * k / RAYS + dice.uniform(-0.14, 0.14), (0.0, 0.0), [(0.0, 0.0)]
        reach, far = 0.0, dice.choice((0.05, 0.12, 0.2, 0.36))
        while reach < far:
            step = dice.uniform(0.008, 0.026)
            reach += step
            angle += dice.uniform(-0.2, 0.2)
            spot = (spot[0] + step * math.cos(angle), spot[1] + step * math.sin(angle))
            line(ray[-1], spot, 0.00017 * (1 - 1.6 * min(reach, 0.45)))
            ray.append(spot)
        rays.append(ray)
    for one, two in zip(rays, rays[1:] + rays[:1]):
        for level in (1, 2, 3):
            if len(one) > level and len(two) > level and dice.random() < 0.5:
                line(one[level], two[min(level, len(two) - 1)], 0.0001)
    return shape.obj("crack")


def _window(hit):
    """The pane and the frame round it."""
    oak = kit.wood("#2E2018")
    glass = kit.mat("#05070C", alpha=0.025, rough=0.03)
    wide, low, high = 0.5, -0.06, 0.8
    Build().box((hit.x, hit.y - 0.003, (low + high) / 2), (2 * wide, 0.003, high - low), glass).obj("pane")
    shape = Build()
    for x in (hit.x - wide, hit.x + wide):
        shape.box((x, hit.y, (low + high) / 2), (0.05, 0.06, high - low + 0.1), oak)
    for z in (low, high):
        shape.box((hit.x, hit.y, z), (2 * wide + 0.05, 0.06, 0.05), oak)
    shape.box((hit.x, -0.02, -0.03), (1.4, 0.5, 0.06), finish.plaster("#5C5468")).obj("window")


@shot("D7", cut("D7"), cut("D8"))
def d7(s):
    town = city.City(s, ground=-9.0)
    town.show(0.0, dark=1.7)
    s.air("#1E2352", 0.35)
    s.camera.data.clip_start = 0.02
    _strike(s, BITE)
    hit = _tip()
    _window(hit)
    crack = _crack(hit)
    head = Vector((hit.x, hit.y + 0.08, hit.z + 0.02))
    kit.lamp("AREA", (head + Vector((-0.5, -0.35, 0.35)), head), (5.5, "#FFC27A", 0.25))
    kit.lamp("AREA", (head + Vector((0.6, -0.2, 0.1)), head), (6.0, "#7F9CFF", 0.3))
    kit.lamp("AREA", (head + Vector((0.4, 0.5, 0.5)), head), (9.0, "#FF6A9E", 0.3))
    kit.lamp("AREA", (head + Vector((-0.6, 0.4, 0.5)), head), (7.0, "#8FA6FF", 0.3))

    def show(t):
        _strike(s, t)
        crack.hide_render = t < BITE - 0.5 / 24
        kick = pulse(t, BITE, 7)
        s.cam(hit + Vector((0.05, -0.125 - 0.012 * kick, -0.04)), hit + Vector((0.004, 0.08, 0.012)), 33, focus=_tip() + Vector((0, 0.03, 0)), fstop=11.0,
              shake=0.01 * kick, t=t)
    show.blur = [(BITE - 0.15, BITE + 0.1, 24)]
    return show
