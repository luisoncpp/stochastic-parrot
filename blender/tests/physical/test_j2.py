"""What must hold physically in J2. From blender/: blender -b --factory-startup -P tests/physical/test_j2.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import opening  # noqa: E402
from film.Private import j12, shots_j2, tempo5  # noqa: E402
from mathutils import Vector  # noqa: E402

MARGIN = 0.06                                     # what must stay free round the lens


class J2(opening.Shot, unittest.TestCase):
    name = "J2"

    def test_nothing_comes_near_the_lens(self):
        """Six ways round the lens, every third of a frame until it is up; then every fourth frame, at every height it has."""
        first, end = opening.frames_of("J2")[0], opening.frames_of("J2")[-1]
        times = [first + k / 3 for k in range(36)] + list(range(first + 12, end, 4))
        ways = [Vector(w).normalized() for w in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (1, 1, 0), (1, -1, 0), (-1, 1, 0), (-1, -1, 0))]
        for frame in times:
            self.at(frame)
            scene = bpy.context.scene
            eye, graph = scene.camera.matrix_world.translation, bpy.context.evaluated_depsgraph_get()
            for way in ways:
                hit, spot, _, _, thing, _ = scene.ray_cast(graph, eye, way, distance=MARGIN)
                self.assertFalse(hit, f"{frame}: {thing and thing.name}")

    def test_it_leaves_in_the_middle_of_the_gap(self):
        class Cage:
            def bar(self, k):
                a = np.radians(11.25 * k)
                return tuple(Vector((*(j12.CENTRE + Vector((1.2 * np.cos(a), 1.2 * np.sin(a), 0)))[:2], z)) for z in (-1.7, 0.58))
        out = j12.way_out(Cage())
        for k in range(60):
            t = tempo5.J2 + 0.006 * k
            spot = shots_j2.eye(out, t) - j12.CENTRE
            share = np.hypot(spot.x, spot.y)
            if 1.1 < share < 1.3:
                gap = min((spot - (Cage().bar(b)[0] - j12.CENTRE)).to_2d().length for b in range(32))
                self.assertGreater(gap, 0.1, t)

    def test_the_lens_never_stops_or_goes_back(self):
        out, before = Vector((0.5, -0.86, 0)), 0.0
        for k in range(77):
            spot = shots_j2.eye(out, tempo5.J2 + k / 24)
            self.assertGreater(-spot.y, before, k)
            before = -spot.y

    def test_every_hand_goes_up_on_the_word(self):
        up, down = shots_j2.hands(tempo5.UP + 0.05), shots_j2.hands(tempo5.UP - 0.21)
        self.assertGreater(up(0, 270), 0.95)
        self.assertEqual(down(3, 240), 0.0)
        self.assertEqual({shots_j2.hands(tempo5.UP - 0.05)(r, d) for r in range(6) for d in (200, 270, 340)}.__len__(), 1)


opening.run(__file__)
