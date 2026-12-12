"""J3: his feet are on the ring at each landing and between hops, and the tail drags over the edges without going into them."""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import opening  # noqa: E402
import world
from film.Private import j34_climb
from film.Private.arena import plan
from film.Private.clock import FPS
from film.Private.tempo5 import J3, J4, beat


def ground(spot):
    far = math.hypot(spot[0], spot[1])
    return max((high for radius, _, high in plan.RINGS if far <= radius), default=0.0)


class Climb(opening.Shot, unittest.TestCase):
    name = "J3"

    def test_feet_on_the_tread_at_each_landing(self):
        for k in j34_climb.LANDS[1:]:
            for ahead in (0.0, 0.2, 0.36):
                t = beat(k + ahead)
                if t >= J4:
                    continue
                self.at(t * FPS)
                feet = world.points(world.bird_parts("toe_", "claw_"))
                lowest = feet[:, 2].min()
                heel = feet[feet[:, 2] < lowest + 0.006]
                for spot in heel:
                    self.assertLess(abs(spot[2] - ground(spot)), 0.012, f"beat {k + ahead}: {spot}")

    def test_the_dais_is_where_the_plan_says(self):
        self.at(beat(316.2) * FPS)
        spot = j34_climb.tread(4)
        self.assertLess(world.drop(spot, [o for o in world.meshes() if o.name.startswith(("ring", "dais", "step"))]), 0.005)

    def test_tail_stays_out_of_the_rings_and_near_them(self):
        near = 0
        for frame in range(math.ceil(J3 * FPS), int(J4 * FPS)):
            self.at(frame)
            tail = world.points([o for o in world.bird_parts("tail")])
            gap = min(z - ground((x, y)) for x, y, z in tail[::3])
            self.assertGreater(gap, -0.008, f"frame {frame}")
            near += gap < 0.03
        self.assertGreater(near, 12)


if __name__ == "__main__":
    opening.run("test_j3")
