"""What must hold physically in I1-I4. From blender/: blender -b --factory-startup -P tests/physical/test_bridge.py [-- I4]"""

import math
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import opening  # noqa: E402
from opening import world  # noqa: E402
from film.Private import armful, shots_i1, shots_i3, steps, shots_i4, tempo_bridge as song  # noqa: E402
from film.Private.clock import FPS, to_frame  # noqa: E402


def span(start, end):
    return range(math.ceil(start * FPS), math.floor(end * FPS) + 1)


class I1(opening.Shot, unittest.TestCase):
    name = "I1"

    def test_the_door_hides_him_until_it_opens(self):
        for t in (161.0, 161.7, song.BURSTS - 0.25):
            self.at(to_frame(t))
            x, y, _ = world.on_screen(world.centre(world.named("head_")[0]))
            self.assertIn("leaf", world.first_hit(x, y), t)

    def test_his_feet_show_under_the_door(self):
        self.at(to_frame(161.8))
        low = world.lowest(world.named("leg_shoe"))[2]
        self.assertLess(abs(low), 0.012)
        self.assertGreater(world.points(world.named("door_leaf"))[:, 2].min(), 0.025)

    def test_the_leaves_are_on_the_wall_on_the_downbeat(self):
        self.at(song.BURSTS * FPS)
        for leaf in world.named("door_leaf"):
            self.assertGreater(abs(leaf.rotation_euler.z), math.radians(140))

    def test_the_leaves_go_through_nobody(self):
        for frame in span(song.BURSTS - 0.25, song.BURSTS + 0.5):
            self.at(frame)
            self.assertEqual(world.crossing(world.named("door_leaf"), world.named("body_", "head_", "pile", "hand_", "fore_", "leg_")), [], frame)

    def test_both_hands_carry_the_pile(self):
        for t in (161.0, 162.4, 163.2, 164.1):
            self.at(to_frame(t))
            for hand in world.named("hand_"):
                self.near([hand], world.named("pile"), 0.006)

    def test_his_feet_do_not_slide(self):
        """A foot the walk says is down stays where it is, to the millimetre, until the walk lifts it."""
        before = {}
        for frame in span(song.NOW, song.THROWS - 0.05):
            self.at(frame)
            walked = shots_i1.walked(frame / FPS)
            shoes = world.named("leg_shoe")
            for side, shoe in enumerate(sorted(shoes, key=lambda o: o.name)):
                down = steps.foot(side, walked)[1] == 0.0
                spot = shoe.matrix_world.translation.copy()
                if down and before.get(side) is not None:
                    self.assertLess((spot - before[side]).length, 0.002, (frame, side))
                before[side] = spot if down else None


class I2(opening.Shot, unittest.TestCase):
    name = "I2"

    def pages(self):
        return world.named("armful_")

    def test_he_holds_them_until_the_throw(self):
        for frame in span(song.THROWS, armful.GONE - 0.02):
            self.at(frame)
            for hand in world.named("hand_"):
                self.near([hand], self.pages()[:6], 0.03)

    def test_they_fly_up_on_the_word(self):
        self.at(to_frame(song.THROWS + 0.5))
        self.assertGreater(world.points(self.pages())[:, 2].max(), 2.0)

    def test_every_page_lands_once_and_stays(self):
        papers = armful.Page
        self.assertTrue(papers)
        self.at(to_frame(169.5))
        before = {o.name: o.matrix_world.copy() for o in self.pages()}
        self.assertEqual(len(before), armful.COUNT)
        for thing in self.pages():
            points = world.points([thing])[:, 2]
            self.assertGreater(points.min(), 0.0, thing.name)
            self.assertLess(points.max(), 0.03, thing.name)
        self.at(to_frame(172.0))
        for thing in self.pages():
            self.assertLess((thing.matrix_world.translation - before[thing.name].translation).length, 1e-5)

    def test_no_page_goes_into_the_floor(self):
        for frame in span(song.THROWS, song.SCREAMING)[::4]:
            self.at(frame)
            self.assertGreater(world.points(self.pages())[:, 2].min(), -0.002, frame)

    def test_the_clip_is_at_the_lens_on_floor(self):
        self.at(to_frame(song.FLOOR_ + 0.02))
        clip, eye = world.named("thrown_clip")[0], bpy.context.scene.camera.matrix_world.translation
        self.assertLess((clip.matrix_world.translation - eye).length, 0.21)
        x, y, _ = world.on_screen(clip.matrix_world.translation)
        self.assertTrue(0.05 < x < 0.95 and 0.02 < y < 0.95)
        self.assertLess(world.drop(tuple(clip.matrix_world.translation), world.named("floor_")), 0.01)


