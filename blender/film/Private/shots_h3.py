"""Chorus 2: "He doesn't know a thing, he's just copying the sound!". They copy each other, and the sky copies him."""

import math

import stochastic
from mathutils import Vector

from . import city, kit, likeness, people, terrace
from .clock import mix, pulse, seg, talk
from .registry import shot
from .tempo4 import HE, SAY, beat, count, throb

INK = {"dark": 0.85, "crest": 0.9}
STILL = {"fold": 0.8, "head_yaw": 0.0, "head_tilt": 0.0, "head_pitch": 0.05, "crouch": 0.0, "jaw": 0.0, "roll": 0.0}
# the beat each pose is reached on
DANCE = ((195.2, STILL), (196, STILL | {"fold": 0.5, "roll": 0.16, "head_tilt": 0.34, "head_yaw": 0.3, "crouch": 0.25}),
         (197, STILL | {"fold": 0.9, "crouch": 0.5}), (198, STILL | {"fold": 0.42, "roll": -0.16, "head_tilt": -0.34, "head_yaw": -0.3, "crouch": 0.25}),
         (199, STILL | {"fold": 0.95, "crouch": 0.55, "head_pitch": 0.2}), (200, STILL | {"fold": 0.0, "head_pitch": -0.05}),
         (201, STILL | {"fold": 0.0, "head_pitch": -0.16, "jaw": 0.72}))
TAKES = 0.6                                  # beats a move lasts
LATE = 1.0                                   # beats the sky is behind him
GIANT, SCALE, SIZE = (0.0, 62.0, 15.0), 17.5, 0.85     # its feet; metres per model metre; a drone's width
ROW = ((0, -2.95), (3, -1.95), (1, -0.95), (4, 0.95), (2, 1.95), (5, 2.95))   # look, x
DEEP = 1.75


def pose_at(now):
    """His pose at a beat: each is reached on its beat, held, and left."""
    k = max((i for i, (when, _) in enumerate(DANCE) if when - TAKES <= now), default=0)
    (_, before), (when, after) = DANCE[max(k - 1, 0)], DANCE[k]
    share = seg(now, when - TAKES, when)
    return {name: mix(before[name], after[name], share) for name in STILL}


def sky_at(now):
    """(drones' pose, roll) at a beat: his, LATE beats ago."""
    how = pose_at(now - LATE)
    roll = how.pop("roll")
    return stochastic.Pose(**INK, eye=0.7, **how), roll


def _mime(person, t):
    """D3's gesture: the left hand is a beak that talks, all of them together."""
    place, gap = person.place(), round(24 * min(0.8 * abs(math.sin(math.pi * count(t))), 1))
    turn = place.to_3x3().normalized()
    person.reach(1, place @ Vector((0.41, -0.35, 1.4)), way=turn @ Vector((-1.0, -0.2, 0.0188 * gap - 0.06)), palm=(0, 0, -1), pole=turn @ Vector((0.8, 0.3, -0.7)), hand=f"beak{gap}")
    person.arm(0, 0.12)
    person.look(0.1 * math.sin(math.pi * count(t)), 0.02).mood(0.1, -0.3).speak(0.2 + 0.6 * talk(t, 0)).glance(0, -0.1)


def _lights():
    """Returns the sky's light on them."""
    him, crew = Vector((0, 0, terrace.TOP + 0.3)), (0, DEEP, 1.3)
    kit.lamp("AREA", (him + Vector((-0.9, -1.2, 0.8)), him), (30, "#FFCE94", 0.5))
    kit.lamp("AREA", (him + Vector((1.2, -0.9, 0.5)), him), (16, "#FF6A9E", 0.5))
    kit.lamp("AREA", ((-3.2, -1.6, 2.9), crew), (70, "#FFC890", 1.6))
    kit.lamp("AREA", ((3.4, -1.4, 2.6), crew), (22, "#FF7A9E", 1.6))
    return kit.lamp("AREA", ((0, 6.0, 6.5), (0, 0, 1.2)), (0, "#7FA0FF", 6.0))


@shot("H3", HE, SAY)
def h3(s):
    town = city.City(s, ground=-terrace.DROP)
    terrace.build()
    s.camera.data.clip_start = 0.05
    crew = [people.Person(look).put((x, DEEP + 0.05 * (k % 2), 0), -0.06 * x) for k, (look, x) in enumerate(ROW)]
    open_ = stochastic.Pose(fold=0.0, **INK, eye=0.7)
    drawn = likeness.Likeness(open_)
    flock, glow = likeness.Flock(drawn, SIZE), _lights()

    def show(t):
        now = count(t)
        town.show(t, pulse=0.5 * throb(t))
        for person in crew:
            _mime(person, t)
        his = pose_at(now)
        s.bird(t, base="upright", at=(0, 0, terrace.TOP), eye=0.65, breath=0.5 + 0.4 * math.sin(2 * t), **INK, **his)
        pose, roll = sky_at(now)
        flock.show(likeness.placed(drawn.at(pose), GIANT, (SCALE, 0.0, roll)), 1.0 + 0.5 * throb(t))
        glow.data.energy = 240 * (1.3 - pose.fold)
        x = mix(0.42, -0.3, seg(t, HE - 0.4, SAY + 0.4))
        s.cam((x, -1.62, 1.1), (0.1 * x, 2.0, 2.3), 17.5, focus=(0, 0.0, terrace.TOP + 0.35), fstop=7.0, shake=0.006 * pulse(t, beat(201), 8), t=t)
    return show
