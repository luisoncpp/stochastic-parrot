"""L4: the slits in the dark are his eyes, where they were, and nothing else gives light."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import opening  # noqa: E402
import unittest

import world
from film.Private.tempo5 import LAST_HIT

HIT = round(LAST_HIT * 24)


class L4(opening.Shot, unittest.TestCase):
    name = "L4"

    def seen(self, frame):
        self.at(frame)
        scene = opening.bpy.context.scene
        return [world.world_to_camera_view(scene, scene.camera, world.Vector(world.points(world.named(name)).mean(axis=0))) for name in ("eye_1", "eye_-1")]

    def test_slits_are_where_the_eyes_were(self):
        for before, after in zip(self.seen(HIT - 1), self.seen(HIT)):
            self.assertLess((before - after).length, 0.02)

    def test_all_else_is_out(self):
        self.at(HIT)
        self.assertEqual([o.name for o in opening.bpy.data.objects if o.type == "LIGHT" and o.data.energy > 0 and not o.hide_render], [])
        self.assertEqual([o.name for o in world.named("") if o.parent is None], [])

    def test_both_eyes_in_frame(self):
        for frame in range(HIT - 40, HIT + 40, 8):
            for spot in self.seen(frame):
                self.assertTrue(0.1 < spot.x < 0.9 and 0.15 < spot.y < 0.9, (frame, spot))


opening.run("test_l4")
