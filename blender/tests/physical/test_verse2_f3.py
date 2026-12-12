"""F3: the craft holds together at every angle, the dish ends on the light, and the blackout leaves one light."""

import math
import os
import sys
import unittest

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import opening  # noqa: E402
import world  # noqa: E402
from film.Private import shots_v2_f3 as f3  # noqa: E402
from film.Private.tempo2 import at, cut  # noqa: E402

def lip():
    """(x, y) of the dish's lip in the picture, 0 to 1: its points farthest out from the dish's axis."""
    dish = world.named("dish")[0]
    spots = [v.co for v in dish.data.vertices if math.hypot(v.co.x, v.co.z) > 1.15]
    return [world.on_screen(dish.matrix_world @ spot)[:2] for spot in spots]


def disc():
    """Centre and radius of the disc, in frame widths for the radius."""
    across, up = zip(*lip())
    return (max(across) + min(across)) / 2, (max(up) + min(up)) / 2, (max(across) - min(across)) / 2


FIRST, END = opening.frames_of("F3")[0], opening.frames_of("F3")[-1]


class F3(opening.Shot, unittest.TestCase):
    name = "F3"

    def test_the_craft_holds_together(self):
        for frame in range(FIRST, END, 8):
            self.at(frame)
            chain = [world.named(name) for name in ("dish", "hub", "fork", "turntable", "bus")]
            for some, others in zip(chain, chain[1:]):
                self.near(some, others, 0.02)

    def check_crossing(self, some, others):
        cut = {}
        for frame in range(FIRST, END + 1, 2):
            self.at(frame)
            for pair in world.crossing(world.named(some), world.named(*others)):
                cut.setdefault(pair, frame)
        self.assertEqual(cut, {})

    def test_the_dish_misses_what_holds_it(self):
        self.check_crossing("dish", ("bus", "turntable", "fork"))

    def test_the_hub_misses_the_turntable_and_the_body(self):
        self.check_crossing("hub", ("bus", "turntable"))

    def test_the_turntable_turns_clear_of_the_fork_s_body(self):
        self.check_crossing("fork", ("bus",))

    def test_the_opening_disc_is_where_f2_s_coin_ends(self):
        self.at(FIRST)
        x, y, radius = disc()
        print("DISC", round(x, 4), round(y, 4), round(radius, 4))
        self.assertAlmostEqual(x, 0.5, delta=0.002)
        self.assertAlmostEqual(y, 0.5, delta=0.002)
        self.assertAlmostEqual(radius, 0.336, delta=0.002)

    def test_the_disc_fills_the_first_frame(self):
        self.at(FIRST)
        for x, y in ((0.5, 0.03), (0.5, 0.97), (0.28, 0.5), (0.72, 0.5)):
            self.assertIn("dish", str(world.first_hit(x, y)))

    def test_the_dish_ends_on_the_light(self):
        self.at(END)
        dish = world.named("dish")[0]
        axis = (dish.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        self.assertGreater(axis.dot(f3.LAST.normalized()), 0.96)

    def test_the_grid_goes_out_late_and_one_light_stays_in_frame(self):
        dark = bpy.data.materials
        self.at(FIRST)
        self.at(END)
        skin = next(m for m in dark if "nightside" in m.name)
        self.assertEqual(skin.node_tree.nodes["dark"].outputs[0].default_value, 1.0)
        x, y = world.on_screen(f3.LAST)[:2]
        self.assertTrue(0.55 < x < 0.9 and 0.2 < y < 0.8, (x, y))
        self.assertEqual(f3.dark(at(2, 1.9)), 0.0)
        self.assertLess(f3.dark(at(2, 4.9)), 1.0)

    def test_the_one_light_is_alone_long_enough(self):
        self.assertEqual(f3.dark(cut(3) - 0.5), 1.0)

    def test_the_disc_is_held_for_the_match(self):
        spots = []
        for frame in range(FIRST, FIRST + 4):
            self.at(frame)
            spots.append(disc())
        for spot in spots:
            self.assertLess(max(abs(a - b) for a, b in zip(spot, spots[0])), 0.01)

    def test_the_light_is_on_the_near_side(self):
        self.at(END)
        eye = bpy.context.scene.camera.matrix_world.translation
        self.assertLess((f3.LAST - eye).dot(f3.LAST - f3.nightside.CENTRE), 0)

    def test_nothing_pops(self):
        self.check_surprises()


if __name__ == "__main__":
    opening.run("verse2_f3")
