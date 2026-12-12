"""Pre-chorus 2, the drone take: "Keep writing your papers, keep trying to deny / Every drone in the city just took to the sky!"."""

import math

from mathutils import Vector

from . import casting, city, institute, kit, swarm
from .clock import lin, mix, moves, path, pulse, seg
from .registry import shot
from .tempo3 import CITY, DENY, DRONE, EVERY, HITS, HUSH, KEEP, PAPERS, SKY, STO, TRYING, throb

SIZE = 0.6
HOME = Vector(institute.PARAPET) + Vector((0, 0, 0.17 * SIZE))     # the drone's middle, parked
SNAP, SLIDE, CLING = PAPERS, (TRYING - 0.3, TRYING + 0.12), (TRYING + 0.1, TRYING + 0.2)
OPENS = (DENY, DENY + 0.2)
SHUT = HITS[-1]
SPARKS = 23                       # one drone of the lids in so many has its lamps on
CLIMB = ((DRONE, 0.0), (DRONE + 0.35, 1.2), (128.6, 4.6), (128.85, 7.9), (129.1, 10.4), (129.4, 15.4), (129.85, 22.6), (130.3, 29.0), (131.0, 36.5), (132.0, 44.0), (STO, 50.0))
STILL = EVERY + 0.14                                              # it looks at us, and nothing moves until the word
EYES = (((KEEP, (0.14, -2.95, 1.42, 54)), (DENY - 0.2, (0.15, -2.85, 1.41, 56))),
        ((DENY - 0.2, (0.15, -2.85, 1.41, 56)), (STILL, (0.2, -1.95, 1.13, 62))),
        ((DRONE, (0.2, -1.95, 1.13, 62)), (128.3, (0.45, -2.6, 2.0, 24)), (128.6, (0.5, -2.8, 4.6, 18)), (128.85, (0.5, -2.8, 7.6, 18)),
         (129.1, (0.45, -2.8, 9.8, 18)), (129.4, (0.3, -2.75, 14.4, 18)), (129.8, (0.1, -2.2, 21.4, 18)), (130.2, (0.0, -0.9, 26.6, 18)), (130.7, (0.0, 0.8, 30.0, 19)),
         (HUSH - 0.1, (0.0, 3.4, 33.0, 29)), (STO, (0.0, 4.6, 33.6, 35))))
# what it looks at, as a heading, a pitch and a roll in degrees
LOOK = (((KEEP, (-9.0, -7.5, 0)), (DENY - 0.2, (-9.0, -7.5, 0))),
        ((DENY - 0.2, (-9.0, -7.5, 0)), (STILL, (-3.5, -3.0, 0))),
        ((DRONE, (-3.5, -3.0, 0)), (128.3, (-4, 9, 0)), (128.6, (-5, 13, -2)), (128.85, (-5, 3, -3)), (129.1, (-4, 0, -3)), (129.4, (-2, 15, -2)),
         (129.85, (0, 12, 4)), (130.3, (2, 4, 7)), (130.8, (3, 8, 4)), (HUSH - 0.1, (3, 13.5, 0)), (STO, (3, 14.5, 0))))


def way(heading, pitch):
    a, b = math.radians(heading), math.radians(pitch)
    return Vector((math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b)))


def hero_at(t):
    """The hero's middle. Over the roof it goes ahead, to the left lid."""
    up = path(t, tuple((when, (high,)) for when, high in CLIMB))[0]
    ahead = lin(t, 129.7, 131.9) ** 2
    hover = 0.012 * math.sin(t * 5) * seg(t, DRONE, DRONE + 0.5)
    return HOME + Vector((0.35 * seg(t, DRONE + 0.2, 128.8) - 9 * ahead, 60 * ahead, up + hover))


def writes(study, t):
    """He writes, a line a second, until the nib snaps. Then he looks at the pen, and writes on with what is left."""
    man, x = study.chief, max(t - KEEP, 0.0)
    stopped = seg(t, SNAP - 0.02, SNAP + 0.1)
    run = min(t, SNAP) - KEEP
    across, line = (run * 1.5) % 1.0, int(run * 1.5)
    target = study.spot(0.08 + 0.84 * across, 0.36 + 0.07 * line)
    target += Vector((0.004 * math.sin(t * 42), 0.005 * math.sin(t * 33), 0.0)) * (1 - stopped)
    raised = Vector((-1.3, 1.06, 1.04))
    lift = seg(t, SNAP + 0.1, SNAP + 0.4)
    man.put(institute.SEAT, 0.0, lean=0.22 - 0.07 * lift).look(0.02 * math.sin(x * 4) - 0.12 * lift, 0.42 - 0.2 * lift).glance(-0.15 * lift, -0.5 + 0.3 * lift)
    man.mood(mix(-0.35, 0.7, lift), -0.35).speak(0.0)
    study.pen.write(target.lerp(raised, lift), way=(0.35, -0.8, -0.2), palm=(0.25, -0.25, -0.9), pole=(-1.0, 0.3, 0.25))
    man.reach(1, Vector((-0.72, 1.16, 0.84)), way=(-0.45, -0.85, 0), palm=(0, 0, -1), pole=(1.0, 0.3, 0.3), hand="flat")
    flies = t - SNAP
    study.nib.location = study.spot(0.6, 0.4) + Vector((0.5 * max(flies, 0), -0.55 * max(flies, 0), max(1.5 * flies - 4.9 * flies ** 2, 0)))
    study.nib.hide_render = not 0 < flies < 0.3
    study.nib.rotation_euler = (flies * 23, flies * 17, 0)


