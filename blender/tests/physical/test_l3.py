"""L3: the line is only where the chalk has been, the box is shut at CLOSE, the leg is a leg."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import opening  # noqa: E402
import unittest

from film.Private import l3_glass, l3_plan as plan, shots_l3
from film.Private.tempo5 import CLOSE
from mathutils import Vector
from stochastic import SCALE, Pose, chalk_tip
from film.Private import writing

made = []


class Glass(l3_glass.Glass):
    def __init__(self):
        super().__init__()
        made.append(self)


shots_l3.l3_glass.Glass = Glass
SPAN = range(5512, 5548)


class L3(opening.Shot, unittest.TestCase):
    name = "L3"

    def tip(self, t):
        fields = plan.pose(t)
        fields.pop("base")
        return Vector(writing.seen((plan.ROOT, plan.YAW), chalk_tip(Pose(**fields))))

    def test_line_ends_at_the_tip(self):
        for frame in SPAN:
            self.at(frame)
            drawing = [k for k, v in enumerate(made[-1].ends()) if v > 0]
            if not drawing or frame / 24 > CLOSE:
                continue
            k, end = drawing[-1], made[-1].ends()[drawing[-1]]
            (x0, z0), (x1, z1) = plan.corner(k), plan.corner(k + 1)
            share = end / (abs(x1 - x0) + abs(z1 - z0))
            spot = Vector((x0 + (x1 - x0) * share, plan.FACE, z0 + (z1 - z0) * share))
            self.assertLess((self.tip(frame / 24) - spot).length, 0.002, frame)

    def test_box_is_shut_at_close(self):
        self.assertLess(min(plan.drawn(CLOSE - 0.1)), 1.0)
        self.assertEqual(plan.drawn(CLOSE), [1.0] * 4)

    def test_pane(self):
        cage = [o for o in opening.bpy.data.objects if "pane" in o.name or "glass" in o.name]
        print("PANE", [(o.name, [tuple(round(v, 3) for v in (o.matrix_world @ Vector(c))) for c in (o.bound_box[0], o.bound_box[6])]) for o in cage])

    def test_leg(self):
        self.check_leg(5513, 5517, 5524, 5534, 5543, 5547)


opening.run("test_l3")
