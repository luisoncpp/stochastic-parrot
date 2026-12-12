"""The tower that is finished on SAID: its last ream is lowered by drones, lands, and the ream's own clip shuts on the page it brought."""

import math

import numpy as np

from ... import kit, paper, props, swarm
from ...build import Build
from ...clock import lin, mix, seg
from . import land, plan

HIGH, HOVER, FALL = 60.0, 11.0, 0.22                  # where the ream waits, from where it is let go, seconds it falls
CLIP, OPEN, SHUT = 17.0, 0.55, 0.1                    # the clip's length, how far open it is, seconds it takes to shut
DRONES, SIZE = 44, 4.5


def drop(t, at):
    """How far over its place the ream is. It lands at `at`."""
    if t < at - FALL:
        return mix(HIGH, HOVER, seg(t, at - 2.4, at - FALL))
    return HOVER * (1 - lin(t, at - FALL, at) ** 2)


def ajar(t, at):
    """How far open the clip is (radians): it snaps shut as the ream lands, and rings."""
    late = max(t - at - SHUT, 0.0)
    ring = 0.05 * math.exp(-9 * late) * abs(math.sin(30 * late)) if late else 0.0
    return OPEN * (1 - lin(t, at, at + SHUT) ** 2) + ring


class Last:
    def __init__(self):
        dice, rows, tones, z = np.random.default_rng(9), [], [], 0.0
        while z < plan.LAST_TOP - 0.1:
            thick = min(dice.uniform(4.0, 6.5), plan.LAST_TOP - z)
            thick = plan.LAST_TOP - z if plan.LAST_TOP - z - thick < 3 else thick
            rows.append((*dice.uniform(-0.5, 0.5, 2), z + thick / 2, *(np.array(plan.LAST_SIZE) - dice.uniform(0, 1.2, 2)), thick - 0.25, dice.uniform(-0.015, 0.015)))
            tones.append(land.WHITE * dice.uniform(0.75, 1.0))
            z += thick
        kit.add(land.boxes("last_tower", rows, tones), (*plan.LAST, 0))
        self.ream = kit.add(land.boxes("last_ream", [(0, 0, plan.REAM / 2, *plan.LAST_SIZE, plan.REAM, 0.0)], [land.WHITE]))
        self._page()
        self._clip()
        a = np.linspace(0, 1, DRONES, endpoint=False)
        self._rim = self._edge(a)
        self._drones, self._dice = swarm.Cloud("k6_drones", DRONES, SIZE), np.random.default_rng(3).uniform(0, 1, (DRONES, 3))

    def _edge(self, a):
        """Points round the ream's rim."""
        w, d = plan.LAST_SIZE
        way = a * 2 * (w + d)
        x = np.interp(way, (0, w, w + d, 2 * w + d, 2 * w + 2 * d), (-w / 2, w / 2, w / 2, -w / 2, -w / 2))
        y = np.interp(way, (0, w, w + d, 2 * w + d, 2 * w + 2 * d), (-d / 2, -d / 2, d / 2, d / 2, -d / 2))
        return np.column_stack([x, y, np.full(len(a), plan.REAM + 0.3)])

    def _page(self):
        page = kit.add(paper.sheet(0))
        size = 24.0 / paper.PAGE[0]
        page.name, page.parent, page.scale = "last_page", self.ream, [size] * 3
        page.location = (0, -plan.LAST_SIZE[1] / 2 - 0.5, plan.REAM - size * paper.PAGE[1] / 2 - 1.5)

    def _clip(self):
        self.hinge = kit.add(None, (0, -plan.LAST_SIZE[1] / 2 - 0.9, plan.REAM + 0.2))
        self.hinge.parent = self.ream
        clip = props.paperclip(CLIP, kit.mat("#E8C27A", metal=1.0, rough=0.25, key="k6_clip"))
        clip.name, clip.parent, clip.rotation_euler, clip.location = "last_clip", self.hinge, (math.pi / 2, 0, 0), (0, 0, -CLIP * 0.42)
        top = Build().box((0, 0.6, 0.35), (CLIP * 0.2, 3.2, 0.5), kit.mat("#E8C27A", metal=1.0, rough=0.25, key="k6_clip")).obj("last_clip_bend")
        top.parent = self.hinge

    def show(self, t, at):
        over = drop(t, at)
        self.ream.location = (*plan.LAST, plan.LAST_TOP + over)
        self.hinge.rotation_euler = (-ajar(t, at), 0, 0)
        gone = max(t - (at - FALL), 0.0)
        away = self._rim * (1, 1, 0) / 18.0
        hold = plan.LAST_TOP + (HOVER if gone else over)
        spread = away * (14 * gone + 55 * gone ** 2)
        lift = np.column_stack([np.zeros((DRONES, 2)), (10 + 60 * self._dice[:, 0]) * gone ** 1.5])
        self._drones.move(self._rim + (*plan.LAST, hold) + spread + lift)
