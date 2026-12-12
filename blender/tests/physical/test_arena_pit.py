"""The arena's numbers agree with the bridge's floor: blender -b --factory-startup -P tests/physical/test_arena_pit.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from film.Private import revolve  # noqa: E402
from film.Private.arena import plan  # noqa: E402


class Pit(unittest.TestCase):
    def test_same_pit(self):
        (x, y, z), radius = plan.PIT
        self.assertEqual((radius, -y, -z), (revolve.PIT, revolve.AHEAD, revolve.DEEP))

    def test_cage_fits(self):
        self.assertLess(plan.CAGE[1], plan.PIT[1])

    def test_rim_on_the_floor(self):
        self.assertGreater(plan.RIM[1], plan.PIT[0][1] + plan.PIT[1])


if __name__ == "__main__":
    unittest.main(argv=["x"], exit=False)
