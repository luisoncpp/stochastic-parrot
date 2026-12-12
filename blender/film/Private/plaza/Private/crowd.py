"""The crowd as clouds of instances: one for each look, pose and distance. Someone's pose changes by going to another cloud."""

import bpy
import numpy as np

from ... import finish, human, kit
from ...build import Build
from . import actors, models, plan

NEAR = 17.0                                                                    # rows nearer than this are modelled in full
AWAY = np.array([0.0, 0.0, -400.0])                                            # where a cloud keeps the points it isn't using
POSES = (("stand", 0.0), *(("kneel", lift) for lift in models.LIFTS))


class _Cloud:
    """Copies of one mesh, and of the form it holds."""

    def __init__(self, mesh, form, count):
        self._points = bpy.data.meshes.new("plaza_cloud")
        self._points.vertices.add(count)
        self.thing = kit.add(self._points)
        self.thing.instance_type, self.thing.show_instancer_for_render = "VERTS", False
        for data, place in ((mesh, None), form):
            part = kit.add(data)
            part.parent = self.thing
            if place:
                part.matrix_local = place

    def move(self, places):
        self._points.vertices.foreach_set("co", np.asarray(places, dtype=np.float32).ravel())
        self._points.update()


class Crowd:
    def __init__(self):
        spots, dice = plan.people(), np.random.default_rng(48)
        front = plan.is_front(spots)
        self._actors, spots = [actors.Actor(spot, k % 6) for k, spot in enumerate(spots[front])], spots[~front]
        self._share, self._late = plan.tick_share(spots), dice.uniform(0, 1, len(spots))
        self._spots, self._look = np.column_stack([spots, np.zeros(len(spots))]), dice.integers(0, 6, len(spots))
        self._drop = np.array([human.DROP["kneel"] * models.look_of(k).height for k in range(6)])[self._look]
        self._clouds = []
        for k in range(6):
            for pose, (stance, lift) in enumerate(POSES):
                for far, mesh in enumerate(models.person(k, stance, lift)):
                    rows = np.flatnonzero((self._look == k) & ((spots[:, 1] > NEAR) == bool(far)))
                    if len(rows):
                        self._clouds.append((_Cloud(mesh, models.form(k, stance, lift), len(rows)), pose, rows))

    def poses(self, t):
        """Which pose everyone is in, and how high they still are above it."""
        sunk, lifts = plan.sunk(t, self._late), plan.raised(t, self._share)
        pose = 1 + np.abs(lifts[:, None] - np.array(models.LIFTS)).argmin(axis=1)
        return np.where(sunk >= 1, 0, pose), np.where(sunk >= 1, 0.0, sunk * self._drop)

    def show(self, t):
        for actor in self._actors:
            actor.show(t)
        pose, high = self.poses(t)
        places = self._spots + np.column_stack([np.zeros((len(high), 2)), high])
        for cloud, which, rows in self._clouds:
            cloud.move(np.where((pose[rows] == which)[:, None], places[rows], AWAY))


def paving():
    """Flags over the square and the avenue, so no painted car drives through anybody."""
    shape, pale, dark = Build(), finish.plaster("#565060"), finish.plaster("#444050")
    for x in range(-17, 17):
        for y in range(-4, 66):
            middle = ((x + 0.5 * (y % 2)) * 3.0, y * 3.0 + 1.5)
            if middle[1] < 64 or abs(middle[0]) < 10.6:
                shape.box((*middle, 0.0), (2.96, 2.96, 0.06), pale if (3 * x + y) % 5 else dark)
    joints = kit.mat("#0E0D14", rough=0.4)
    shape.box((0, 31.5, -0.02), (108, 72, 0.06), joints).box((0, 132, -0.02), (24, 140, 0.06), joints)
    shape.obj("plaza_floor")
