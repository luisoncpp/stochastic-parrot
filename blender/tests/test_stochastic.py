"""Storyboard promises about the bird, checked on its plain data. Run from blender/: python -m unittest discover tests"""

import dataclasses
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import stochastic  # noqa: E402
from stochastic.Private import feather_mesh, palette  # noqa: E402

UPRIGHT = stochastic.POSES["upright"]


def posed(**changes):
    return dataclasses.replace(UPRIGHT, **changes)


def flat(pose):
    return [feather for group in stochastic.anatomy(pose)[0].values() for feather in group]


def points(pose):
    return feather_mesh.build(flat(pose))[0]


def points_of(feathers):
    return feather_mesh.build(feathers)[0]


def solid(pose, name):
    return next(s for s in stochastic.anatomy(pose)[1] if s.name == name)


def skull_top(pose):
    skull = solid(pose, "skull")
    return skull.centre[2] + abs(skull.axes[2]).max()


class StoryboardTest(unittest.TestCase):
    """Sizes are the film's: what the model measures, times SCALE."""

    def test_hunched_is_34_cm(self):
        self.assertAlmostEqual(skull_top(stochastic.POSES["hunched"]) * stochastic.SCALE, 0.34, delta=0.01)

    def test_upright_is_half_a_metre_with_the_head_below_the_crest(self):
        self.assertLess(skull_top(UPRIGHT) * stochastic.SCALE, 0.5)
        self.assertGreater(points(posed(crest=0.0))[:, 2].max() * stochastic.SCALE, 0.48)

    def test_full_span_is_a_big_parrots(self):
        across = points(posed(fold=0.0))[:, 0] * stochastic.SCALE
        self.assertAlmostEqual(across.max() - across.min(), 1.33, delta=0.05)

    def test_shut_wings_hide_the_span(self):
        across = points(UPRIGHT)[:, 0]
        self.assertLess(across.max() - across.min(), 1.0)

    def test_growth_is_posture_not_scale(self):
        small, grown = (solid(pose, "skull") for pose in (stochastic.POSES["hunched"], UPRIGHT))
        np.testing.assert_allclose(np.linalg.det(small.axes), np.linalg.det(grown.axes))
        np.testing.assert_allclose(*[[f.length for f in flat(posed(posture=p))] for p in (0.0, 1.0)])

    def test_the_tail_drags(self):
        for name in ("hunched", "upright"):
            feathers = stochastic.anatomy(stochastic.POSES[name])[0]["tail"]
            longest = max(feathers, key=lambda feather: feather.length)
            self.assertLess(feather_mesh.build([longest])[0][-1, 2], 0.08, name)

    def test_a_held_tail_hangs_straight(self):
        """Held a tail's length off the floor nothing bends it flat: the quills stay straight, aimed down by tail_lift alone."""
        feathers = stochastic.anatomy(posed(posture=0.85, floor=1.5, tail_lift=-1.0))[0]["tail"]
        self.assertLess(max(f.curl for f in feathers), 0.06)
        longest = max(feathers, key=lambda feather: feather.length)
        drop = longest.root[2] - feather_mesh.build([longest])[0][:, 2].min()
        self.assertGreater(drop, 0.8 * longest.length)

    def test_nothing_goes_through_the_floor(self):
        for name, pose in stochastic.POSES.items():
            self.assertGreaterEqual(points(pose)[:, 2].min(), 0.0, name)

    def test_the_crest_rises(self):
        heights = [points(posed(crest=c))[:, 2].max() for c in (0.0, 0.5, 1.0)]
        self.assertEqual(heights, sorted(heights))


class FaceTest(unittest.TestCase):
    def brows(self, **changes):
        head = stochastic.anatomy(dataclasses.replace(stochastic.POSES["hunched"], **changes))[0]["head"]
        return points_of([f for f in head if f.length > 0.1 and f.tone == "mask"])

    def test_the_brows_stand_off_his_head_with_the_menace(self):
        flat_ones, raised = self.brows(brow=0.0), self.brows(brow=1.0)
        self.assertEqual(flat_ones.shape, raised.shape)
        centre = solid(stochastic.POSES["hunched"], "skull").centre
        low, high = (np.linalg.norm(spots - centre, axis=1).max() for spots in (flat_ones, raised))
        self.assertGreater(high - low, 0.02)

    def test_he_looks_harmless_until_c2(self):
        for name in ("meek", "writing", "medal"):
            self.assertEqual(stochastic.POSES[name].brow, 0.0, name)

    def test_nothing_covers_his_face(self):
        for name, pose in stochastic.POSES.items():
            self.assertFalse({"mask", "blindfold"} & set(pose.wear), name)


class AnimationTest(unittest.TestCase):
    """The bird is rebuilt every frame, so feathers may not appear, vanish, jump or shimmer between poses."""

    def assert_smooth(self, field, limit):
        values = np.linspace(0, 1, 11)
        for value in values[:-1]:
            before, after = points(posed(**{field: value})), points(posed(**{field: value + 0.01}))
            self.assertEqual(before.shape, after.shape)
            moved = np.linalg.norm(after - before, axis=1).max()
            self.assertLess(moved, limit, f"{field} at {value:.1f}")

    def test_the_fold_is_continuous(self):
        self.assert_smooth("fold", 0.12)

    def test_the_posture_is_continuous(self):
        self.assert_smooth("posture", 0.06)

    def test_the_crest_is_continuous(self):
        self.assert_smooth("crest", 0.02)

    def test_every_pose_has_the_same_feathers(self):
        kinds = [[(f.kind, f.tone) for f in flat(pose)] for pose in stochastic.POSES.values()]
        for other in kinds[1:]:
            self.assertEqual(kinds[0], other)

    def test_the_same_pose_gives_the_same_bird(self):
        np.testing.assert_array_equal(points(UPRIGHT), points(UPRIGHT))


class FeatherTest(unittest.TestCase):
    def test_the_svg_has_every_feather_kind(self):
        self.assertLessEqual({f.kind for f in flat(UPRIGHT)}, set(feather_mesh.OUTLINES))

    def test_every_tone_is_in_the_palette(self):
        self.assertLessEqual({f.tone for f in flat(UPRIGHT)}, set(palette.TONES))

    def test_no_feather_lies_over_an_eye(self):
        for brow in (0.0, 0.5, 1.0):
            pose = posed(brow=brow)
            spots = points_of(stochastic.anatomy(pose)[0]["head"])
            for side in (1, -1):
                eye = solid(pose, f"eye_{side}")
                out = eye.centre + eye.axes[:, 1]
                self.assertGreater(np.linalg.norm(spots - out, axis=1).min(), 0.015, brow)


if __name__ == "__main__":
    unittest.main()
