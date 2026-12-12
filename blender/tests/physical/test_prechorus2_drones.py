"""What must hold physically in G3 and G4, measured on the built shots. From blender/: blender -b --factory-startup -P tests/physical/test_prechorus2_drones.py"""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import opening  # noqa: E402
from opening import world  # noqa: E402
from film.Private import institute, shots_g3 as take, swarm  # noqa: E402
from film.Private.clock import FPS, to_frame  # noqa: E402
from film.Private.swarm.Private import paths  # noqa: E402
from film.Private.tempo3 import DENY, DRONE, EVERY, HITS, HUSH, KEEP, SKY, STO  # noqa: E402

FRAMES = range(to_frame(KEEP), to_frame(STO))


def eye_at(frame):
    return np.array(take.moves(frame / FPS, *take.EYES)[:3])


class G3(opening.Shot, unittest.TestCase):
    name = "G3"

    def test_the_drone_stands_on_the_parapet(self):
        for t in (KEEP, DENY, EVERY - 0.1):
            self.at(to_frame(t))
            self.assertLess(world.drop(world.lowest(world.named("drone")), world.named("balcony")), 0.006, t)

    def test_the_pen_writes_on_the_page(self):
        for t in (124.5, 124.8, 125.1):
            self.at(to_frame(t))
            self.near(world.named("pen"), world.named("papers_page"), 0.006)

    def test_the_paperclip_never_leaves_the_desk(self):
        """It slides to the window and stands against its frame. Climbing the clear glass, it read as floating in the air (the note at 2:06)."""
        for t in (124.6, 125.9, DENY - 0.1, DENY, EVERY):
            self.at(to_frame(t))
            self.near(world.named("paperclip"), world.named("desk"), 0.003)
            self.assertEqual(world.crossing(world.named("paperclip"), world.named("window")), [], t)

    def test_the_chief_is_seen_whole_while_he_writes(self):
        self.at(to_frame(124.8))
        chief = next(o for o in world.named("head_") if "bald" in o.name)
        x, y, _ = world.on_screen(world.centre(chief))
        self.assertTrue(0.1 < x < 0.5 and 0.5 < y < 0.95)
        bpy.data.objects["window_glass"].hide_set(True)
        bpy.context.view_layer.update()
        self.assertEqual(world.first_hit(x, y - 0.02)[:4], "head")

    def test_nothing_of_his_goes_through_the_desk(self):
        for frame in range(to_frame(KEEP), to_frame(EVERY), 8):
            self.at(frame)
            self.assertEqual(world.crossing([o for o in world.named("hand_", "fore_", "head_") if "bald" in o.name], world.named("desk", "papers", "study_chair")), [], frame)

    def test_the_shutter_is_shut_until_deny(self):
        lid = world.named("hero_lid")[0]

        def slit(t):
            self.at(to_frame(t))
            return min(abs(v.co.x) for v in lid.data.vertices if abs(v.co.z - swarm_eye_z()) < 0.004)

        def swarm_eye_z():
            from film.Private.swarm.Private import hero
            return hero.EYE[2]
        self.assertLess(slit(DENY - 0.1), 1e-4)
        self.assertGreater(slit(DENY + 0.4), 0.02)

    def test_nothing_pops(self):
        self.check_surprises(forgiven=("nib",))


