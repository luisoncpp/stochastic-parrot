"""The bird's array paths give what the one-at-a-time paths give. Run from blender/: python -m unittest discover tests"""

import dataclasses
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import stochastic  # noqa: E402
from stochastic.Private import feather_mesh  # noqa: E402
from stochastic.Private.body import Body  # noqa: E402

POSE = dataclasses.replace(stochastic.POSES["upright"], fold=0.4, crouch=0.3, breath=0.6)


class TorsoFrames(unittest.TestCase):
    def test_frames_match_frame(self):
        body, spots = Body(POSE), np.random.default_rng(3).uniform([0, -np.pi], [1, np.pi], (200, 2))
        points, downs, outs = body.frames(spots[:, 0], spots[:, 1])
        for k, (u, theta) in enumerate(spots):
            for many, one in zip((points[k], downs[k], outs[k]), body.frame(u, theta)):
                np.testing.assert_allclose(many, one, rtol=0, atol=1e-12)

    def test_frames_reach_both_ends(self):
        body = Body(POSE)
        ends = body.frames(np.array([0.0, 1.0]), np.array([0.3, 2.0]))[0]
        np.testing.assert_allclose(ends[0], body.surface(0.0, 0.3), rtol=0, atol=1e-12)
        np.testing.assert_allclose(ends[1], body.surface(1.0, 2.0), rtol=0, atol=1e-12)


class FeatherMesh(unittest.TestCase):
    def test_whole_build_is_the_feathers_built_one_by_one(self):
        """Feathers of every outline, both row counts and both flips, mixed in one call, stay in their own order."""
        groups = stochastic.anatomy(POSE)[0]
        feathers = [f for name in ("wings", "tail", "head", "body") for f in groups[name][::7]]
        self.assertGreater(len({(f.kind, f.length < 0.25, f.flip) for f in feathers}), 4)
        points, faces, uv, owners = feather_mesh.build(feathers)
        start = 0
        for i, feather in enumerate(feathers):
            one = feather_mesh.build([feather])
            span = slice(start, start + len(one[0]))
            np.testing.assert_array_equal(points[span], one[0])
            np.testing.assert_array_equal(uv[span], one[2])
            self.assertTrue((owners[span] == i).all())
            start += len(one[0])
        self.assertEqual(start, len(points))
        self.assertEqual(faces.max(), len(points) - 1)


if __name__ == "__main__":
    unittest.main()
