"""The thumbnail's chalked title: on the slate, above the bench, and its picture as big as its patch says.

Run from blender/: python -m unittest tests.test_thumbnail
"""

import json
import os
import struct
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BENCH = 1.0  # writing.BENCH: the top he stands on


def _read(*names):
    with open(os.path.join(ROOT, *names), encoding="utf-8") as source:
        return json.load(source)


def _png_size(path):
    with open(path, "rb") as image:
        head = image.read(24)
    return struct.unpack(">II", head[16:24])


class TitlePatch(unittest.TestCase):
    def setUp(self):
        self.patch = _read("video", "src", "thumbnail", "patch.json")
        self.board = _read("video", "src", "board", "drawing.json")

    def test_the_patch_lies_on_the_slate(self):
        (cx, cz), (wide, tall) = self.board["centre"], self.board["size"]
        (x, z), (w, h) = self.patch["low"], self.patch["size"]
        self.assertGreaterEqual(x, cx - wide / 2)
        self.assertLessEqual(x + w, cx + wide / 2)
        self.assertGreaterEqual(z, cz - tall / 2)
        self.assertLessEqual(z + h, cz + tall / 2)

    def test_the_title_is_above_the_bench(self):
        self.assertGreater(self.patch["low"][1], BENCH)

    def test_the_picture_matches_the_patch(self):
        path = os.path.join(ROOT, "blender", "textures", "thumbnail", "title.png")
        if not os.path.exists(path):
            self.skipTest("render it: npx remotion still src/index.ts ThumbnailBoard (see render_thumbnail.py)")
        wanted = tuple(round(side * self.patch["density"]) for side in self.patch["size"])
        self.assertEqual(_png_size(path), wanted)


if __name__ == "__main__":
    unittest.main()
