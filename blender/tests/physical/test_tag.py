"""What must hold physically in the tag (E1), measured on the built shot. From blender/:

blender -b --factory-startup -P tests/physical/test_tag.py
"""

import math
import os
import sys
import unittest

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opening  # noqa: E402
from opening import film, frames_of, world  # noqa: E402
from film.Private import drawing, pictures, rescale, shots_v2_tag as tag, steps, tempo2  # noqa: E402

FIRST, END, _ = film.SHOTS["E1"]
LETS_GO = math.floor(tag.LETS_GO * film.FPS)


def seen(spot):
    """Where a point is in the picture, 0 to 1 from its low left corner."""
    return world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(spot))[:2]


def pixels(*names):
    """(across, up, (red, green, blue)) of every third pixel of one of the textures."""
    image = bpy.data.images.load(pictures.path_of(*names), check_existing=False)
    wide, tall = image.size
    tones = np.array(image.pixels[:]).reshape(tall, wide, 4)[::3, ::3, :3]
    bpy.data.images.remove(image)
    return [(3 * u / wide, 3 * v / tall, tone) for v, row in enumerate(tones.tolist()) for u, tone in enumerate(row)]


class Tag(opening.Shot, unittest.TestCase):
    name = "E1"

    def chief(self):
        return world.named("body_stand")[0].parent

    def hands(self):
        return [h for h in world.named("hand_") if h.parent == self.chief()]

    def test_his_hand_is_on_the_chair_until_he_lets_go(self):
        for frame in range(FIRST, LETS_GO + 1, 2):
            self.at(frame)
            self.near(self.hands(), world.named("swivel"), 0.03)

    def test_the_hand_and_the_arm_are_not_inside_the_chair(self):
        for frame in range(FIRST, FIRST + 60, 4):
            self.at(frame)
            arms = [o for o in world.named("upper", "fore") if o.parent == self.chief()]
            self.assertTrue(arms)
            self.assertEqual(world.crossing(arms, world.named("swivel")), [], frame)

    def test_the_chair_only_slows_down_once_it_is_free_and_stops_in_time(self):
        speeds = [abs(tag.turn(t + 0.01) - tag.turn(t)) for t in (tag.LETS_GO + 0.02 + k * 0.1 for k in range(50))]
        self.assertEqual(speeds, sorted(speeds, reverse=True))
        self.assertAlmostEqual(tag.turn(tag.LANDS - tempo2.BEAT), tag.turn(tempo2.START), places=3)

    def test_everybody_sits_on_a_chair_at_the_table(self):
        self.at(FIRST + 100)
        bodies, chairs = world.named("body_sit"), world.named("chair")
        self.assertEqual((len(bodies), len(chairs)), (6, 6))
        for body in bodies:
            self.near([body], chairs, 0.03)
            self.near([h for h in world.named("hand_") if h.parent == body.parent], world.named("table", "page"), 0.04)
            self.assertEqual(world.crossing([body], [o for o in world.named("table", "body_sit") if o != body]), [])

    def test_the_chart_is_a_picture_that_is_rescaled_on_the_last_beat(self):
        self.assertEqual(world.named("stroke", "bar", "axis"), [])
        shown = []
        for frame in (FIRST, round(tag.LANDS * film.FPS), END - 1):
            self.at(frame)
            names = [os.path.normpath(i.filepath) for i in world.images_on(world.named("slate")[0])]
            shown += [os.path.basename(n) for n in names if "tagchart" in n]
        self.assertEqual(len(shown), 3)
        self.assertEqual(shown[1], f"{rescale.LANDS:03d}.png")
        self.assertLess(int(shown[0][:3]), rescale.LANDS - 16)

    def test_feet_are_on_the_floor_and_the_planted_one_stays(self):
        before = None
        for frame in range(FIRST, FIRST + 70):
            self.at(frame)
            shoes = sorted(world.named("leg_shoe"), key=lambda o: o.name)
            lows = [world.lowest([shoe])[2] for shoe in shoes]
            self.assertLess(abs(min(lows)), 0.012, frame)
            spots = [shoe.location.copy() for shoe in shoes]
            if before:
                self.assertLess(min((a - b).length for a, b in zip(spots, before)), 0.002, frame)
            before = spots

    def test_the_legs_reach_the_feet_and_the_hips(self):
        for frame in range(FIRST, FIRST + 70, 3):
            self.at(frame)
            for kind, long in (("leg_thigh", steps.THIGH), ("leg_shin", steps.SHIN)):
                self.assertEqual(len(world.named(kind)), 2, long)
            self.near(world.named("leg_shin")[:1], world.named("leg_shoe"), 0.03)
            self.near(world.named("leg_shin")[1:], world.named("leg_shoe"), 0.03)
            self.near(world.named("leg_hips"), world.named("body_stand"), 0.03)

    def test_he_goes_through_nothing(self):
        for frame in range(FIRST, FIRST + 80, 3):
            self.at(frame)
            mine = world.named("body_stand", "leg_")
            self.assertEqual(world.crossing(mine, world.named("swivel", "base_swivel", "table", "chair")), [], frame)

    def test_he_is_out_of_frame_before_the_chair_stops(self):
        self.at(round((tag.LETS_GO + tag.SPIN) * film.FPS))
        self.assertGreater(tag.walked(tag.LETS_GO + tag.SPIN), 3.0)

    def test_the_chart_fills_a_good_third_of_the_picture_over_every_seated_head(self):
        self.at(FIRST + 130)
        (x, z), (wide, tall) = rescale.CHART
        foot = z + 0.06 * rescale.SCALE
        left, right, top = (seen((x + u * wide, drawing.FACE, v)) for u, v in ((0.02, foot), (0.99, foot), (0.5, z + tall)))
        self.assertGreater(right[0] - left[0], 0.36)
        self.assertLess(top[1], 1.0)
        for head in world.named("head"):
            if head.parent != self.chief():
                self.assertLess(max(seen(p)[1] for p in world.points([head])), left[1], head.name)

    def test_heads_and_chair_are_whole_in_the_picture(self):
        for frame in (*range(FIRST, LETS_GO, 6), END - 1):
            self.at(frame)
            heads = [o for o in world.named("head") if frame < LETS_GO or o.parent != self.chief()]
            self.assertGreaterEqual(len(heads), 6)
            for thing in heads + world.named("swivel"):
                spots = [seen(p) for p in world.points([thing])]
                self.assertTrue(all(0 < u < 1 and 0 < v < 1 for u, v in spots), (frame, thing.name))

    def test_the_meeting_is_in_the_left_two_thirds(self):
        self.at(FIRST)
        self.assertLess(max(seen(p)[0] for p in world.points(world.named("table", "body_sit", "chair"))), 2 / 3)

    def test_the_curve_crosses_no_bar_and_leaves_by_the_top(self):
        self.at(FIRST)
        low, size = rescale.CURVE
        chalk = [(low[0] + u * size[0], low[1] + v * size[1]) for u, v, tone in pixels("board", "tagcurve.png") if tone[0] > 0.6]
        high = max(chalk, key=lambda p: p[1])
        self.assertGreater(seen((high[0], 5.1, high[1]))[1], 1.0)
        him = [u for u, _, (r, g, b) in pixels("light", "tagchart", "000.png") if r - b > 0.3]
        edge = rescale.CHART[0][0] + min(him) * rescale.CHART[1][0]
        self.assertLess(max(x for x, _ in chalk), edge)

    def test_the_proof_is_rubbed_out_behind_the_chart(self):
        (x, z), (wide, tall) = rescale.CHART
        for k in range(21):
            for m in range(21):
                spot = (x + (0.05 + 0.9 * k / 20) * wide, z + (0.05 + 0.9 * m / 20) * tall)
                inside = any(a < spot[0] < c and b < spot[1] < d for a, b, c, d in rescale.WIPED)
                self.assertTrue(inside, spot)
        nodes = world.named("slate")[0].material_slots[0].material.node_tree.nodes
        writing = [n for n in nodes if n.type == "TEX_IMAGE" and "board.png" in n.image.filepath]
        uses = [link.to_node for node in writing for link in node.outputs[0].links]
        self.assertTrue(uses)
        self.assertTrue(all(n.type == "MATH" and n.operation == "MULTIPLY" for n in uses))

    def test_nothing_pops(self):
        seen = world.surprises(self.at, frames_of("E1"), opening.FACE)
        self.assertEqual(seen, [])


if __name__ == "__main__":
    opening.run("test_tag")
