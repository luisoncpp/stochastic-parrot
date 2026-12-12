"""What must hold in F8, measured on the built shot. From blender/:

blender -b --factory-startup -P tests/physical/test_verse2_f8.py
"""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import opening  # noqa: E402
from mathutils import Vector  # noqa: E402
from film.Private import shots_v2_f8 as f8, tempo2  # noqa: E402
from film.Private.clock import FPS, darkness  # noqa: E402
from opening import world  # noqa: E402

FIRST, END = opening.frames_of("F8").start, opening.frames_of("F8").stop
GLANCE = round((f8.LOOK[1] + f8.AWAY[0]) / 2 * FPS)   # the middle of the glance


def pundit_parts():
    roots = [o for o in bpy.data.objects if o.name.startswith("pundit")]
    return [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and any(world.part_of(o, r) for r in roots)]


class F8(opening.Shot, unittest.TestCase):
    name = "F8"

    def test_he_stands_on_the_desk(self):
        self.stands_on_desk(FIRST, GLANCE, END - 1)

    def stands_on_desk(self, *frames):
        for frame in frames:
            self.at(frame)
            self.assertLess(world.drop(opening.foot(), world.named("table_rostrum")), 0.015, frame)

    def test_the_set_is_bolted_to_the_desk(self):
        self.at(GLANCE)
        self.assertLess(world.drop(world.lowest(world.named("monitor_post")), world.named("table_rostrum")), 0.002)
        self.near(world.named("monitor_post"), world.named("monitor_case"), 0.004)

    def test_the_pundits_stay_in_their_box(self):
        root = bpy.data.objects["monitor_root"]
        for frame in range(FIRST, END, 13):
            self.at(frame)
            back = np.array(root.matrix_world.inverted())
            box, crew = (world.points(things) @ back[:3, :3].T + back[:3, 3] for things in (world.named("monitor_case"), pundit_parts()))
            self.assertTrue((crew.min(axis=0) > box.min(axis=0) - 0.001).all(), (frame, crew.min(axis=0) - box.min(axis=0)))
            self.assertTrue((crew.max(axis=0) < box.max(axis=0) + 0.001).all(), (frame, crew.max(axis=0) - box.max(axis=0)))

    def test_they_are_tiny_and_wholly_in_the_picture(self):
        self.at(GLANCE)
        spots = [world.on_screen(p) for p in world.points(world.named("monitor_case"))]
        self.assertGreater(min(x for x, _, _ in spots), 0.6)
        self.assertLess(max(x for x, _, _ in spots), 0.99)
        self.assertGreater(min(y for _, y, _ in spots), 0.0)

    def test_he_glances_and_looks_away(self):
        def toward(frame):
            self.at(frame)
            beak = world.centre(next(o for o in world.bird_parts("beak", "upper", "mandible")))
            skull = world.centre(next(o for o in world.bird_parts("head", "skull")))
            ahead = Vector(beak - skull).to_2d().normalized()
            return ahead.dot((Vector(world.centre(world.named("monitor_case")[0])) - Vector(skull)).to_2d().normalized())
        self.assertGreater(toward(GLANCE), 0.95)
        self.assertGreater(toward(round(tempo2.WORDS["panel"] * FPS)), 0.95)
        self.assertLess(toward(math.ceil(tempo2.WORDS["still"] * FPS) + 8), 0.6)
        self.assertLess(toward(FIRST), 0.6)
        self.assertLess(toward(END - 1), 0.6)

    def test_the_pundits_wear_different_jackets(self):
        self.at(FIRST)
        bodies = [o for o in pundit_parts() if o.data.name.startswith("body_")]
        outfits = [{m.name for m in o.data.materials} for o in bodies]
        self.assertEqual(len(bodies), 3)
        for a, b in ((0, 1), (1, 2), (0, 2)):
            self.assertGreaterEqual(len(outfits[a] - outfits[b]), 2, (a, b))

    def test_his_feet_are_in_the_picture(self):
        for frame in (FIRST, GLANCE, END - 1):
            self.at(frame)
            for x, y, _ in (world.on_screen(p) for p in world.points(world.bird_parts("toe_"))):
                self.assertTrue(0.02 < x < 0.98 and 0.02 < y < 0.98, (frame, x, y))

    def test_his_plumage_is_as_dark_as_the_story_is(self):
        self.at(FIRST)
        node = next(n for m in bpy.data.materials if m.name.startswith("plumage") for n in m.node_tree.nodes if n.name == "feathers_dark")
        self.assertAlmostEqual(node.outputs[0].default_value, darkness(FIRST / FPS), delta=0.01)

    def test_nothing_pops(self):
        self.assertEqual(world.surprises(self.at, range(FIRST, END, 2), opening.FACE), [])


if __name__ == "__main__":
    opening.run(__file__)
