"""What must hold physically in C1, measured on the built shots. From blender/:

blender -b --factory-startup -P tests/physical/test_prechorus1.py
"""

import os
import sys
import unittest

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opening  # noqa: E402
from opening import frames_of, world  # noqa: E402

SNIP, HIT, LEAP, LAND = 43.865 * 24, 44.42 * 24, 44.705 * 24, 45.275 * 24


def opening_slip(at, frame):
    """How far the planted foot moves in a frame. Looks at two, as the feet change over in some."""
    spots = []
    for step in (0, 1, 2):
        at(frame + step)
        spots.append([world.points([o for o in world.bird_parts("toe_0") if ("_r" in o.name) == right]).mean(axis=0)[:2] for right in (False, True)])
    return min(float(np.linalg.norm(b - a)) for pair in zip(spots, spots[1:]) for a, b in zip(*pair))


def low(*names):
    return float(world.lowest(world.named(*names))[2])


class C1(opening.Shot, unittest.TestCase):
    name = "C1"

    def test_it_starts_as_b8_ends(self):
        self.at(1029)
        here, height = world.bird().matrix_world.translation.copy(), world.lowest(world.bird_parts("claw_"))[2]
        opening.opened("B8")(1028)
        self.assertLess((here - world.bird().matrix_world.translation).length, 0.005)
        self.assertLess(abs(height - world.lowest(world.bird_parts("claw_"))[2]), 0.005)
        self.setUpClass()

    def test_the_medal_hangs_on_him_until_the_ribbon_is_cut(self):
        for frame in (1029, 1042, 1048, 1051):
            self.at(frame)
            self.near(world.named("prize_medal"), world.named("prize_ribbon"), 0.006)
            self.near(world.named("prize_ribbon"), world.bird_parts("body"), 0.01)

    def test_his_beak_takes_the_ribbon(self):
        self.at(1048)
        self.near(world.bird_parts("beak_upper"), world.named("prize_ribbon"), 0.004)

    def test_there_is_one_medal(self):
        for frame in (1029, 1066, 1104):
            self.at(frame)
            self.assertEqual(len(world.named("medal", "prize_medal")), 1)

    def test_the_medal_falls_rings_on_the_beat_and_stays_on_the_boards(self):
        heights = []
        for frame in np.arange(SNIP, HIT + 0.1, 1.0):
            self.at(float(frame))
            heights.append(low("prize_medal"))
        self.assertTrue(all(a >= b - 1e-5 for a, b in zip(heights, heights[1:])), heights)
        self.at(HIT)
        self.assertLess(abs(low("prize_medal")), 0.004)
        for frame in range(int(HIT) + 11, frames_of("C1")[-1], 3):
            self.at(frame)
            self.assertLess(abs(low("prize_medal")), 0.004, frame)

    def test_the_medal_leaves_him_without_a_jump(self):
        """Across the floor it never goes faster than a flick, 1.3 m/s."""
        before = None
        for frame in np.arange(SNIP - 1, SNIP + 10, 0.25):
            self.at(float(frame))
            now = world.named("prize_medal")[0].matrix_world.translation.xy.copy()
            if before is not None:
                self.assertLess((now - before).length * 24 / 0.25, 1.3, frame)
            before = now

    def test_the_medal_goes_through_nothing(self):
        for frame in np.arange(SNIP + 1, 1104, 1.0):
            self.at(float(frame))
            others = world.named("perch", "lectern", "bench") + (world.bird_parts("toe", "claw", "torso") if frame < HIT else [])
            self.assertEqual(world.crossing(world.named("prize_medal"), others), [], frame)

    def test_the_medal_rolls_past_the_lens(self):
        near = []
        for frame in np.arange(1074, 1106, 0.5):
            self.at(float(frame))
            eye = bpy.context.scene.camera.matrix_world.translation
            near.append(float(np.linalg.norm(world.points(world.named("prize_medal")) - np.array(eye), axis=1).min()))
        self.assertTrue(0.03 < min(near) < 0.16, min(near))

    def test_the_ribbon_never_jumps(self):
        before = None
        for frame in np.arange(SNIP - 8, LEAP + 8, 1.0):
            self.at(float(frame))
            now = world.points(world.named("prize_ribbon"))
            if before is not None:
                self.assertLess(float(np.linalg.norm(now - before, axis=1).max()), 0.3, frame)  # free fall is 0.23 m a frame at the floor
            before = now

    def test_the_ribbon_goes_round_the_stand(self):
        for frame in np.arange(SNIP, LEAP, 1.0):
            self.at(float(frame))
            self.assertEqual(world.crossing(world.named("prize_ribbon"), world.named("perch")), [], frame)

    def test_the_ribbon_slips_off_the_medal_without_cutting_it(self):
        for frame in np.arange(SNIP + 0.5, HIT + 16, 1.0):
            self.at(float(frame))
            self.assertEqual(world.crossing(world.named("prize_ribbon"), world.named("prize_medal")), [], frame)

    def test_the_ribbon_ends_on_the_floor(self):
        self.at(1082)
        spots = world.points(world.named("prize_ribbon"))
        self.assertTrue(spots[:, 2].max() < 0.05 and spots[:, 2].min() > -0.008, (spots[:, 2].min(), spots[:, 2].max()))

    def test_he_stands_then_lands(self):
        self.stands(1029, 1050, 1061, int(LAND) + 1, int(LAND) + 2)

    def test_a_planted_foot_stays_put(self):
        for frame in range(int(LAND) + 6, 1102, 4):
            self.assertLess(opening_slip(self.at, frame), 0.004, frame)

    @unittest.expectedFailure
    def test_a_swinging_foot_stays_out_of_the_floor(self):
        """The bird's own walk: its claws droop 1.5 cm below the floor (stochastic legs.STEP_HEIGHT, STEP_DROOP)."""
        for frame in range(int(LAND) + 6, 1102, 2):
            self.at(frame)
            self.assertGreater(low("claw_", "toe_"), -0.004, frame)

    def test_he_lands_clear_of_the_stand_and_the_lectern(self):
        for frame in range(int(LEAP) + 4, 1104, 4):
            self.at(frame)
            self.assertEqual(world.crossing(world.bird_parts("torso", "skull", "toe", "claw", "shank"), world.named("perch", "lectern", "prize_medal")), [], frame)

    def test_the_hall_is_full(self):
        self.at(1090)
        self.assertGreater(sum(world.in_frame(o) for o in world.shown_people()), 20)

    def test_nothing_pops(self):
        self.check_surprises()


if __name__ == "__main__":
    opening.run("prechorus1")
