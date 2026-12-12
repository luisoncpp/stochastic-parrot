"""Clips of the film: they tile the film at shot edges and each holds whole shots. Run from blender/: python -m unittest tests.test_clips"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import clips  # noqa: E402

SHOTS = [(0, 100, "A1"), (100, 150, "A2"), (150, 400, "A3"), (400, 430, "A4"), (430, 500, "A5")]


class Tiling(unittest.TestCase):
    def test_contiguous_shots_give_the_film_length(self):
        self.assertEqual(clips.check_tiling(SHOTS), 500)

    def test_a_gap_is_refused(self):
        with self.assertRaises(SystemExit):
            clips.check_tiling([(0, 100, "A1"), (101, 150, "A2")])

    def test_an_overlap_is_refused(self):
        with self.assertRaises(SystemExit):
            clips.check_tiling([(0, 100, "A1"), (90, 150, "A2")])


class Grouping(unittest.TestCase):
    def test_clips_hold_whole_shots_in_order(self):
        cut = clips.group(SHOTS, 120)
        names = [name for clip in cut for name in clip["shots"]]
        self.assertEqual(names, [name for _, _, name in SHOTS])

    def test_clips_are_numbered_from_one_and_touch(self):
        cut = clips.group(SHOTS, 120)
        self.assertEqual([clip["index"] for clip in cut], [1, 2, 3])
        for before, after in zip(cut, cut[1:]):
            self.assertEqual(before["end"], after["first"])
        self.assertEqual((cut[0]["first"], cut[-1]["end"]), (0, 500))

    def test_a_clip_closes_once_it_reaches_the_target(self):
        cut = clips.group(SHOTS, 120)
        self.assertEqual([clip["shots"] for clip in cut], [["A1", "A2"], ["A3"], ["A4", "A5"]])

    def test_a_long_shot_is_never_split(self):
        cut = clips.group([(0, 1000, "A1")], 120)
        self.assertEqual([(clip["first"], clip["end"]) for clip in cut], [(0, 1000)])


if __name__ == "__main__":
    unittest.main()
