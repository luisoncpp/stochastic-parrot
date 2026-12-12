"""What must hold physically in F2, measured on the built shot. From blender/: blender -b --factory-startup -P tests/physical/test_verse2_f2.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import opening  # noqa: E402
from opening import frames_of, world  # noqa: E402
from film.Private import coin, mint  # noqa: E402
from mathutils import Vector  # noqa: E402

FPS = 24
DISC = (0.5, 0.5, 0.336)  # F3's first frame: centre, and radius in frame widths


def frames(start, end):
    return range(int(start * FPS) + 1, int(end * FPS) + 1)


def frame_at(t, after=0.0):
    return round((t + after) * FPS)


def disc():
    """(x, y, radius in frame widths) of the coin's rim on the side the lens sees, and how wide it is for its height."""
    thing = world.named("coin")[0]
    rim = [v.co for v in thing.data.vertices if v.co.x < 0 and (v.co.y ** 2 + v.co.z ** 2) ** 0.5 > mint.RIM - 0.00045]
    spots = np.array([world.on_screen(thing.matrix_world @ co)[:2] for co in rim])
    low, high = spots.min(axis=0), spots.max(axis=0)
    wide, tall = high - low
    return (*((low + high) / 2), wide / 2, wide / (tall * 9 / 16))


def colour(material):
    return next(n for n in material.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value


class F2(opening.Shot, unittest.TestCase):
    name = "F2"

    def piece(self):
        return world.named("coin")

    def right_hand(self):
        return min(world.named("hand_"), key=lambda o: world.centre(o)[0])

    def test_it_lies_on_the_thumb_until_it_leaves(self):
        for frame in frames(coin.START, coin.LEAVES):
            self.at(frame)
            self.near(self.piece(), [self.right_hand()], 0.003)
            middle = self.piece()[0].matrix_world.translation
            above = world.drop((middle.x, middle.y, middle.z + 0.02), [self.right_hand()])
            self.assertAlmostEqual(above, 0.02 + coin.THICK / 2, delta=0.002, msg=f"its underside on the thumb, {frame}")

    def test_it_never_meets_him_again(self):
        for frame in frames(coin.LEAVES + 0.09, coin.ROLLS):
            self.at(frame)
            self.assertGreater(world.gap(self.piece(), world.named("hand_", "body_", "head_", "fore_")), 0.03, frame)

    def test_it_stands_on_the_floor_while_it_rolls(self):
        for frame in frames(coin.ROLLS, coin.CUT - 0.05):
            self.at(frame)
            self.assertLess(world.drop(world.lowest(self.piece()), world.named("floor")), 0.0015, frame)

    def test_it_rolls_over_nothing(self):
        for frame in frames(coin.LANDS, coin.CUT - 0.05):
            self.at(frame)
            self.assertGreater(world.gap(self.piece(), world.named("rug", "bin", "cable", "slips", "litter", "pen", "desk", "chair")), 0.02, frame)

    def test_he_stands_on_the_floor(self):
        self.at(frame_at(coin.LEAVES, 0.3))
        body = world.named("body_")
        self.assertLess(world.drop(world.lowest(body), world.named("floor")), 0.01)
        self.assertEqual(world.crossing(body, world.named("desk", "chair", "bin", "cable", "rug")), [])

    def test_the_things_on_the_floor_lie_on_it(self):
        self.at(frame_at(coin.LEAVES, 0.3))
        self.assertEqual(world.crossing(world.named("rug", "bin"), world.named("desk", "chair", "cable")), [])
        for name in ("rug", "bin", "cable", "slips", "litter", "pen"):
            self.assertLess(abs(world.lowest(world.named(name))[2]), 0.004, name)

    def test_the_coin_stays_in_the_picture(self):
        for frame in frames(coin.LEAVES, coin.CUT - 0.05):
            self.at(frame)
            x, y, _ = world.on_screen(world.centre(self.piece()[0]))
            self.assertTrue(0.04 < x < 0.96 and 0.02 < y < 0.98, (frame, x, y))

    def test_it_can_be_seen_in_the_air(self):
        for frame in frames(coin.START, coin.CUT - 0.05):
            self.at(frame)
            _, _, depth = world.on_screen(world.centre(self.piece()[0]))
            self.assertGreater(2 * coin.RADIUS * bpy.context.scene.camera.data.lens / 36 / depth, 0.02, frame)

    def test_the_hand_opens_without_a_jump(self):
        before = None
        for frame in frames(coin.LEAVES - 0.1, coin.LEAVES + 0.6):
            self.at(frame)
            flat = np.array([v.co for v in self.right_hand().data.vertices])
            if before is not None:
                self.assertLess(np.abs(flat - before).max(), 0.03, frame)
            before = flat

    def test_he_is_off_centre(self):
        for frame in (frame_at(coin.START, 0.1), frame_at(coin.LEAVES, 0.1), frame_at(coin.LANDS, 0.9), frame_at(coin.CUT, -0.6)):
            self.at(frame)
            x, _, _ = world.on_screen(world.centre(world.named("body_")[0]))
            self.assertFalse(0.43 < x < 0.57, (frame, x))

    def test_it_ends_as_the_disc_f3_opens_on(self):
        """Centre and radius only. The sides of the frame stay uncovered, as they are in F3, so nothing asks for full cover."""
        self.at(frames_of("F2")[-1])
        x, y, radius, round_ = disc()
        print(f"F2 ends at {x:.4f} {y:.4f} radius {radius:.4f} roundness {round_:.4f}")
        self.assertAlmostEqual(x, DISC[0], delta=0.02)
        self.assertAlmostEqual(y, DISC[1], delta=0.02)
        self.assertAlmostEqual(radius, DISC[2], delta=0.01)
        self.assertAlmostEqual(round_, 1.0, delta=0.02)

    def test_what_the_lens_meets_at_the_cut(self):
        self.at(frames_of("F2")[-1])
        seen = {spot: world.first_hit(*spot) for spot in ((0.5, 0.06), (0.5, 0.94), (0.3, 0.5), (0.7, 0.5))}
        print("F2 rays:", seen)
        self.assertTrue(all(name.startswith("coin") for name in seen.values()), seen)

    def test_the_disc_test_would_notice_five_centimetres(self):
        self.at(frames_of("F2")[-1])
        thing = self.piece()[0]
        thing.location.x += 0.05
        bpy.context.view_layer.update()
        x, y, radius, _ = disc()
        print(f"F2 5 cm off: {x:.4f} {y:.4f} {radius:.4f}")
        self.assertGreater(abs(x - DISC[0]), 0.02)

    def test_both_hands_have_the_same_skin(self):
        for frame in (frame_at(coin.START, 0.1), frame_at(coin.LANDS), frame_at(coin.CUT, -0.3)):
            self.at(frame)
            skins = [[(slot.material.name, tuple(colour(slot.material))) for slot in hand.material_slots] for hand in world.named("hand_")]
            self.assertEqual(len(skins), 2)
            self.assertEqual(skins[0], skins[1], frame)

    def test_the_lens_passes_through_nothing(self):
        for frame in frames_of("F2"):
            self.at(frame)
            eye = bpy.context.scene.camera.matrix_world.translation
            for thing in world.named("litter", "pen", "slips", "bin", "rug", "desk", "body_"):
                _, spot, _, _ = thing.closest_point_on_mesh(thing.matrix_world.inverted() @ eye)
                self.assertGreater((thing.matrix_world @ spot - eye).length, 0.04, (frame, thing.name))

    def test_his_head_is_in_the_picture_while_he_shrugs(self):
        for frame in range(2318, 2343):
            self.at(frame)
            top = max(world.on_screen(Vector(spot))[1] for spot in world.points(world.named("head_", "hair")))
            self.assertLess(top, 0.98, frame)

    def test_the_coin_turns_and_grows_without_a_pop(self):
        """Over the roll no frame adds an eighth to its size, or more than a tenth of its face."""
        before = None
        for frame in range(2318, frames_of("F2")[-1] + 1):
            self.at(frame)
            thing, eye = self.piece()[0], bpy.context.scene.camera.matrix_world.translation
            way = thing.matrix_world.translation - eye
            axis = thing.matrix_world.to_3x3().normalized().col[0]
            now = world.on_screen(thing.matrix_world.translation)[2], abs(axis.dot(way.normalized()))
            if before:
                self.assertLess(before[0] / now[0], 1.125, frame)
                self.assertLess(now[1] - before[1], 0.1, frame)
            before = now

    def test_nothing_pops(self):
        self.check_surprises(("hand_", "coin"))


if __name__ == "__main__":
    opening.run(__file__)