class I3(unittest.TestCase):
    def test_the_reflection_says_what_he_said_a_beat_before(self):
        late = shots_i3.BEAT
        self.assertGreater(shots_i3.beak(167.56 + late), 0.9)
        self.assertGreater(shots_i3.beak(167.93 + late), 0.8)
        self.assertLess(shots_i3.beak(167.76 + late), 0.2)
        for t in (song.SCREAMING, 167.0, 167.5, 167.75, 168.75 + late, 169.4 + late, 170.0):
            self.assertEqual(shots_i3.beak(t), 0.0, t)

    def test_the_lens_he_is_in_fills_the_frame(self):
        at = opening.opened("I3")
        at(to_frame(169.8))
        person = [o for o in world.named("glasses_")][0]
        local = opening.film.Private.human.lens_spot(shots_i3.SIDE)
        x, y, depth = world.on_screen(person.matrix_world @ opening.bpy.context.scene.camera.matrix_world.translation.__class__(local))
        self.assertLess(math.hypot(x - 0.5, y - 0.5), 0.12)
        self.assertLess(depth, 0.2)


class I4(opening.Shot, unittest.TestCase):
    name = "I4"
    HELD = (shots_i4.GRAB[1] + 0.02, shots_i4.FREE[0] - 0.02)

    def test_both_hands_hold_him(self):
        for frame in span(*self.HELD):
            self.at(frame)
            for hand in world.named("hand_"):
                self.assertLess(world.gap([hand], world.bird_parts("torso", "wings", "body", "scapulars")), 0.012, frame)

    def test_no_hand_is_inside_his_head(self):
        for frame in span(*self.HELD):
            self.at(frame)
            self.assertEqual(world.crossing(world.named("hand_"), world.bird_parts("skull", "beak", "eye", "cere")), [], frame)

    def test_he_is_shaken_once_a_beat(self):
        tops = []
        for when in shots_i4.SHAKES:
            angles = [shots_i4.rock(when + k / 96) for k in range(-6, 30)]
            tops.append(max(angles) - min(angles))
        self.assertGreater(min(tops), 0.3)

    def test_nothing_moves_him_in_the_empty_bar(self):
        for t in (shots_i4.STOP + 0.05, song.CONFESS, song.FESS):
            self.assertLess(abs(shots_i4.rock(t)), 0.01)

    def test_nothing_of_him_goes_through_the_chief_or_the_throne(self):
        for frame in span(shots_i4.LIFT[0], shots_i4.FREE[1]):
            self.at(frame)
            self.assertEqual(world.crossing(world.bird_parts("beak", "skull", "claw_", "toe_"), world.named("head_", "body_")), [], frame)
            self.assertEqual(world.crossing(world.named("hand_", "fore_"), [o for o in world.named("throne") if o.name == "throne"]), [], frame)

    def test_his_tail_hangs_while_he_is_held_up(self):
        """Nothing lies under him in their hands: his tail hangs down along his back, below his feet, not out flat on a floor at their level."""
        for frame in span(shots_i4.LIFT[1], shots_i4.LOWER[0]):
            self.at(frame)
            tail = world.bird_parts("tail")
            spots = world.points(tail)
            along = np.linalg.svd(spots - spots.mean(axis=0), full_matrices=False)[2][0]
            self.assertGreater(math.degrees(math.asin(abs(along[2]))), 40, frame)
            self.assertLess(spots[:, 2].min(), world.lowest(world.bird_parts("claw_", "toe_"))[2] - 0.05, frame)
            self.assertEqual(world.crossing(tail, world.bird_parts("trousers", "thigh", "shank", "toe_", "claw_")), [], frame)

    def test_his_tail_goes_through_no_throne(self):
        for frame in span(shots_i4.LIFT[0], shots_i4.LOWER[1] + 0.1):
            self.at(frame)
            self.assertEqual(world.crossing(world.bird_parts("tail"), [o for o in world.named("throne") if o.name == "throne"]), [], frame)

    def test_he_is_back_on_his_seat_at_the_cut(self):
        self.assertEqual(shots_i4.lifted(shots_i4.LOWER[1]), 0.0)
        self.assertLess(shots_i4.FREE[1], song.TILTS + 0.05)


if __name__ == "__main__":
    opening.run("test_bridge")
