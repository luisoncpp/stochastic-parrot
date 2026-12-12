"""What must hold physically in the intro, measured on the built shots. From blender/:

blender -b --factory-startup -P tests/physical/test_intro.py
"""

import os
import sys
import unittest
from itertools import product

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(os.path.dirname(HERE))]
sys.dont_write_bytecode = True

import world  # noqa: E402
from opening import foot, opened, run  # noqa: E402


class Board(unittest.TestCase):
    def test_what_is_drawn_lies_in_the_slate(self):
        for name, frame in (("A1", 60), ("A2", 150), ("A4", 280)):
            opened(name)(frame)
            self.assertEqual(world.named("stroke"), [], name)
            self.assertTrue(world.images_on(world.named("slate")[0]), name)

    def test_the_drawing_is_still_there_later(self):
        pictures = []
        for name, frame in (("A2", 200), ("A4", 280)):
            opened(name)(frame)
            images = world.images_on(world.named("slate")[0])
            self.assertTrue(images, name)
            pictures.append(os.path.basename(images[0].filepath))
        self.assertEqual(*pictures)


class A1(unittest.TestCase):
    def test_his_toes_stay_out_of_the_slate_and_the_bench(self):
        at = opened("A1")
        for frame in (6, 14, 26, 40, 60):
            at(frame)
            toes = world.bird_parts("toe", "claw")
            self.assertEqual(world.crossing(toes, world.named("slate")), [], frame)
            self.assertLess(world.drop(foot(), world.named("bench")), 0.015, frame)

    def test_the_bench_stands_clear_of_the_board_and_its_tray(self):
        opened("A1")(20)
        self.assertEqual(world.crossing(world.named("bench"), world.named("slate", "shell_board_frame")), [])

    def test_a_claw_holds_the_chalk_and_the_tip_is_on_the_slate(self):
        at = opened("A1")
        for frame in (6, 14, 20, 26, 40, 50, 60):  # while he writes
            at(frame)
            chalk = world.named("chalk")
            self.assertLess(world.gap(chalk, world.named("toe")), 0.012, frame)
            self.assertLess(world.gap(chalk, world.named("slate")), 0.006, frame)


class A2(unittest.TestCase):
    def test_nothing_hangs_in_the_air(self):
        opened("A2")(160)
        solid = world.named("bowl", "floor", "bench", "hand", "desk")
        for thing in world.named("sheet", "pen", "page"):
            self.assertLess(world.drop(world.lowest([thing]), solid), 0.01, thing.name)

    def test_he_stands_on_something(self):
        at = opened("A2")
        for frame in (90, 130, 200):
            at(frame)
            self.assertLess(world.drop(foot(), world.named("bench", "floor")), 0.015, frame)

    def test_the_room_is_full(self):
        opened("A2")(200)
        self.assertGreater(len(world.shown_people()), 80)


class A3(unittest.TestCase):
    def test_the_cage_stands_on_the_desk(self):
        opened("A3")(220)
        cage = world.points(world.named("cage"))
        for spot in cage[cage[:, 2] < cage[:, 2].min() + 0.004][::7]:
            self.assertLess(world.drop(spot, world.named("bowl")), 0.01)

    def test_the_door_moves_only_when_a_finger_pushes_it(self):
        at = opened("A3")
        at(212)
        rest = world.named("door")[0].rotation_euler.z
        for frame in range(213, 262):
            at(frame)
            if abs(world.named("door")[0].rotation_euler.z - rest) > 0.01:
                self.assertLess(world.gap(world.named("hand"), world.named("door")), 0.02, frame)
                return
        self.fail("the door never moves")

    def test_his_hands_rest_on_the_desk_and_not_in_it(self):
        at = opened("A3")
        at(258)
        chief = [o for o in world.named("hand") if "#6E4B30" in o.name or "bald" in o.name]
        self.assertEqual(len(chief), 2)
        for hand in chief:
            low = world.lowest([hand])
            self.assertLess(world.drop(low, world.named("bowl", "clipboard", "pen")), 0.02, hand.name)
            self.assertGreater(low[2], 0.45 + 0.8 - 0.004, hand.name)

    def test_the_rows_behind_are_full(self):
        opened("A3")(230)
        self.assertGreater(len(world.shown_people()), 40)


class A4(unittest.TestCase):
    def test_he_stands_on_the_lectern_until_he_springs(self):
        at = opened("A4")
        for frame in (266, 275, 284):
            at(frame)
            self.assertLess(world.drop(foot(), world.named("lectern")), 0.02, frame)

    def test_the_wings_beat_as_he_rises(self):
        at, spans = opened("A4"), []
        for frame in range(290, 306):
            at(frame)
            across = world.points(world.named("wings"))[:, 0]
            spans.append(float(across.max() - across.min()))
        self.assertLess(max(spans), 1.0, "the full span is C4's")
        turns = sum((b - a) * (c - b) < 0 and abs(c - b) > 0.02 for a, b, c in zip(spans, spans[1:], spans[2:]))
        self.assertGreaterEqual(turns, 2)


class Continuity(unittest.TestCase):
    def test_the_bench_and_the_lectern_stay_in_the_room(self):
        for name, frame in (("A2", 200), ("A4", 280)):
            opened(name)(frame)
            for thing in ("bench", "lectern"):
                self.assertTrue(world.named(thing), f"{thing} in {name}")

    def test_the_light_does_not_jump_inside_the_take(self):
        levels = []
        for name, frame in (("A1", 82), ("A2", 83)):
            opened(name)(frame)
            levels.append(sorted(round(o.data.energy, 2) for o in bpy.data.objects if o.type == "LIGHT"))
        self.assertEqual(*levels)

    def test_the_camera_does_not_jump_inside_the_take(self):
        spots = []
        for name, frame in (("A1", 82.8), ("A2", 82.8)):
            opened(name)(frame)
            spots.append([*bpy.context.scene.camera.location, bpy.context.scene.camera.data.lens])
        for a, b in zip(*spots):
            self.assertAlmostEqual(a, b, delta=0.01)


class Feather(unittest.TestCase):
    def test_it_comes_at_the_lens_without_jumping(self):
        at, far = opened("A4"), []
        for frame in range(304, 330):
            at(frame)
            far.append((world.named("feather")[0].location - bpy.context.scene.camera.location).length)
        self.assertLess(max(a / b for a, b in zip(far, far[1:])), 1.3)
        self.assertLess(far[-1], 0.04)

    def test_it_covers_the_whole_picture_at_the_end(self):
        opened("A4")(329)
        for x, y in product((0.02, 0.5, 0.98), repeat=2):
            self.assertTrue(world.first_hit(x, y).startswith("feather"), (x, y))

    def test_it_comes_into_the_frame_from_outside(self):
        at = opened("A4")
        first = next(f for f in range(290, 330) if at(f) or world.named("feather"))
        self.assertFalse(world.in_frame(world.named("feather")[0]), first)


run("intro")
