"""F8's pundits (film/Private/panel.py, no bpy): turns between speakers are long, eased and never in sync."""

import importlib.util
import os
import unittest

_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "film", "Private", "panel.py")
_SPEC = importlib.util.spec_from_file_location("panel", _PATH)
panel = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(panel)

FRAME = 1 / 10.1          # beats a frame (verse 2: 0.4209 s a beat at 24 fps)
SHOT = 7.3                # F8's length in beats
LAG = 0.12                # the longest lag monitor.show asks for


def _frames():
    return [n * FRAME for n in range(int(SHOT / FRAME) + 1)]


class Turns(unittest.TestCase):
    def test_each_move_takes_at_least_nine_frames(self):
        for k in range(1, len(panel.TURNS)):
            for i in range(3):
                self.assertGreaterEqual(panel.timing(k, i)[1] / FRAME, 9)

    def test_the_three_never_start_together(self):
        for k in range(1, len(panel.TURNS)):
            starts = {round(panel.timing(k, i)[0], 3) for i in range(3)}
            self.assertEqual(len(starts), 3)

    def test_durations_differ(self):
        for k in range(1, len(panel.TURNS)):
            self.assertGreater(len({panel.timing(k, i)[1] for i in range(3)}), 1)

    def test_a_move_ends_before_the_next_change_and_the_cut(self):
        ends = [t for t, _ in panel.TURNS[1:]] + [SHOT]
        for k in range(1, len(panel.TURNS)):
            for i in range(3):
                delay, length = panel.timing(k, i)
                self.assertLess(panel.TURNS[k][0] + delay + length + LAG, ends[k] - 0.3)

    def test_no_snap_from_frame_to_frame(self):
        for i in range(3):
            for lag in (0.0, LAG):
                steps = zip(_frames(), _frames()[1:])
                jumps = [abs(panel.state(b, i, lag)[1] - panel.state(a, i, lag)[1]) for a, b in steps]
                self.assertLess(max(jumps), 0.3)         # a head turns at most about 17 degrees a frame

    def test_ease_is_flat_at_the_ends_and_overshoots_a_little(self):
        self.assertAlmostEqual(panel.back(0.0), 0.0)
        self.assertAlmostEqual(panel.back(1.0), 1.0)
        self.assertLess(abs(panel.back(0.02)), 0.01)
        values = [panel.back(n / 200) for n in range(201)]
        self.assertLess(max(values), 1.06)
        self.assertGreater(min(values), -0.06)
        self.assertLess(min(values), 0.0)            # anticipation

    def test_held_poses_are_whole(self):
        for i in range(3):
            word, _ = panel.state(4.45, i, LAG)
            self.assertAlmostEqual(word, float(i == 2))

    def test_jab_wraps_without_a_step(self):
        values = [panel.jab(n * FRAME / 4, 1) for n in range(int(SHOT / FRAME * 4))]
        self.assertLess(max(abs(b - a) for a, b in zip(values, values[1:])), 0.45)


if __name__ == "__main__":
    unittest.main()
