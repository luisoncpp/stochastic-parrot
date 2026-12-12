"""What must hold physically in verse 1, B5 to B8, measured on the built shots. From blender/:

blender -b --factory-startup -P tests/physical/test_verse1_later.py
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opening  # noqa: E402
from opening import frames_of, world  # noqa: E402


class B5(opening.Shot, unittest.TestCase):
    name = "B5"

    def test_everything_rests_on_something(self):
        self.at(690)
        for name, under in (("table", "floor"), ("stool", "floor"), ("goban", "table"), ("chest_box", "table"), ("cup", "table")):
            thing = world.named(name)
            self.assertTrue(thing, name)
            self.assertLess(world.drop(world.lowest(thing), world.named(under)), 0.004, name)

    def test_the_lock_is_one_piece_and_locks_the_chest(self):
        self.at(664)
        self.near(world.named("lock_shackle"), world.named("chest_staple"), 0.012)
        for frame in (664, 678, 700):
            self.at(frame)
            self.assertTrue(world.crossing(world.named("lock_shackle"), world.named("lock_body")), frame)

    def test_a_claw_opens_the_lock(self):
        self.at(674)
        self.near(world.named("claw_", "toe_"), world.named("lock_wheel"), 0.012)

    def test_the_claw_sets_the_stone_down(self):
        self.at(740)
        self.assertTrue(world.named("stone_move"))
        rest = world.centre(world.named("stone_move")[0])
        for frame in range(740, 684, -1):
            self.at(frame)
            if abs(world.centre(world.named("stone_move")[0]) - rest).max() > 0.001:
                self.near(world.named("claw_", "toe_"), world.named("stone_move"), 0.01)
                break
        else:
            self.fail("the stone never moves")
        self.at(740)
        self.assertLess(world.drop(world.lowest(world.named("stone_move")), world.named("goban")), 0.002)

    def test_the_beak_stays_off_the_board(self):
        for frame in range(660, 741, 8):
            self.at(frame)
            self.near(world.named("goban"), world.named("table"), 0.01)
            self.assertGreater(world.gap(world.named("beak"), world.named("goban")), 0.03, frame)

    def test_the_leg_goes_round_everything(self):
        leg = ("trousers", "thigh", "shank", "toe", "claw")
        for frame in (664, 674, 680, 686, 692, 700, 706, 714):
            self.at(frame)
            legs = world.bird_parts(*leg)
            self.assertEqual(world.crossing(legs, world.named("chest", "goban") + world.bird_parts("beak")), [], frame)
            lifted = [o for o in legs if "_r" not in o.name and o.name != "trousers"]  # the right foot stands on the table
            self.assertEqual(world.crossing(lifted, world.named("table")), [], frame)

    def test_he_stands_on_the_table(self):
        self.stands(665, 672, 700, 738)
        self.assertGreater(opening.foot()[2], 0.7)

    def test_he_hops_clear_of_everything(self):
        for frame in range(680, 694):
            self.at(frame)
            solid = world.named("chest", "lock", "goban", "stone_bowl", "stones", "cup")
            self.assertEqual(world.crossing(world.bird_parts("torso", "skull", "beak", "toe", "claw", "shank", "thigh"), solid), [], frame)

    def test_he_plays_without_looking(self):
        self.at(704)
        skull, beak = (world.points(world.bird_parts(name)).mean(axis=0) for name in ("skull", "beak_upper"))
        board = world.centre(world.named("goban")[0])
        facing, there = ((b - a)[:2] / ((b - a)[:2] ** 2).sum() ** 0.5 for a, b in ((skull, beak), (skull, board)))
        self.assertLess(float(facing @ there), 0.5)
        eye, lid = (world.thickness(world.bird_parts(name)) for name in ("eye_1", "lid_1"))
        self.assertLess(eye, 0.35 * lid)  # shut: a line, thinner than the lid round it
        self.assertEqual(world.named("blindfold", "mask"), [])

    def test_nothing_pops(self):
        self.check_surprises()


class B6(opening.Shot, unittest.TestCase):
    name = "B6"

    def test_every_paper_is_held_by_two_hands(self):
        for frame in (742, 760, 775, 790, 805, 822):
            self.at(frame)
            papers = world.named("paper", "page")
            self.assertGreater(len(papers), 5)
            for paper in papers:
                holders = [h for h in world.hands_of(world.root_of(paper)) if world.gap([h], [paper]) < 0.012]
                self.assertEqual(len(holders), 2, (frame, paper.name))

    def test_the_last_page_covers_the_lens(self):
        self.at(frames_of("B6")[-1])
        seen = {world.first_hit(x, y).split(".")[0] for x in (0.01, 0.5, 0.99) for y in (0.01, 0.5, 0.99)}
        self.assertEqual({name for name in seen if not name.startswith("hand_")}, {"page"})

    def test_nothing_pops(self):
        self.check_surprises()


class B7(opening.Shot, unittest.TestCase):
    name = "B7"

    def test_he_holds_the_page_with_both_hands(self):
        for frame in frames_of("B7")[::6]:
            self.at(frame)
            self.assertTrue(world.named("page"))
            page = world.named("page")[0]
            for hand in world.hands_of(world.root_of(page)):
                self.near([hand], [page], 0.012)

    def test_it_starts_where_the_last_shot_ended(self):
        self.at(frames_of("B7")[0])
        seen = {world.first_hit(x, y).split(".")[0] for x in (0.1, 0.5, 0.9) for y in (0.1, 0.5, 0.9)}
        self.assertEqual(seen, {"page"})

    def test_nothing_pops(self):
        self.check_surprises()


class B8(opening.Shot, unittest.TestCase):
    name = "B8"

    def test_he_stands_on_the_perch_and_the_perch_on_the_floor(self):
        self.stands(980)
        self.assertLess(world.drop(world.lowest(world.named("perch")), world.named("floor")), 0.004)

    def test_the_box_is_light_in_the_slate_and_fits_him(self):
        import film.Private.lights as lights
        self.check_board(980)
        low, high = (world.on_screen((x, 5.01, z)) for x, z in lights.BOX)
        rows = [world.on_screen(p) for p in world.points(world.bird_parts("body", "wings", "toe_", "claw_", "head", "trousers"))[::9]]
        xs, zs = [r[0] for r in rows], [r[1] for r in rows]
        self.assertTrue(low[0] < min(xs) and max(xs) < high[0] and low[1] < min(zs) and max(zs) < high[1], (low, high, min(xs), max(xs), min(zs), max(zs)))
        self.assertLess(high[0] - low[0], 2.2 * (max(xs) - min(xs)))

    def test_people_are_seen_laughing(self):
        for frame in (910, 928):
            self.at(frame)
            seen = [o for o in world.named("gape") if world.in_frame(o)]
            self.assertGreaterEqual(len(seen), 2, frame)

    def test_the_laugh_is_one(self):
        self.at(950)
        self.assertEqual(len({round(mouth.scale.z, 4) for mouth in world.named("gape")}), 1)

    def test_his_eyes_come_to_us(self):
        self.at(1000)
        head = [world.on_screen(p) for p in world.points(world.bird_parts("skull"))]
        self.assertGreater((max(r[1] for r in head) - min(r[1] for r in head)) * 1080, 150)

    def test_the_grandmaster_walks_out(self):
        """Move 37: the stool is empty because he is walking to the side door, on the floor, in the last picture."""
        gone = []
        for frame in (660, 700, 730, 741):
            self.at(frame)
            (master,), shoes = world.people(), world.named("leg_shoe")
            self.assertEqual(len(shoes), 2, frame)
            self.assertLess(min(world.drop(world.lowest([shoe]), world.named("floor")) for shoe in shoes), 0.01, frame)
            body = [o for o in world.meshes() if world.part_of(o, master)]
            self.assertEqual(world.crossing(body, world.named("stool", "table")), [], frame)
            gone.append(float(master.location.x))
        self.assertEqual(gone, sorted(gone, reverse=True))
        self.assertTrue(world.in_frame(world.named("body_")[0]))

    def test_nothing_pops(self):
        self.check_surprises()


class Continuity(unittest.TestCase):
    def test_the_bench_and_the_lectern_stay_in_the_room(self):
        for name, frame in (("B1", 350), ("B2", 440), ("B5", 700), ("B8", 980)):
            opening.opened(name)(frame)
            for thing in ("bench", "lectern"):
                self.assertTrue(world.named(thing), f"{thing} in {name}")


if __name__ == "__main__":
    opening.run("verse1_later")
