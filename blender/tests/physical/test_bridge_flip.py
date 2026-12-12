"""What must hold physically in I5-I8. From blender/: blender -b --factory-startup -P tests/physical/test_bridge_flip.py [-- I8]"""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import opening  # noqa: E402
from opening import world  # noqa: E402
from film.Private import captive, revolve, shots_i5, shots_i8, tempo_bridge as song  # noqa: E402
from film.Private.clock import FPS, to_frame  # noqa: E402


def span(start, end):
    return range(math.ceil(start * FPS), math.floor(end * FPS) + 1)


def eye():
    return bpy.context.scene.camera.matrix_world.translation.copy()


class I5(opening.Shot, unittest.TestCase):
    name = "I5"

    def test_every_eye_tips_as_his_head_did_a_beat_before(self):
        for t in (173.5, 173.9, 174.2, 174.5):
            back = song.beat(song.count(t) - 1)
            self.assertAlmostEqual(shots_i5.echoed(t), shots_i5.tipped(back), places=6)
            self.at(t * FPS)
            self.assertEqual({round(o.rotation_euler.y, 5) for o in world.named("parked_slit")}, {round(shots_i5.ANGLE * shots_i5.tipped(back), 5)})

    def test_his_head_is_over_on_slow(self):
        self.assertLess(shots_i5.tipped(song.TILT), 0.01)
        self.assertGreater(shots_i5.tipped(song.SLOW), 0.85)


class I5B(opening.Shot, unittest.TestCase):
    name = "I5B"

    def test_the_hall_turns_and_he_and_the_lens_do_not(self):
        self.at(to_frame(song.FLIPS + 0.05))
        bird, lens, board, throne = world.centre(world.bird_parts("torso")[0]), eye(), world.centre(world.named("slate")[0]), world.centre(world.named("throne")[0])
        self.at(to_frame(song.STAGE + 0.6))
        self.assertLess(math.dist(bird, world.centre(world.bird_parts("torso")[0])), 0.01)
        self.assertLess(math.dist(throne, world.centre(world.named("throne")[0])), 1e-4)
        self.assertLess((lens - eye()).length, 0.01)
        there = world.centre(world.named("slate")[0])
        self.assertLess(math.dist((board[0], board[1]), (-there[0], -there[1])), 0.05)

    def test_it_docks_on_stage(self):
        self.assertAlmostEqual(shots_i5.turned(song.STAGE), -math.pi, places=4)
        self.assertGreater(shots_i5.turned(song.FLIP), -0.6 * math.pi)

    def test_his_feet_stay_on_the_lift(self):
        for t in (174.7, 175.2, 175.6, 176.4, 176.7, 177.1):
            self.at(to_frame(t))
            low = world.points(world.named("body_"))[:, 2].min()
            lift = world.points(world.named("floor_lift"))[:, 2].max()
            self.assertLess(abs(low - lift), 0.035, t)
        self.assertLess(math.hypot(shots_i5.STAND.x, shots_i5.STAND.y - revolve.AHEAD) + 0.25, revolve.PIT)

    def test_the_lift_goes_down_on_drop(self):
        self.assertEqual(shots_i5.sunk(song.DROP), 0.0)
        self.assertGreater(shots_i5.sunk(song.HEAVY), 0.85)


class I6(opening.Shot, unittest.TestCase):
    name = "I6"

    def test_he_and_the_bird_are_both_in_the_picture(self):
        self.at(to_frame(177.5))
        for part in (world.bird_parts("skull")[0], world.named("head_")[0]):
            x, y, _ = world.on_screen(world.centre(part))
            self.assertTrue(0.02 < x < 0.98 and 0.02 < y < 0.98, (part.name, x, y))


class I7(opening.Shot, unittest.TestCase):
    name = "I7"

    def test_it_falls_as_things_fall_and_lands_on_cage(self):
        self.assertAlmostEqual(captive.height(song.CAGE), 0.0, places=6)
        a, b, c = (captive.height(song.CAGE - k) for k in (0.3, 0.2, 0.1))
        self.assertAlmostEqual((a - 2 * b + c) / 0.01, -captive.GRAVITY, places=4)

    def test_it_lands_round_him_and_touches_nobody(self):
        for frame in span(song.CAGE - 0.4, song.SNAP - 0.05):
            self.at(frame)
            self.assertEqual(world.crossing(world.named("cage_bars", "cage_rings"), world.named("body_", "head_", "hand_", "fore_", "upper_")), [], frame)

    def test_it_stands_on_the_lift(self):
        self.at(to_frame(song.CAGE + 0.5))
        self.assertLess(abs(world.points(world.named("cage_rings"))[:, 2].min() + revolve.DEEP), 0.004)

    def test_no_bar_comes_into_the_lens(self):
        for frame in span(song.CAGE - 0.3, song.CAGE + 0.5):
            self.at(frame)
            self.assertGreater(world.gap([world.named("cage_rope")[0]], []), 1.0)
            spots = world.points(world.named("cage_bars", "cage_rings"))
            self.assertGreater(min(math.dist(tuple(eye()), p) for p in spots), 0.06, frame)

    def test_he_looks_down_from_the_throne(self):
        self.at(to_frame(179.2))
        x, y, _ = world.on_screen(world.centre(world.bird_parts("skull")[0]))
        self.assertTrue(0.02 < x < 0.98 and 0.02 < y < 0.98, (x, y))


class I8(opening.Shot, unittest.TestCase):
    name = "I8"

    def test_the_claw_is_on_the_shackle_while_it_closes(self):
        for frame in span(shots_i8.CLOSES[0], shots_i8.CLOSES[1]):
            self.at(frame)
            self.near(world.named("cage_shackle"), world.bird_parts("claw_", "toe_"), 0.008)

    def test_it_clicks_on_shut(self):
        self.assertLess(shots_i8.shackle(song.SHUT), 0.72)
        self.assertEqual(shots_i8.shackle(shots_i8.CLOSES[1]), 1.0)

    def test_the_taps_touch(self):
        for when in shots_i8.TAPS:
            self.at(when * FPS)
            self.near(world.named("cage_shackle", "cage_lock"), world.bird_parts("claw_", "toe_"), 0.01)

    def test_his_leg_is_a_leg(self):
        self.check_leg(*span(song.SNAP + 0.1, song.GOOD - 0.05)[::4])

    def test_he_stands_on_the_rim(self):
        for t in (180.0, 180.9, 182.2, 182.8):
            self.at(to_frame(t))
            toes = world.points([o for o in world.bird_parts("toe_", "claw_") if o.name.endswith("_r")])
            self.assertLess(abs(toes[:, 2].min()), 0.02, t)
            middle = captive.PIT.xy
            self.assertGreater(min((Vector(p[:2]) - middle).length for p in toes), revolve.PIT, t)

    def test_nothing_of_him_is_in_the_cage(self):
        for t in (180.0, 180.9, 181.6, 182.2, 182.8):
            self.at(to_frame(t))
            self.assertEqual(world.crossing(world.bird_parts("skull", "beak", "torso", "tail"), world.named("cage_")), [], t)

    def test_the_grin_is_whole_on_the_word(self):
        self.at(to_frame(song.GRIN + 0.2))
        x, y, _ = world.on_screen(world.centre(world.bird_parts("beak_upper")[0]))
        self.assertTrue(0.2 < x < 0.8 and 0.2 < y < 0.8, (x, y))


if __name__ == "__main__":
    opening.run("test_bridge_flip")
