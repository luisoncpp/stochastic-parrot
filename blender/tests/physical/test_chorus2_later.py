"""What must hold physically in H5-H6. From blender/: blender -b --factory-startup -P tests/physical/test_chorus2_later.py [-- H7]"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import opening  # noqa: E402
import world  # noqa: E402
from film.Private import anamorph, shots_h5, shots_h6, tempo4  # noqa: E402
from film.Private.clock import to_frame  # noqa: E402


def lens():
    return np.array(bpy.context.scene.camera.matrix_world.translation)


def cloud(*starts):
    found = [o for o in bpy.data.objects if o.name.startswith(starts) and o.instance_type == "VERTS"]
    return np.vstack([[v.co for v in o.data.vertices] for o in found])


class H5(opening.Shot, unittest.TestCase):
    name = "H5"

    def seen(self, t):
        self.at(to_frame(t))
        return np.array([world.on_screen(p)[:2] for p in cloud("crown")]) * [16 / 9, 1]

    def likeness_of(self, seen):
        """How far each drone is from its place in a crown, as a share of the crown's width, once it is moved and scaled to fit best."""
        shape = anamorph.outline()
        a, b = seen - seen.mean(axis=0), shape - shape.mean(axis=0)
        return np.linalg.norm(a - b * (a * b).sum() / (b * b).sum(), axis=1).mean() / np.ptp(seen[:, 0])

    def test_they_are_a_crown_on_the_word_and_not_before(self):
        self.assertLess(self.likeness_of(self.seen(tempo4.CROWN + 0.05)), 0.012)
        self.assertLess(self.likeness_of(self.seen(tempo4.BUILT - 0.1)), 0.015)
        self.assertGreater(self.likeness_of(self.seen(tempo4.BACK)), 0.15)

    def test_it_sits_on_his_head(self):
        seen = self.seen(tempo4.CROWN + 0.05)
        x, y, _ = world.on_screen(world.points(world.bird_parts("skull"))[world.points(world.bird_parts("skull"))[:, 2].argmax()])
        self.assertLess(abs(seen[:, 0].mean() - x * 16 / 9), 0.06)
        self.assertTrue(seen[:, 1].min() < y < seen[:, 1].max())

    def test_no_drone_is_near_him(self):
        for t in (tempo4.STEP, 147.6, 148.0, 149.0):
            self.at(to_frame(t))
            self.assertGreater(np.linalg.norm(cloud("crown") - np.array(shots_h5.FACE), axis=1).min(), 20.0, t)

    def test_everything_stops_in_the_hush(self):
        self.at(to_frame(tempo4.HUSH) + 1)
        before, eye = cloud("crown"), lens()
        self.at(to_frame(tempo4.BACK) - 1)
        self.assertLess(np.abs(cloud("crown") - before).max(), 1e-5)
        self.assertLess(np.abs(lens() - eye).max(), 1e-6)

    def test_his_head_does_not_dip(self):
        heights = []
        for t in (147.2, 148.2, 148.5, 149.0, 149.9):
            self.at(to_frame(t))
            heights.append(world.points(world.bird_parts("skull"))[:, 2].mean())
        self.assertLess(np.ptp(heights), 0.004)

    def test_he_stands_on_the_ledge(self):
        self.at(to_frame(148))
        self.assertLess(world.drop(world.lowest(world.bird_parts("claw_", "toe_")), world.named("ledge")), 0.012)


class H6(opening.Shot, unittest.TestCase):
    name = "H6"

    def test_the_clips_hold_the_hem_and_the_rail(self):
        self.at(to_frame(tempo4.BUILT))
        clips = world.named("paperclip")
        self.assertEqual(len(clips), 9)
        for clip in clips:
            self.assertLess(world.gap([clip], world.named("banner_rail")), 0.02)
            self.assertLess(world.points([clip])[:, 2].min(), shots_h6.BEAM.z - 0.1)

    def test_the_beam_reaches_both_towers(self):
        ends = world.points(world.named("banner_beam"))
        self.assertTrue(ends[:, 0].min() < -12.0 and ends[:, 0].max() > 12.0)
        for side in (-1, 1):
            hit = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), (side * 11.0, shots_h6.BEAM.y + 0.3, shots_h6.BEAM.z - 0.6), (side, 0, 0), distance=1.2)
            self.assertTrue(hit[0] and hit[4].name.startswith("city"), side)

    def test_every_small_banner_is_on_a_wall(self):
        for y, tops, _ in shots_h6.SIDES:
            for side, top in zip((-1, 1), tops):
                for along in (-3.5, 3.5):
                    hit = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), (side * 11.95, y + along, top - 2.5), (side, 0, 0), distance=0.4)
                    self.assertTrue(hit[0] and hit[4].name.startswith("city"), (y, side))

    def test_no_banner_goes_into_its_wall(self):
        for t in (151.3, 151.5, 151.8, 152.2, 152.6, 153.0):
            self.at(to_frame(t))
            for cloth in [o for o in world.named("banner") if o.name.startswith("banner") and o.name.split(".")[0] == "banner" and abs(o.parent.location.x) > 1]:
                self.assertLess(np.abs(world.points([cloth])[:, 0]).max(), 12.0, (t, cloth.name))

    def test_each_is_taut_on_its_beat(self):
        self.assertTrue(shots_h6.great_share(151.4) < 1 == shots_h6.great_share(151.56))
        kicks = [tempo4.beat(222), tempo4.beat(223), tempo4.beat(224), tempo4.SAID]
        self.assertEqual([taut for _, _, taut in shots_h6.SIDES], kicks)
        for taut in kicks:
            self.assertEqual(shots_h6.small_share(taut, taut), 1.0)
            self.assertLess(shots_h6.small_share(taut - 0.3, taut), 0.5)

    def test_he_stands_on_the_beam(self):
        self.at(to_frame(152.8))
        self.assertLess(world.drop(world.lowest(world.bird_parts("claw_", "toe_")), world.named("banner_beam")), 0.02)

    def test_the_lens_stays_in_front_of_the_cloth(self):
        for frame in range(to_frame(tempo4.BUILT), to_frame(tempo4.SAID), 2):
            self.at(frame)
            cloth = world.points([o for o in world.named("banner") if o.name in ("banner", "banner_bar")])
            level = cloth[np.abs(cloth[:, 2] - lens()[2]) < 1.5]
            self.assertGreater(level[:, 1].min() - lens()[1], 0.3, frame)


if __name__ == "__main__":
    opening.run("test_chorus2_later")
