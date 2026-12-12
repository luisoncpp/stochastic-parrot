"""Storyboard promises of G3-G4, checked on the pure paths. Run from blender/: python -m unittest discover tests"""

import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import drone_take as take  # noqa: E402
import probe  # noqa: E402

FRAMES = range(take.START, take.END)
BEATS = take.BEATS


def seen(point, frame):
    x, y, depth = take.project(point, frame)
    return depth > 0 and abs(x) < 0.95 and abs(y) < 0.95 and take.first_hit(point, frame) is None


class CameraTest(unittest.TestCase):
    def test_motion_stays_within_the_shot_design_limits(self):
        motion = probe.motion()
        self.assertLessEqual(motion["acceleration"].max(), 12.0)
        self.assertLessEqual(motion["turn"].max(), 90.0)
        self.assertLessEqual(motion["turn change"].max(), 250.0)

    def test_holds_until_the_eye_opens(self):
        start = take.camera_position(take.START)
        self.assertLess(np.linalg.norm(take.camera_position(BEATS["EYE_OPENS"] - 12) - start), 0.01)

    def test_never_enters_the_set_or_touches_the_hero(self):
        for frame in FRAMES:
            camera = take.camera_position(frame)
            for name, low, high, _ in take.BOXES:
                gap = np.linalg.norm(np.maximum(0, np.maximum(low - camera, camera - high)))
                self.assertGreater(gap, 0.2, f"{name} at f{frame}")
            self.assertGreater(np.linalg.norm(take.hero_position(frame) - camera), 0.6, f"hero at f{frame}")

    def test_no_swarm_drone_comes_near_the_lens(self):
        for frame in FRAMES:
            distance = np.linalg.norm(take.swarm_positions(frame) - take.camera_position(frame), axis=1).min()
            self.assertGreater(distance, 1.5, f"f{frame}")


class StoryTest(unittest.TestCase):
    def test_hero_is_on_the_right_third_while_the_professor_writes_on_the_left(self):
        for frame in range(take.START, BEATS["EYE_OPENS"]):
            self.assertTrue(0.15 < take.project(take.hero_position(frame), frame)[0] < 0.5)
            self.assertTrue(seen(take.part_position("professor_head", frame), frame))
            self.assertTrue(seen(take.part_position("paperclip", frame), frame) or frame < BEATS["CLIP_SLIDES"])

    def test_nothing_flies_before_every_drone_is_sung(self):
        for frame in range(take.START, BEATS["LIFT_OFF"]):
            self.assertEqual(take.swarm_airborne(frame).sum(), 0, f"f{frame}")
        self.assertGreater(take.swarm_airborne(BEATS["LIFT_OFF"] + 12).sum(), 100)

    def test_the_panel_is_seen_for_half_a_second(self):
        counts = [sum(seen(take.part_position(h, f), f) for h in take.PANEL_HEADS) for f in FRAMES]
        self.assertGreaterEqual(sum(count >= 3 for count in counts), 12)

    def test_the_moon_becomes_a_slit_in_the_gap_bar_then_shuts_on_the_chorus(self):
        self.assertGreater(take.eye_gap(BEATS["LIDS_GATHER"] - 12), 1.2)
        for frame in range(BEATS["EYE_LOOKS"] + 4, BEATS["EYE_SHUTS"] - 22):
            self.assertTrue(0.08 < take.eye_gap(frame) < 0.2, f"f{frame}")
        self.assertGreater(take.eye_gap(take.END - 6), 0.03, "shuts early")
        self.assertLessEqual(take.eye_gap(take.END - 1), 0.0)

    def test_the_open_part_of_the_moon_is_never_speckled(self):
        for frame in range(BEATS["LIFT_OFF"], take.END - 4):
            in_gap = take.drones_over_open_moon(frame)
            self.assertLessEqual(in_gap, 3, f"f{frame}")

    def test_the_eye_sits_centred_in_the_upper_half_and_unblocked(self):
        for frame in range(BEATS["EYE_LOOKS"], take.END):
            x, y, _ = take.project(take.MOON_CENTRE, frame)
            self.assertTrue(abs(x) < 0.05 and 0.2 < y < 0.45, f"f{frame}: {x:.2f}, {y:.2f}")
            self.assertIsNone(take.first_hit(take.MOON_CENTRE, frame))


class SwarmTest(unittest.TestCase):
    def test_drones_rise_from_the_whole_city_not_a_few_buildings(self):
        for frame in (3110, 3116, 3122, 3134):
            shown, launched = take.roofs_launched(frame)
            self.assertGreaterEqual(launched / shown, 0.9, f"f{frame}: {launched} of {shown} roofs")

    def test_enough_drones_are_big_enough_to_have_a_shape(self):
        for frame in range(3106, 3160, 3):
            pixels = take.drone_pixels(frame)
            self.assertGreaterEqual((pixels > 40).sum(), 5, f"near drones at f{frame}")
            self.assertGreaterEqual((pixels > 12).sum(), 60, f"mid drones at f{frame}")

    def test_no_drone_passes_through_a_building(self):
        for frame in range(BEATS["LIFT_OFF"], take.END, 3):
            drones = take.swarm_positions(frame)[take.swarm_airborne(frame)]
            for name, low, high, _ in take.BOXES:
                inside = np.all((drones > low) & (drones < high), axis=1).sum()
                self.assertEqual(inside, 0, f"{name} at f{frame}")


if __name__ == "__main__":
    unittest.main()