class G4(opening.Shot, unittest.TestCase):
    name = "G4"

    def test_nothing_flies_before_the_word(self):
        homes = paths.squad(DRONE)
        self.assertLess(np.abs(homes - paths._ledges).max(), 1e-9)
        self.assertLess((take.hero_at(DRONE) - take.HOME).length, 0.002)
        self.assertGreater(take.hero_at(DRONE + 0.3).z - take.HOME.z, 0.4)

    def test_ledge_drones_stand_on_something(self):
        self.at(to_frame(EVERY))
        supports = world.named("front_trim", "roof")
        for spot in paths._ledges[::7]:
            self.assertLess(world.drop((spot[0], spot[1], spot[2] - 0.17 * 0.6), supports), 0.03, spot)

    def test_the_lens_stays_out_of_everything(self):
        solid = world.named("front", "balcony", "roof", "window_frame", "blind")
        for frame in range(to_frame(EVERY), to_frame(STO), 6):
            self.at(frame)
            eye = bpy.context.scene.camera.matrix_world.translation
            near = [world._tree(o).find_nearest(eye)[3] for o in solid]
            self.assertGreater(min(d for d in near if d is not None), 0.3, frame)

    def test_the_panel_is_seen_for_half_a_second(self):
        seen = 0
        for frame in range(to_frame(128.5), to_frame(129.6)):
            self.at(frame)
            heads = [world.on_screen(world.centre(o)) for o in world.named("head_")]
            seen += sum(0.02 < x < 0.98 and 0.05 < y < 0.98 and z > 0 for x, y, z in heads) >= 3
        self.assertGreaterEqual(seen, 10)

    def test_nothing_pops(self):
        self.check_surprises(forgiven=("nib", "hero_lid", "swarm", "moon", "drone", "rotor", "red", "hero"))


class Swarm(unittest.TestCase):
    """The paths, without a set."""

    def test_no_drone_comes_into_the_lens(self):
        for frame in FRAMES:
            t, eye = frame / FPS, eye_at(frame)
            for name, cloud in (("squad", paths.squad(t)), ("lids", paths.lids(t, eye))):
                self.assertGreater(np.linalg.norm(cloud - eye, axis=1).min(), 0.8, f"{name} {frame}")

    def test_the_hero_stays_clear_of_the_lens_and_the_squad(self):
        for frame in FRAMES:
            t, hero = frame / FPS, np.array(take.hero_at(frame / FPS))
            self.assertGreater(np.linalg.norm(hero - eye_at(frame)), 0.55, frame)
            self.assertGreater(np.linalg.norm(paths.squad(t) - hero, axis=1).min(), 0.6, frame)

    def test_the_slit_is_whole_in_the_empty_bar_and_narrows_on_every_hit(self):
        self.assertAlmostEqual(paths.gap(HUSH - 0.03), paths.OPEN, delta=0.02)
        for hit, level in zip(HITS, paths.LEVELS):
            self.assertGreater(paths.gap(hit - 0.02), level + 0.04)
            self.assertAlmostEqual(paths.gap(hit + 0.07), level, delta=0.005)
        self.assertLess(paths.gap(HITS[-1] + 0.07), 0)

    def test_no_lid_drone_is_over_the_slit(self):
        for t in (HUSH - 0.05, HITS[0] + 0.1, HITS[2] + 0.1, HITS[4] - 0.03):
            eye = eye_at(t * FPS)
            away = paths.lids(t, eye) - eye
            across, up = away @ paths.SIDE, away @ paths.OVER
            inside = np.abs(across) < paths.edge(up, t) - 0.05
            self.assertLessEqual(int(inside.sum()), 3, t)

    def test_the_lids_cover_the_moon_round_the_slit(self):
        t = HITS[1] + 0.1
        eye = eye_at(t * FPS)
        away = paths.lids(t, eye) - eye
        depth = away @ paths.AXIS
        seen = np.column_stack([away @ paths.SIDE, away @ paths.OVER]) / depth[:, None] * paths.DISTANCE
        for u in np.linspace(-0.93, 0.93, 25) * paths.RADIUS:
            half = math.sqrt(paths.RADIUS ** 2 - u ** 2)
            for v in np.arange(float(paths.edge(u, t)) + 0.9, half, 0.7):
                for side in (-1, 1):
                    self.assertLess(np.linalg.norm(seen - [side * v, u], axis=1).min(), 0.45, (side * v, u))

    def test_the_sky_fills_by_the_word(self):
        homes = np.column_stack([np.linspace(-300, 300, 900), np.linspace(60, 600, 900), np.zeros(900)])
        up = swarm.city(SKY + 0.4, homes)[:, 2] - homes[:, 2]
        self.assertGreater((up > 1).mean(), 0.5)
        self.assertEqual((swarm.city(DRONE, homes)[:, 2] - homes[:, 2] > 0.01).sum(), 0)
        self.assertLess(institute.GROUND, 0)


opening.run(__file__)
