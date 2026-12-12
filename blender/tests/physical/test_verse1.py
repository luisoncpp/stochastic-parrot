"""What must hold physically in verse 1, B1 and B2, measured on the built shots. From blender/:

blender -b --factory-startup -P tests/physical/test_verse1.py
"""

import os
import sys
import unittest

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opening  # noqa: E402
from opening import world  # noqa: E402


class B1(opening.Shot, unittest.TestCase):
    name = "B1"

    def test_hands_carry_the_ribbon_until_it_is_on_him(self):
        for frame in (330, 334, 338, 344, 350):
            self.at(frame)
            holder = world.root_of(next(o for o in world.named("hand_") if world.gap([o], world.named("ribbon")) < 0.02))
            for hand in world.hands_of(holder):
                self.near([hand], world.named("ribbon"), 0.02)

    def test_the_medal_clears_his_face(self):
        for frame in range(330, 358, 2):
            self.at(frame)
            self.assertGreater(world.gap(world.named("medal"), world.named("beak_upper")), 0.005, frame)

    def test_the_one_with_the_medal_stands_clear_of_him(self):
        for frame in (332, 345, 356, 400):
            self.at(frame)
            giver = min(world.people(), key=lambda r: (r.location - world.bird().location).length)
            solid = [o for o in bpy.data.objects if world.part_of(o, giver) and o.type == "MESH" and not o.name.startswith("hand")]
            self.assertEqual(world.crossing(solid, world.bird_parts("tail", "torso", "skull", "wings", "beak")), [], frame)

    def test_the_medal_hangs_on_his_breast_in_the_picture(self):
        self.at(380)
        self.near(world.named("medal"), world.named("body"), 0.09)
        self.assertTrue(world.in_frame(world.named("medal")[0]))

    def test_his_leg_is_not_stretched_and_he_looks_at_it(self):
        self.check_leg(376, 384, 392, 400, 408)
        self.look_down(384, 400)

    def test_he_really_writes(self):
        close = 0
        for frame in range(376, 406, 2):
            self.at(frame)
            self.near(world.named("chalk"), world.named("toe"), 0.012)
            close += world.gap(world.named("chalk"), world.named("slate")) < 0.006
        self.assertGreater(close, 9)

    def test_the_clapping_hands_meet(self):
        best = {}
        for frame in range(376, 410):
            self.at(frame)
            for root in world.people():
                left, right = world.hands_of(root)
                best[root.name] = min(best.get(root.name, 9), world.gap([left], [right]))
        self.assertGreaterEqual(len(best), 2)
        self.assertLess(max(best.values()), 0.012, best)

    def test_he_is_clear_of_the_board_and_of_his_own_leg(self):
        for frame in (376, 384, 392, 400, 408):
            self.at(frame)
            foot = world.bird_parts("claw", "toe", "beak")
            self.assertEqual(world.crossing(foot, world.named("slate")), [], frame)
            self.assertEqual(world.crossing(world.bird_parts("beak"), world.bird_parts("trousers", "thigh")), [], frame)

    def test_he_stands_on_the_bench(self):
        self.stands(340, 380, 405)
        self.assertGreater(opening.foot()[2], 0.95)

    def test_the_medal_is_a_humans_and_stays_out_of_his_leg(self):
        for frame in (352, 360, 380, 400):
            self.at(frame)
            spots = world.points(world.named("medal_boss"))
            self.assertGreater(2 * float(((spots - spots.mean(axis=0)) ** 2).sum(axis=1).max() ** 0.5), 0.04, frame)
            self.assertEqual(world.crossing(world.named("medal"), world.bird_parts("thigh", "shank", "toe", "claw", "torso")), [], frame)

    def test_the_chart_is_light_in_the_slate(self):
        self.check_board(400)
        self.assertTrue([i for i in world.images_on(world.named("slate")[0]) if "bars" in i.filepath])

    def test_the_first_picture_is_the_ribbon(self):
        self.at(330)
        seen = [world.first_hit(x, y) for x in (0.3, 0.5, 0.7) for y in (0.2, 0.5, 0.8)]
        self.assertGreaterEqual(sum(name.startswith(("ribbon", "medal")) for name in seen), 7, seen)

    def test_nothing_pops(self):
        self.check_surprises()


class B2(opening.Shot, unittest.TestCase):
    name = "B2"

    def test_he_stands_on_the_bench(self):
        self.stands(414, 450, 490)
        self.assertGreater(opening.foot()[2], 0.95)

    def test_his_face_is_bare_and_seen(self):
        self.at(440)
        rows = [world.on_screen(p) for p in world.points(world.bird_parts("skull"))]
        self.assertGreater(max(y for _, y, _ in rows) - min(y for _, y, _ in rows), 0.13)
        self.assertTrue(all(0 < x < 1 and 0 < y < 1 for x, y, _ in rows))

    def test_he_is_clear_of_the_board_and_of_his_own_leg(self):
        for frame in (414, 424, 432, 440, 448):
            self.at(frame)
            foot = world.bird_parts("claw", "toe", "beak")
            self.assertEqual(world.crossing(foot, world.named("slate")), [], frame)
            self.assertEqual(world.crossing(world.bird_parts("beak"), world.bird_parts("trousers", "thigh")), [], frame)

    def test_his_leg_is_not_stretched_and_he_looks_at_it(self):
        self.check_leg(414, 420, 426, 432, 438, 446)
        self.look_down(426, 440)

    def test_the_chalk_draws_the_circle(self):
        for frame in range(422, 446, 4):
            self.at(frame)
            self.near(world.named("chalk"), world.named("slate"), 0.006)
            self.near(world.named("chalk"), world.named("toe"), 0.012)

    def test_a_hand_holds_the_clipboard_and_another_the_pen(self):
        for frame in (415, 440, 470, 490):
            self.at(frame)
            self.near(world.named("hand_"), world.named("clipboard"), 0.012)
            self.near(world.named("hand_"), world.named("pen"), 0.006)

    def test_the_pen_makes_the_tick(self):
        before = None
        for frame in range(455, 494):
            self.at(frame)
            now = len(world.named("tick"))
            if before is not None and now > before:
                self.near(world.named("pen"), world.named("clipboard"), 0.004)
            before = now
        self.assertGreater(before, 0)

    def test_a_paperclip_holds_the_pages(self):
        self.at(480)
        self.near(world.named("paperclip"), world.named("clipboard"), 0.004)

    def test_the_board_keeps_its_writing(self):
        self.check_board(440)

    def test_nothing_pops(self):
        self.check_surprises(forgiven=("tick",))


if __name__ == "__main__":
    opening.run("verse1")
