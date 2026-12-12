"""What must hold physically in C3 and C4, measured on the built shots. From blender/:

blender -b --factory-startup -P tests/physical/test_prechorus1_take.py
"""

import os
import sys
import unittest

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opening  # noqa: E402
from opening import frames_of, world  # noqa: E402

opening.FLOORS += ("landing",)
JUMP, UP = 52.42 * 24, 52.853 * 24
ROOM = ("landing", "casement", "chair")
BODY = ("torso", "skull", "beak", "toe", "claw", "shank")


def eye():
    return np.array(bpy.context.scene.camera.matrix_world.translation)


class Shot(opening.Shot):
    def clear(self, parts, frames):
        for frame in frames:
            self.at(frame)
            self.assertEqual(world.crossing(world.bird_parts(*parts), world.named(*ROOM)), [], frame)

    def check_lens(self):
        """The lens is never inside or against anything."""
        for frame in frames_of(self.name)[::6]:
            self.at(frame)
            for thing in world.named(*ROOM):
                near = world._tree(thing).find_nearest(Vector(eye()))
                self.assertTrue(near[0] is None or near[3] > 0.04, (frame, thing.name, near[3]))
            close = np.linalg.norm(world.points(world.bird_parts("torso", "skull", "wings", "tail")) - eye(), axis=1).min()
            self.assertGreater(close, 0.06, frame)


class C3(Shot, unittest.TestCase):
    name = "C3"

    def test_the_chairs_lie_on_the_floor(self):
        self.at(1200)
        chairs = world.named("chair")
        self.assertGreaterEqual(len(chairs), 3)
        for chair in chairs:
            self.assertLess(world.drop(world.lowest([chair]), world.named("landing_floor")), 0.003)

    def test_there_is_a_room(self):
        """Whichever way the lens looks it meets a wall, a floor, a ceiling, a window, or the city through one."""
        self.at(1219)
        self.assertNotIn("", {world.first_hit(x, 0.05) for x in (0.05, 0.5, 0.95)})
        spot = Vector((0.7, -1.5, 1.2))
        for way in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0.9, -1, 0), (-0.9, -1, 0), (0.4, 1, 0)):
            hit = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), spot, Vector(way).normalized(), distance=8)
            self.assertTrue(hit[0] and hit[4].name.startswith(("landing", "casement")), (way, hit[4]))

    def test_he_stands_and_lands(self):
        self.stands(1188, 1192, 1197, int(UP) + 1)  # between steps: the walk's swinging claws droop

    def test_a_planted_foot_stays_put(self):
        for frame in range(1191, int(JUMP) - 6, 7):
            spots = []
            for step in (0, 1, 2):
                self.at(frame + step)
                spots.append([world.points([o for o in world.bird_parts("toe_0") if ("_r" in o.name) == right]).mean(axis=0)[:2] for right in (False, True)])
            self.assertLess(min(float(np.linalg.norm(b - a)) for pair in zip(spots, spots[1:]) for a, b in zip(*pair)), 0.004, frame)

    def test_he_clears_the_sill(self):
        self.clear(BODY, range(int(JUMP) + 1, int(UP)))

    def test_the_lens_is_clear(self):
        self.check_lens()

    def test_nothing_pops(self):
        self.check_surprises()


class C4(Shot, unittest.TestCase):
    name = "C4"

    def test_it_goes_on_from_c3(self):
        self.at(frames_of("C4")[0])
        here, spot = eye(), world.bird().matrix_world.translation.copy()
        opening.opened("C3")(frames_of("C3")[-1] + 1)
        self.assertLess(np.linalg.norm(here - eye()), 1e-4)
        self.assertLess((spot - world.bird().matrix_world.translation).length, 1e-4)
        self.setUpClass()

    def test_the_wings_touch_nothing(self):
        self.clear(("wings", "scapulars"), range(1308, frames_of("C4")[-1], 2))

    def test_the_span_leaves_the_frame_on_both_sides(self):
        self.at(54.75 * 24)
        rows = [world.on_screen(p) for p in world.points(world.bird_parts("wings"))[::7]]
        xs = [x for x, _, z in rows if z > 0]
        self.assertTrue(min(xs) < 0 and max(xs) > 1, (min(xs), max(xs)))

    def test_he_holds_the_crouch(self):
        tops = []
        for frame in (1302, 1304, 1306):
            self.at(frame)
            tops.append(world.points(world.bird_parts("skull"))[:, 2].max())
        self.assertLess(max(tops) - min(tops), 0.006)

    def test_his_face_is_seen(self):
        self.at(53.75 * 24)
        for name in ("eye_1", "beak_upper"):
            rows = [world.on_screen(p) for p in world.points(world.bird_parts(name))]
            self.assertTrue(all(0.02 < x < 0.98 and 0.02 < y < 0.98 for x, y, _ in rows), name)

    def test_he_stands(self):
        self.stands(1280, 1300, 1318)

    def test_the_lens_is_clear(self):
        self.check_lens()

    def test_nothing_pops(self):
        self.check_surprises()


if __name__ == "__main__":
    opening.run("prechorus1_take")
