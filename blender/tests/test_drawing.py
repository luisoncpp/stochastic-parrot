"""The curves of A1: Remotion's copy matches Blender's, and the chalk is where the line ends. Run from blender/: python -m unittest tests.test_drawing"""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import export_drawing  # noqa: E402

drawing = export_drawing.load("drawing")
scribble = export_drawing.load("scribble")
lights = export_drawing.load("lights")


class Drawing(unittest.TestCase):
    def test_remotion_has_the_same_drawing(self):
        for name, module in (("drawing", drawing), ("scribble", scribble), ("lights", lights)):
            with open(export_drawing.TARGETS[name], encoding="utf-8") as copy:
                self.assertEqual(json.load(copy), json.loads(json.dumps(module.export())), name)

    def test_the_chalk_is_at_the_end_of_the_line_while_it_draws(self):
        for t, i in ((0.4, 0), (0.9, 0), (1.8, 1), (2.4, 1)):
            x, z, off = drawing.tip(t)
            self.assertEqual(off, 0.0)
            self.assertAlmostEqual((x, z), drawing._at(drawing.CURVES[i], drawing.shares(t)[i]))

    def test_the_chalk_never_jumps(self):
        tips = [drawing.tip(f / 240) for f in range(int(drawing.END * 240))]
        self.assertLess(max(abs(a - b) for p, q in zip(tips, tips[1:]) for a, b in zip(p, q)), 0.02)

    def test_it_touches_the_board_on_the_tap(self):
        self.assertAlmostEqual(drawing.tip(drawing.TAP)[2], 0.0, places=3)
        self.assertGreater(drawing.tip(drawing.TAP - 0.1)[2], 0.02 * drawing.SCALE)
        self.assertEqual(drawing.tip(drawing.TAP)[:2], drawing.STOP)


class Scribble(unittest.TestCase):
    def test_the_chalk_is_at_the_end_of_the_line_while_it_draws(self):
        for i, (spots, start, end) in list(enumerate(scribble.STROKES))[scribble.DONE:]:
            t = (start + end) / 2
            x, z, off = scribble.tip(t)
            self.assertEqual(off, 0.0)
            self.assertLess(abs(x - scribble.along(spots, scribble.shares(t)[i])[0]), 1e-9)

    def test_the_chalk_never_jumps(self):
        tips = [scribble.tip(f / 240) for f in range(scribble.START * 10, scribble.LAST * 10)]
        self.assertLess(max(abs(a - b) for p, q in zip(tips, tips[1:]) for a, b in zip(p, q)), 0.02)

    def test_it_stays_inside_its_picture(self):
        (x, z), (wide, tall) = scribble.PATCH
        for spots, _, _ in scribble.STROKES:
            self.assertTrue(all(x < a < x + wide and z < b < z + tall for a, b in spots))


if __name__ == "__main__":
    unittest.main()
