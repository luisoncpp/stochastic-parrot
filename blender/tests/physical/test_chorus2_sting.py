"""What must hold physically in H7-H8. From blender/: blender -b --factory-startup -P tests/physical/test_chorus2_sting.py [-- H7]"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import opening  # noqa: E402
import world  # noqa: E402
from film.Private import shots_h7, shots_h8, tempo4  # noqa: E402
from film.Private.clock import FPS, to_frame  # noqa: E402


def lens():
    return np.array(bpy.context.scene.camera.matrix_world.translation)


def cloud(*starts):
    found = [o for o in bpy.data.objects if o.name.startswith(starts) and o.instance_type == "VERTS"]
    return np.vstack([[v.co for v in o.data.vertices] for o in found])


class H7(opening.Shot, unittest.TestCase):
    name = "H7"

    def test_no_drone_touches_him_or_his_perch(self):
        for t in (154.0, 155.3, tempo4.STING, tempo4.BITE - 0.04, tempo4.BITE, 156.6):
            self.at(to_frame(t))
            drones = cloud("flock_")
            self.assertGreater(np.linalg.norm(drones - [0, 0, 0.3], axis=1).min(), 0.45, t)
            rod = drones[(drones[:, 2] < 0.2) & (drones[:, 2] > -9)]
            self.assertGreater(np.hypot(rod[:, 0], rod[:, 1]).min(), 0.25, t)

    def test_the_lens_hits_no_drone(self):
        for frame in range(to_frame(shots_h7.AWAY[0]), to_frame(shots_h7.AWAY[1])):
            self.at(frame)
            self.assertGreater(np.linalg.norm(cloud("flock_") - lens(), axis=1).min(), 0.35, frame)

    def test_both_beaks_snap_on_the_word(self):
        for t, least, most in ((154.0, 0.0, 0.15), (155.4, 0.36, 0.46), (tempo4.STING, 0.4, 0.5), (tempo4.BITE - 0.06, 0.3, 0.55), (tempo4.BITE, 0.0, 0.01), (156.6, 0.0, 0.01)):
            self.assertTrue(least <= shots_h7.jaw(t) <= most, t)
            self.assertAlmostEqual(shots_h7.great(t).jaw, 2 * shots_h7.jaw(t))

    def test_he_is_in_the_mouth(self):
        """Seen from the lens there is beak over him and beak under him."""
        self.at(to_frame(tempo4.STING))
        x, y, _ = world.on_screen((0, 0, 0.3))
        for tone, above in (("flock_beak", True), ("flock_low", False)):
            seen = np.array([world.on_screen(p)[:2] for p in cloud(tone)])
            near = seen[np.abs(seen[:, 0] - x) < 0.03]
            self.assertTrue((near[:, 1] > y).any() if above else (seen[:, 1] < y + 0.02).any(), tone)

    def test_no_drone_throws_a_shadow_on_him(self):
        """One that passed between a lamp and him put him in the dark for a frame."""
        models = [o for o in bpy.data.objects if o.type == "MESH" and o.parent and o.parent.name.startswith("flock_")]
        self.assertTrue(models)
        self.assertFalse(any(o.visible_shadow for o in models))

    def test_he_stands_on_the_finial(self):
        for t in (153.6, 155.8):
            self.at(to_frame(t))
            self.near(world.bird_parts("claw_", "toe_"), world.named("finial"), 0.004)

    def test_the_lens_goes_back_without_a_jump(self):
        eyes = []
        for frame in opening.frames_of("H7"):
            self.at(frame)
            eyes.append(np.linalg.norm(lens() - [0, 0, 0.4]))
        steps = np.diff(np.log(eyes))
        self.assertLess(np.abs(np.diff(steps)).max(), 0.06)


class H8(opening.Shot, unittest.TestCase):
    name = "H8"

    def facing(self):
        skull, beak = world.points(world.bird_parts("skull")).mean(axis=0), world.points(world.bird_parts("beak_upper")).mean(axis=0)
        way, to_lens = (beak - skull)[:2], (lens() - skull)[:2]
        return np.degrees(np.arccos(way @ to_lens / np.linalg.norm(way) / np.linalg.norm(to_lens)))

    def test_he_looks_away_and_then_at_us(self):
        self.at(to_frame(157.5))
        self.assertGreater(self.facing(), 75)
        for t in (tempo4.NOW, tempo4.EVERYTHING, 160.4):
            self.at(to_frame(t))
            self.assertLess(self.facing(), 22, t)

    def test_his_eyes_are_the_switch(self):
        self.assertGreater(shots_h8.lid(tempo4.OUT - 0.15), 0.5)
        self.assertLess(shots_h8.lid(tempo4.OUT), 0.01)
        self.assertLess(shots_h8.lid(tempo4.NOW - 0.05), 0.01)
        self.assertGreater(shots_h8.lid(tempo4.NOW + 0.1), 0.7)
        for t, on in ((tempo4.OUT - 0.1, 1), (tempo4.OUT + 0.01, 0), (tempo4.NOW + 0.2, 0), (tempo4.EVERYTHING + 0.01, 1)):
            self.assertEqual(shots_h8.lit(t), on, t)

    def test_every_billboard_stands_on_a_roof(self):
        self.at(to_frame(157))
        for legs in world.named("billboard_legs"):
            points = world.points([legs])
            for foot in points[points[:, 2] < points[:, 2].min() + 0.01]:
                self.assertLess(world.drop(foot + [0, 0, 0.01], world.named("city")), 0.02, legs.name)

    def test_he_stands_on_the_finial(self):
        for t in (157.0, 160.0):
            self.at(to_frame(t))
            self.near(world.bird_parts("claw_", "toe_"), world.named("finial"), 0.004)

    def test_it_lasts_until_the_bridge(self):
        self.assertEqual(opening.frames_of("H8")[-1] + 1, to_frame(tempo4.END))
        self.assertEqual(to_frame(tempo4.END), round(160.53 * FPS))


if __name__ == "__main__":
    opening.run("test_chorus2_sting")
