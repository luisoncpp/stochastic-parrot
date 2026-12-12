"""J4: on its last frame, before K1's white, the last lamp's lens is everything the camera sees; his feet are down after the hop."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import opening  # noqa: E402
import world
from film.Private import shots_j4
from film.Private.arena import plan
from film.Private.clock import FPS, to_frame
from film.Private.tempo5 import K1, beat
from mathutils import Vector
import bpy


class Lamps(opening.Shot, unittest.TestCase):
    name = "J4"

    def hits(self, frame):
        """How far from the lens's middle the frame's corners and middle are, on the lens's plane."""
        self.at(frame)
        camera, (middle, way, _) = bpy.context.scene.camera, plan.lens(shots_j4.LAST)
        middle, way, eye = Vector(middle), Vector(way), camera.matrix_world.translation
        corners = [camera.matrix_world @ p for p in camera.data.view_frame(scene=bpy.context.scene)]
        rays = [(c - eye).normalized() for c in corners]
        return [(eye + r * ((middle - eye).dot(way) / r.dot(way)) - middle).length for r in rays]

    def test_disc_covers_the_last_frame(self):
        self.assertLess(max(self.hits(to_frame(K1) - 1)), plan.LENS)

    def test_disc_does_not_cover_the_frame_before(self):
        self.assertGreater(max(self.hits(to_frame(K1) - 3)), plan.LENS)

    def test_all_lamps_are_on_at_the_end_and_none_before_the_first_beat(self):
        self.assertTrue(all(level > 0.5 for level in shots_j4.levels((to_frame(K1) - 1) / FPS)))
        self.assertEqual(sum(shots_j4.levels(beat(318) - 0.1)), 0)

    def test_feet_down_after_the_hop(self):
        self.at(beat(319.8) * FPS)
        feet = world.points(world.bird_parts("toe_", "claw_"))
        self.assertLess(abs(feet[:, 2].min() - plan.HIGH), 0.01)


if __name__ == "__main__":
    opening.run("test_j4")
