"""What must hold physically in H1-H3. From blender/: blender -b --factory-startup -P tests/physical/test_chorus2.py [-- H3]"""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import opening  # noqa: E402
import world  # noqa: E402
from film.Private import city, likeness, parked, planet, shots_h2, shots_h3, tempo4  # noqa: E402
from film.Private.clock import FPS, to_frame  # noqa: E402


def lens():
    return np.array(bpy.context.scene.camera.matrix_world.translation)


class H1(opening.Shot, unittest.TestCase):
    name = "H1"
    SAT = to_frame(tempo4.YEAH + 0.5)

    def cushion_top(self):
        return world.points(world.named("throne_cushion"))[:, 2].max()

    def test_nothing_gives_light_before_the_drop(self):
        for t in (tempo4.STO, 133.4, tempo4.DROP - 0.12):
            self.at(to_frame(t))
            self.assertEqual(sum(o.data.energy for o in bpy.data.objects if o.type == "LIGHT"), 0.0, t)

    def test_his_eye_opens_on_the_drop(self):
        def wide():
            points = world.points(world.bird_parts("eye_1"))
            return float(np.linalg.svd(points - points.mean(axis=0), compute_uv=False)[-1])
        self.at(to_frame(tempo4.DROP - 0.15))
        shut = wide()
        self.at(to_frame(tempo4.DROP + 0.03))
        self.assertGreater(wide(), 4 * shut)
        x, y, _ = world.on_screen(world.centre(world.bird_parts("eye_1")[0]))
        self.assertLess(math.hypot(x - 0.5, y - 0.5), 0.12)

    def test_the_ream_takes_his_weight(self):
        self.at(to_frame(134.3))
        before = self.cushion_top()
        self.at(self.SAT)
        self.assertGreater(before - self.cushion_top(), 0.01)
        self.near(world.bird_parts("body", "torso", "trousers"), world.named("throne_cushion"), 0.012)

    def test_he_stands_on_the_ream_before_he_sits(self):
        self.at(to_frame(134.2))
        self.assertLess(world.drop(world.lowest(world.bird_parts("claw_", "toe_")), world.named("throne_cushion")), 0.012)

    def test_no_part_of_him_is_in_the_throne(self):
        for frame in (to_frame(134.0), to_frame(134.75), self.SAT, to_frame(136.8)):
            self.at(frame)
            self.assertEqual(world.crossing(world.bird_parts("tail", "wings", "beak_upper"), world.named("throne")), [], frame)
        self.assertEqual(world.crossing(world.bird_parts("claw_", "toe_"), [o for o in world.named("throne") if o.name == "throne"]), [])

    def test_every_drone_stands_on_its_desk(self):
        self.at(self.SAT)
        desks = world.named("bowl")
        for drone in [o for o in world.named("parked") if "housing" not in o.name and "lamp" not in o.name and "slit" not in o.name][::9]:
            self.assertLess(world.drop(world.lowest([drone]), desks), 0.008, drone.name)

    def test_no_drone_touches_its_neighbour(self):
        spots = np.array([spot for _, spot, _ in parked.places()])
        gaps = np.linalg.norm(spots[:, None] - spots[None], axis=2) + 9 * np.eye(len(spots))
        self.assertGreater(gaps.min(), 1.05 * parked.SIZE * math.sqrt(2))

    def test_each_rank_opens_its_eyes_on_its_beat(self):
        for rank, when in enumerate(tempo4.beat(k) for k in (184, 185, 186, 187)):
            for t, wide in ((when - 0.1, False), (when + 0.09, True)):
                self.at(t * FPS)
                mine = [o for o in bpy.data.objects if o.name.startswith("parked_slit") and f"parked_eye_{rank}" in o.data.materials[0].name]
                self.assertTrue(mine)
                self.assertEqual({o.scale.x > 0.9 for o in mine}, {wide}, (rank, t))


