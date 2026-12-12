"""The crowd's back (arena/Private/spine.py, numpy only): bending by nothing leaves a body as it is, and a little more bends it a little."""

import importlib.util
import os
import unittest

import numpy as np

_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "film", "Private", "arena", "Private", "spine.py")
_SPEC = importlib.util.spec_from_file_location("spine", _PATH)
spine = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(spine)

BACK = np.array([[0.0, -0.006, z] for z in (0.5, 0.88, 1.1, 1.38, 1.44, 1.7)])   # hips to the top of the head


class Bend(unittest.TestCase):
    def test_upright_back_keeps_its_length(self):
        spots, tip = spine.bend(BACK, 0.0)
        np.testing.assert_allclose(spots, BACK, atol=1e-6)
        self.assertAlmostEqual(tip, 0.0, places=5)

    def test_a_little_curl_moves_a_little(self):
        upright, _ = spine.bend(BACK, 0.0)
        slight, _ = spine.bend(BACK, 1e-3)
        self.assertLess(np.abs(slight - upright).max(), 2e-3)

    def test_a_gentle_curl_keeps_the_back_long(self):
        for curl in (0.0, 0.3):
            spots, _ = spine.bend(BACK, curl)
            self.assertAlmostEqual(np.linalg.norm(spots[-1] - spots[1]), 0.82, delta=0.02)


if __name__ == "__main__":
    unittest.main()