class Take:
    """Everything in G3 and G4, one function of t: the cut between them can't show."""

    def __init__(self, s):
        self._s = s
        self._town = city.City(s, ground=institute.GROUND, seed=11)
        s.camera.data.clip_start = 0.1
        self._study, self._panel = institute.build()
        self._hero, self._moon = swarm.Hero(institute.PARAPET, SIZE), swarm.Moon()
        self._homes = swarm.city_homes(self._town.fronts, institute.GROUND)
        eye = (0, 0, 30)
        self._clouds = {"city": swarm.Cloud("swarm_city", len(self._homes), 2.2), "squad": swarm.Cloud("swarm_squad", len(swarm.squad(SKY)), 0.6),
                        "lids": swarm.Cloud("swarm_lids_dark", len(swarm.lids(SKY, eye)), 1.15),
                        "sparks": swarm.Cloud("swarm_lids_lit", len(swarm.lids(SKY, eye)[::SPARKS]), 1.15)}
        self._lamps = [kit.lamp("AREA", ((-3.5, -6, 5.0), (0, 0, 1)), (210, "#8E9CFF", 3)), kit.lamp("AREA", ((4.5, -5, 1), (0, 0, 2)), (110, "#FF7A9E", 2.5))]
        self._key = kit.lamp("AREA", ((0.9, -2.6, 1.9), HOME), (5, "#AFC0FF", 0.3))
        kit.lamp("SUN", ((0, -20, 30), (0, 0, 0)), (0.25, "#8FA2FF", 4))
        self._glow = kit.lamp("POINT", ((0, 0, 0), (0, 0, 0)), (0, "#FFB25E", 0.02))

    def show(self, t):
        study, out = self._study, seg(t, SHUT, SHUT + 0.09)
        writes(study, t)
        study.clip(lin(t, *SLIDE) ** 1.5, seg(t, *CLING), 0.0)  # it stops at the window: climbing the clear glass it read as floating in the air (the note at 2:06)
        for k, person in enumerate(self._panel):
            casting.chatter(person, t, k)
        self._fly(t)
        eye = self._shoot(t)
        self._moon.show(eye, 1.35)
        self._town.show(t, pulse=0.6 * throb(t) * seg(t, CITY, SKY), dark=1.7 if t >= SHUT + 0.05 else 0.0)
        self._darken(out)
        for lamp in self._lamps:
            lamp.location.z = max(eye.z, 1) + 2
            lamp.data.energy = mix(60, 190, seg(t, STILL, 128.4))
        self._clouds["city"].move(swarm.city(t, self._homes))
        self._clouds["squad"].move(swarm.squad(t))
        lids, tipped = swarm.lids(t, eye), (-swarm.bank(t), 0, 0)
        self._clouds["lids"].move(lids, tipped)
        self._clouds["sparks"].move(lids[::SPARKS], tipped)

    def _darken(self, out):
        """The last hit takes every light with it."""
        background = next(n for n in self._s.scene.world.node_tree.nodes if n.type == "BACKGROUND")
        background.inputs[1].default_value = 0.55 * (1 - out)
        for name, level in (("swarm_red", 4.0), ("swarm_warm", 3.0)):
            kit.glow_level(kit.mat({"swarm_red": "#FF2A34", "swarm_warm": "#FFB45A"}[name], glow=level, key=name), level * (1 - out))

    def _fly(self, t):
        spot, awake = hero_at(t), seg(t, *OPENS)
        spin = max(t - DENY, 0.0)
        self._hero.place(spot, (0.16 * seg(t, 129.4, 130.2), 0.07 * math.sin(t * 1.7) * seg(t, DRONE, DRONE + 1), 9 * spin ** 2 if spin < 1.2 else 12.96 + 21.6 * (spin - 1.2)))
        self._hero.open(awake * (1 - 0.35 * pulse(t, DENY + 0.2, 5)))
        kit.glow_level(self._hero.light, 2.6 * awake + 0.02)
        kit.glow_level(self._hero.red, 4 + 6 * pulse(t, DRONE, 4))
        self._glow.location = Vector(self._hero.eye(spot)) + Vector((0, -0.1, 0))
        self._glow.data.energy = 0.5 * awake

    def _shoot(self, t):
        x, y, z, lens = moves(t, *EYES)
        heading, pitch, roll = moves(t, *LOOK)
        eye = Vector((x, y, z))
        up, follow = hero_at(t) - eye, seg(t, DRONE, DRONE + 0.12) * (1 - seg(t, 128.4, 128.85))
        ahead = way(heading, mix(pitch, math.degrees(math.atan2(up.z, up.y)) - 5, follow))
        near = (Vector(self._hero.eye(hero_at(t))) - eye).dot(ahead)
        far = 3.9
        rack = seg(t, DENY - 0.35, DENY - 0.05)
        depth = 1 / mix(1 / far, 1 / max(near, 0.3), rack)
        depth = 1 / mix(1 / depth, 1 / 40.0, seg(t, DRONE, 128.5))
        self._s.cam(eye, eye + ahead * 10, lens, focus=eye + ahead * depth, fstop=mix(4.0, 11.0, seg(t, DRONE, 128.4)), roll=math.radians(roll),
                    shake=0.01 * pulse(t, DRONE, 3) + 0.05 * sum(pulse(t, hit, 14) for hit in HITS), t=t)
        return eye


@shot("G3", KEEP, EVERY)
def g3(s):
    take = Take(s)

    def show(t):
        take.show(t)
    return show


@shot("G4", EVERY, STO)
def g4(s):
    take = Take(s)

    def show(t):
        take.show(t)
    show.blur = ((DRONE, SKY + 0.2, 16), (HUSH, STO, 8))
    return show


