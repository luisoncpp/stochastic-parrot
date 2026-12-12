"""Chorus 1, D1-D4: who stands on what, what the screens hang on, that the shadow is cast, that the tick is a hand's.

blender -b --factory-startup -P tests/physical/test_chorus1.py [-- D4]
"""

import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import opening  # noqa: E402
import unittest  # noqa: E402
import world  # noqa: E402
from film.Private import tempo  # noqa: E402

SQUARE = ("landing_square", "landing_joints")


def frame(t):
    return round(t * 24)


class D1(opening.Shot, unittest.TestCase):
    name = "D1"

    def test_he_stands_on_the_square(self):
        for f in (1442, 1456, 1470):
            self.at(f)
            self.assertLess(world.drop(opening.foot(), world.named(*SQUARE)), 0.015, f)

    def test_every_screen_is_fixed_to_a_tower(self):
        self.at(1456)
        screens = world.named("billboard")
        self.assertEqual(len(screens), 4)
        for screen in screens:
            self.assertLess(world.gap([screen], world.named("city")), 0.05, screen.name)

    def test_the_screens_are_in_the_picture(self):
        self.at(1466)
        self.assertGreaterEqual(sum(world.in_frame(o) for o in world.named("billboard")), 3)


class D2(opening.Shot, unittest.TestCase):
    name = "D2"

    def test_he_never_sinks_into_the_square(self):
        for f in range(frame(tempo.WATCH) + 1, 1500, 2):
            self.at(f)
            self.assertGreater(opening.foot()[2], world.points(world.named("landing_square"))[:, 2].max() - 0.012, f)

    def test_he_is_in_the_picture_all_the_way(self):
        for f in range(1469, 1550, 4):
            self.at(f)
            x, y, depth = world.on_screen(world.centre(world.bird_parts("torso")[0]))
            self.assertTrue(0.05 < x < 0.95 and 0.02 < y < 0.95 and depth > 0, (f, x, y))

    def test_the_dark_has_spread_by_nation(self):
        self.at(frame(tempo.NATION) + 4)
        clocks = {n.outputs[0].default_value for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type == "VALUE" and n.name.startswith("dark")}
        self.assertEqual(len(clocks), 1)
        self.assertTrue(0.97 < clocks.pop() < 1.2)


class D3(opening.Shot, unittest.TestCase):
    name = "D3"

    def test_they_stand_on_the_square(self):
        self.at(1580)
        for person in world.people():
            shoes = [o for o in world.named("body_") if world.part_of(o, person)]
            self.assertLess(world.drop(world.lowest(shoes), world.named(*SQUARE)), 0.02)

    def test_his_shadow_falls_on_them(self):
        """Some ray from the last lamp to a face is stopped by the bird."""
        from film.Private.shots_d2 import LAST_LAMP
        stopped = set()
        for f in range(1589, 1624, 2):
            self.at(f)
            graph = bpy.context.evaluated_depsgraph_get()
            for head in world.named("head_"):
                way = head.matrix_world.translation + head.matrix_world.to_3x3() @ __import__("mathutils").Vector((0, 0, 0.12)) - LAST_LAMP
                hit, _, _, _, thing, _ = bpy.context.scene.ray_cast(graph, LAST_LAMP, way.normalized())
                if hit and world.part_of(thing, world.bird()):
                    stopped.add(head.name)
        self.assertGreaterEqual(len(stopped), 3, stopped)


class D4(opening.Shot, unittest.TestCase):
    name = "D4"

    def test_they_kneel_on_the_square(self):
        self.at(1690)
        for person in world.people():
            legs = [o for o in world.named("body_") if world.part_of(o, person)]
            self.assertLess(world.drop(world.lowest(legs), world.named(*SQUARE)), 0.025)

    def test_they_stand_before_they_kneel(self):
        self.at(1640)
        self.assertTrue(all("stand" in o.data.name for o in world.named("body_")))
        for person in world.people():
            legs = [o for o in world.named("body_") if world.part_of(o, person)]
            self.assertLess(world.drop(world.lowest(legs), world.named(*SQUARE)), 0.025)

    def test_hands_hold_the_board_and_the_pen(self):
        for f in (1640, 1690, 1712):
            self.at(f)
            holder = world.root_of(world.named("clipboard")[0])
            self.near(world.hands_of(holder), world.named("clipboard"), 0.004)
            self.near(world.hands_of(holder), world.named("pen"), 0.006)

    def test_the_nib_is_on_the_form_while_the_tick_is_drawn(self):
        for f in (frame(tempo.HUSH[0] + 0.07), frame(tempo.HUSH[0] + 0.15)):
            self.at(f)
            self.near(world.named("pen"), world.named("clipboard"), 0.004)

    def test_the_tick_is_drawn_in_the_silence(self):
        self.at(frame(tempo.HUSH[0]) - 1)
        self.assertEqual(world.named("tick"), [])
        self.at(frame(tempo.HUSH[1]))
        self.assertGreater(len(world.named("tick")), 10)

    def test_only_the_tick_moves_in_the_silence(self):
        self.at(frame(tempo.HUSH[0]))
        self.assertEqual([o.name for o in world.named("gape") if not o.hide_render], [])


if __name__ == "__main__":
    opening.run("chorus1")
