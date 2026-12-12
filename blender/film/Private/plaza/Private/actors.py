"""The front of the crowd: people who mutter, look about and blink, where the instances behind them can't. They stand, hold and kneel as those do."""

import math

from mathutils import Vector

from ... import human, kit, people
from ...clock import seg
from ...tempo4 import KNEES
from . import models, plan


class Actor:
    def __init__(self, spot, look):
        """spot: the ground under them. look: index of the panel."""
        self._spot, self._look, self._seed = Vector((*spot, 0.0)), models.look_of(look), 2.1 * spot[0] + spot[1]
        self.person = people.Person(look)
        self.person.style = self._look
        for thing, mesh in ((self.person.body, human.body(self._look, "stand")), *zip(self.person.arms, [human.upper(self._look)] * 2), *zip(self.person.fores, [human.fore(self._look)] * 2)):
            thing.data = mesh
        mesh, place = models.form(look, "stand", 0.0)
        self.form = kit.add(mesh)
        self.form.name, self.form.parent, self.form.matrix_local = "actor_form", self.person.root, place
        self.form.scale = [1, 1, 1]
        self.form.location = models.board_at(0.0)[0]

    def show(self, t):
        person, sunk = self.person, float(plan.sunk(t, 0.5 + 0.5 * math.sin(self._seed)))
        down = sunk < 1
        person.body.data = human.body(self._look, "kneel" if down else "stand")
        person.drop = human.DROP["kneel" if down else "stand"]
        person.put(self._spot + Vector((0, 0, sunk * human.DROP["kneel"] * self._look.height if down else 0)), 0.0)
        for side, (_, wrist, way, palm) in enumerate(models.grips(self._look, 0.0).values()):
            person.bend(side, wrist, {"way": way, "pole": Vector((people.SIDES[side], 0.15, -0.7)), "palm": palm, "hand": "board"})
        s, calm = self._seed, 1 - seg(t, KNEES, KNEES + 0.4)
        person.look(0.16 * math.sin(1.3 * t + s) * calm, -0.22 + 0.05 * math.sin(1.9 * t + 2 * s)).glance(0.4 * math.sin(0.9 * t + s) * calm, 0.45)
        person.mood(0.35 + 0.2 * math.sin(1.1 * t + s), 0.1).speak(max(math.sin(9 * t + 3 * s) * math.sin(2.3 * t + s), 0) * calm * 0.7)
