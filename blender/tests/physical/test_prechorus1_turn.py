"""What must hold physically in C2, the dolly zoom, measured on the built shots. From blender/:

blender -b --factory-startup -P tests/physical/test_prechorus1_turn.py
"""

import os
import sys
import unittest

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opening  # noqa: E402
from opening import world  # noqa: E402


class C2(opening.Shot, unittest.TestCase):
    name = "C2"

    def head(self):
        """(width, middle) of his head in the picture."""
        xs = [world.on_screen(p)[0] for p in world.points(world.bird_parts("skull"))]
        return max(xs) - min(xs), (max(xs) + min(xs)) / 2

    def box(self):
        """What happens behind him: how much of the slate's width is in the picture."""
        corners = [world.on_screen(p)[0] for p in world.points(world.named("slate"))]
        return 1 / (max(corners) - min(corners))

    def test_it_is_a_dolly_zoom(self):
        """His head keeps its size and its place while the hall behind it shrinks to a fifth, and the camera comes to him."""
        heads, behind, far = [], [], []
        for frame in range(1107, 1188, 8):
            self.at(frame)
            heads.append(self.head())
            behind.append(self.box())
            far.append((bpy.context.scene.camera.matrix_world.translation - world.bird().matrix_world.translation).length)
        widths, middles = [w for w, _ in heads], [m for _, m in heads]
        self.assertLess(max(widths) / min(widths), 1.35, widths)
        self.assertLess(max(middles) - min(middles), 0.16, middles)
        self.assertGreater(behind[-1] / behind[0], 3.5, behind)
        self.assertTrue(all(a >= b - 1e-4 for a, b in zip(far, far[1:])), far)

    def test_his_feet_hold(self):
        feet = []
        for frame in (1107, 1140, 1187):
            self.at(frame)
            feet.append(opening.foot())
        self.assertTrue(all(np.linalg.norm(foot - feet[0]) < 1e-4 for foot in feet))

    def test_the_eyes_narrow(self):
        """Their height against their width, which the lens doesn't change."""
        open_ = []
        for frame in (1107, 1150, 1187):
            self.at(frame)
            spots = world.points(world.bird_parts("eye_1"))
            open_.append(float(np.linalg.svd(spots - spots.mean(axis=0), compute_uv=False)[1]))
        self.assertTrue(open_[0] > open_[1] > open_[2], open_)

    def test_his_shadow_is_on_the_slate(self):
        """The ray from the low lamp over the top of his head meets the slate, and higher than it began."""
        heights = []
        for frame in (1150, 1187):
            self.at(frame)
            lamp = next(o for o in bpy.data.objects if o.type == "LIGHT" and o.light_linking.receiver_collection)
            origin, points = np.array(lamp.matrix_world.translation), world.points(world.bird_parts("skull"))
            top = points[points[:, 2].argmax()]
            heights.append(float((origin + (top - origin) * (5.0 - origin[1]) / (top[1] - origin[1]))[2]))
        self.assertTrue(heights[1] > heights[0] and 1.2 < heights[1] < 4.2, heights)

    def test_the_lens_is_clear(self):
        for frame in range(1107, 1188, 8):
            self.at(frame)
            eye = np.array(bpy.context.scene.camera.matrix_world.translation)
            self.assertGreater(eye[2], 0.04)
            self.assertGreater(np.linalg.norm(world.points(world.bird_parts("beak_upper", "skull", "torso")) - eye, axis=1).min(), 0.05, frame)

    def test_he_is_in_the_picture(self):
        for frame in (1107, 1140, 1187):
            self.at(frame)
            rows = [world.on_screen(p) for p in world.points(world.bird_parts("skull", "beak_upper"))]
            self.assertTrue(all(0 < x < 1 and 0 < y < 1 for x, y, _ in rows), frame)

    def test_he_stands(self):
        self.stands(1107, 1187)

    def test_nothing_pops(self):
        self.check_surprises()


if __name__ == "__main__":
    opening.run("prechorus1_turn")
