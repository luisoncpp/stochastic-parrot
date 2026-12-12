"""His size and his face in the intro, measured on the built shots. From blender/:

blender -b --factory-startup -P tests/physical/test_intro_bird.py
"""

import os
import sys
import unittest
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(os.path.dirname(HERE))]
sys.dont_write_bytecode = True

import world  # noqa: E402
from opening import foot, opened, run  # noqa: E402


def height():
    """From the soles to the top of the skull, in metres."""
    return float(world.points(world.bird_parts("skull"))[:, 2].max() - foot()[2])


class Size(unittest.TestCase):
    def test_he_is_a_real_parrots_size(self):
        for name, frame in (("A1", 60), ("A2", 150), ("A4", 270)):
            opened(name)(frame)
            self.assertTrue(0.28 < height() < 0.5, f"{name}: {height():.2f} m")

    def test_his_face_is_seen_up_close_and_bare(self):
        opened("A2")(138)
        rows = [world.on_screen(p) for p in world.points(world.bird_parts("skull"))]
        self.assertGreater(max(y for _, y, _ in rows) - min(y for _, y, _ in rows), 0.3)
        self.assertEqual(world.named("mask", "blindfold"), [])

    def test_he_still_reads_from_the_back_rows(self):
        opened("A2")(205)
        rows = [world.on_screen(p) for p in world.points(world.bird_parts("skull", "body", "toe", "wings", "head"))[::5]]
        self.assertGreater(max(y for _, y, _ in rows) - min(y for _, y, _ in rows), 0.04)
        self.assertTrue(all(0 < x < 0.5 and 0 < y < 0.6 for x, y, _ in rows))

    def test_no_bare_neck_shows_in_the_close_ups(self):
        at = opened("A2")
        for frame in (104, 126, 138):
            at(frame)
            bare = [spot for spot in product(range(80), range(45)) if world.first_hit(spot[0] / 80, spot[1] / 45) == "torso"]
            self.assertLess(len(bare), 5, f"{frame} {bare}")


run("intro_bird")