class H2(opening.Shot, unittest.TestCase):
    name = "H2"

    def test_the_lens_stays_out_of_the_ground(self):
        for frame in opening.frames_of("H2"):
            self.at(frame)
            self.assertGreater(np.linalg.norm(lens()), planet.RADIUS + 1.2, frame)

    def test_the_wings_are_inside_the_disc(self):
        picture = city.wings()
        when = np.empty(picture.size[0] * picture.size[1] * 4, np.float32)
        picture.pixels.foreach_get(when)
        rows, columns = np.nonzero(when.reshape(picture.size[1], picture.size[0], 4)[..., 0] < 1.0)
        from film.Private.planet.Private import globe
        a, b = (columns * 3.0 - 720) * globe.SPREAD, (rows * 3.0 - globe.MIDDLE) * globe.SPREAD
        self.assertLess(np.hypot(a, b).max(), 0.97)

    def test_the_whole_globe_is_in_the_picture_on_nation(self):
        self.at(to_frame(tempo4.NATION + 0.1))
        x, y, _ = np.array([world.on_screen(p) for p in world.points(world.named("planet_air"))[::97]]).T
        self.assertTrue(0 < x.min() and x.max() < 1 and 0 < y.min() and y.max() < 1)

    def test_the_dark_keeps_to_the_words(self):
        self.assertLess(shots_h2.dark(tempo4.BRING - 0.42), 0.02)
        self.assertTrue(0.36 < shots_h2.dark(tempo4.EVERY - 0.11) < 0.42)
        self.assertTrue(1.0 <= shots_h2.dark(tempo4.NATION + 0.05) < 1.2)
        self.assertGreater(shots_h2.dark(tempo4.HE - 1 / FPS), 1.69)

    def test_the_craft_does_not_hit_the_lens(self):
        for frame in range(to_frame(tempo4.WATCH), to_frame(138.2)):
            self.at(frame)
            self.assertGreater(np.linalg.norm(world.points(world.named("bus", "dish")) - lens(), axis=1).min(), 0.3, frame)


class H3(opening.Shot, unittest.TestCase):
    name = "H3"

    def test_he_stands_on_the_wall(self):
        for t in (140.46, 140.9, 141.3, 142.13, 142.6, 143.2):
            self.at(to_frame(t))
            self.assertLess(world.drop(world.lowest(world.bird_parts("claw_", "toe_")), world.named("terrace_wall")), 0.02, t)

    def test_the_sky_does_what_he_did_a_beat_before(self):
        for k in (196.9, 198.0, 199.0, 201.0, 202.0):
            pose, roll = shots_h3.sky_at(k)
            his = shots_h3.pose_at(k - 1)
            self.assertEqual((pose.fold, pose.head_yaw, pose.jaw, roll), (his["fold"], his["head_yaw"], his["jaw"], his["roll"]))
        self.assertLess(shots_h3.pose_at(200.0)["fold"], 0.02)
        self.assertGreater(shots_h3.sky_at(tempo4.count(tempo4.SOUND) + 0.02)[0].jaw, 0.65)

    def test_the_drones_are_his_shape(self):
        pose = shots_h3.sky_at(201.0)[0]
        drawn = likeness.Likeness(pose)
        places = drawn.at(pose)
        tones = np.array(drawn.tones)
        self.assertEqual(len(places), len(tones))
        self.assertGreater(np.ptp(places[tones == "wing"][:, 0]), 4.5)
        self.assertLess(places[tones == "beak"][:, 1].max(), 0.1)

    def test_no_drone_comes_near_anybody(self):
        self.at(to_frame(142.6))
        clouds = [o for o in bpy.data.objects if o.name.startswith("flock_") and o.instance_type == "VERTS"]
        points = np.vstack([[v.co for v in o.data.vertices] for o in clouds])
        self.assertGreater(np.linalg.norm(points - [0, 0, 1.5], axis=1).min(), 25.0)

    def test_his_wings_and_their_hands_go_through_nobody(self):
        for t in (140.46, 141.3, 142.2, 142.9):
            self.at(to_frame(t))
            self.assertEqual(world.crossing(world.bird_parts("wings"), world.named("body_", "head_", "hand_", "fore_")), [], t)
        for hand in world.named("hand_"):
            others = [o for o in world.named("body_", "head_") if world.root_of(o) != world.root_of(hand)]
            self.assertEqual(world.crossing([hand], others), [])


if __name__ == "__main__":
    opening.run("test_chorus2")
