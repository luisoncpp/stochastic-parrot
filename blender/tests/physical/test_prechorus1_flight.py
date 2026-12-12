"""What must hold physically in C5 and C6, the way down to the square, measured on the built shots. From blender/:

blender -b --factory-startup -P tests/physical/test_prechorus1_flight.py
"""

import os
import sys
import unittest

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opening  # noqa: E402
import test_prechorus1_take as take  # noqa: E402
from film.Private.landing import GROUND, SQUARE  # noqa: E402
from opening import frames_of, world  # noqa: E402


class C5(take.Shot, unittest.TestCase):
    name = "C5"

    def test_it_goes_on_from_c4(self):
        self.at(frames_of("C5")[0])
        here = take.eye()
        opening.opened("C4")(frames_of("C4")[-1] + 1)
        self.assertLess(np.linalg.norm(here - take.eye()), 1e-4)
        self.setUpClass()

    def test_the_square_stands_clear_of_the_street(self):
        """10 cm were not enough from the window: the street showed through it, and it popped in."""
        self.assertGreater(SQUARE - GROUND, 1.0)

    def test_he_leaps_on_dark(self):
        """His feet are on the ledge until the word, and off it within three frames of it."""
        heights = {}
        for frame in (1324, 1325, 1328, 1330):
            self.at(frame)
            heights[frame] = world.lowest(world.bird_parts("toe", "claw"))[2]
        self.assertLess(abs(heights[1324] - 0.3), 0.02)
        self.assertGreater(heights[1330], 0.45)

    def test_he_rises_before_he_falls(self):
        spots = []
        for frame in (1325, 1331, 1350):
            self.at(frame)
            spots.append(world.bird().matrix_world.translation.z)
        self.assertTrue(spots[1] > spots[0] + 0.25 and spots[2] < spots[0] - 2, spots)

    def test_he_clears_the_ledge_and_the_tower(self):
        for frame in range(1326, 1375, 3):
            self.at(frame)
            rooms = world.named(*take.ROOM)
            self.assertEqual(world.crossing(world.bird_parts(*take.BODY, "wings", "tail"), rooms), [], frame)

    def test_he_never_stops_or_jumps(self):
        speeds, before = [], None
        for frame in np.arange(1325, 1375, 1.0):
            self.at(float(frame))
            now = np.array(world.bird().matrix_world.translation)
            if before is not None:
                speeds.append(np.linalg.norm(now - before) * 24)
            before = now
        self.assertGreater(min(speeds), 1.0)
        self.assertLess(max(abs(b - a) for a, b in zip(speeds, speeds[1:])), 3.5)

    def test_he_stays_in_the_picture(self):
        for frame in range(1325, 1375, 4):
            self.at(frame)
            x, y, z = world.on_screen(world.centre(world.bird_parts("torso")[0]))
            self.assertTrue(0.15 < x < 0.85 and 0.1 < y < 0.9 and z > 0, (frame, x, y))

    def test_the_lens_is_clear(self):
        self.check_lens()

    def test_nothing_pops(self):
        self.at(frames_of(self.name)[0])
        self.check_surprises(tuple(part.name for part in world.bird().children_recursive))  # he falls faster than a leap


class C6(take.Shot, unittest.TestCase):
    name = "C6"

    def test_he_goes_on_falling_over_the_cut(self):
        self.at(1375)
        here = world.bird().matrix_world.translation.copy()
        opening.opened("C5")(1374)
        step = (here - world.bird().matrix_world.translation).length
        self.assertTrue(1.0 < step < 2.6, step)
        self.setUpClass()

    def test_he_lands_on_the_drop(self):
        """57.92 is frame 1390: in the air two frames before, on the ground at it and after."""
        self.at(1388)
        self.assertGreater(world.lowest(world.bird_parts("toe", "claw"))[2], SQUARE + 0.05)
        for frame in (1391, 1395, 1410, 1439):
            self.at(frame)
            self.assertLess(world.drop(opening.foot(), world.named("landing_square")), 0.02, frame)

    def test_his_wings_are_open_when_he_lands(self):
        self.at(1389)
        xs = world.points(world.bird_parts("wings"))[:, 0]
        self.assertGreater(xs.max() - xs.min(), 1.1)

    def test_nothing_of_him_is_in_the_ground(self):
        for frame in (1387, 1389, 1391, 1395, 1410, 1439):
            self.at(frame)
            self.assertGreater(world.points(world.bird_parts(*take.BODY, "wings", "tail"))[:, 2].min(), SQUARE - 0.03, frame)

    def test_his_face_is_seen(self):
        for frame in (1396, 1420, 1439):
            self.at(frame)
            rows = [world.on_screen(p) for p in world.points(world.bird_parts("skull", "beak_upper"))]
            self.assertTrue(all(0.02 < x < 0.98 and 0.02 < y < 0.98 for x, y, _ in rows), frame)

    def test_the_towers_lights_go_out_from_the_street_up(self):
        def lit():
            return sum(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value > 0.3
                       for m in bpy.data.materials if "tower_" in m.name)
        counts = []
        for frame in (1392, 1405, 1416, 1426, 1439):
            self.at(frame)
            counts.append(lit())
        self.assertEqual(counts, sorted(counts, reverse=True))
        self.assertTrue(counts[0] == 16 and counts[-1] == 0, counts)

    def test_the_lens_is_clear(self):
        self.check_lens()

    def test_nothing_pops(self):
        self.at(frames_of(self.name)[0])
        self.check_surprises(tuple(part.name for part in world.bird().children_recursive))  # he falls faster than a leap


if __name__ == "__main__":
    opening.run("prechorus1_flight")
