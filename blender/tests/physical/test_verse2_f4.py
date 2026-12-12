"""What must hold physically in F4, measured on the built shot. From blender/:

blender -b --factory-startup -P tests/physical/test_verse2_f4.py
"""

import os
import sys
import unittest

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opening  # noqa: E402
from opening import frames_of, world  # noqa: E402
from film.Private import rooftops, shots_v2_f4 as f4  # noqa: E402


def drones():
    return sorted(world.named("drone"), key=lambda o: o.name)


def feet(drone):
    return world.points([drone])[:, 2].min()


def frame(seconds):
    return round(seconds * 24)


class F4(opening.Shot, unittest.TestCase):
    name = "F4"

    def test_every_parked_drone_stands_on_a_roof(self):
        self.at(frames_of("F4")[0])
        self.assertEqual(len(drones()), len(rooftops.PARKED))
        for drone, (roof, *_) in zip(drones(), rooftops.PARKED):
            self.assertAlmostEqual(feet(drone), rooftops.ROOFS[roof][4], delta=0.01)
            x, y, z = world.lowest([drone])
            self.assertLess(world.drop((x, y, z), world.named("roof")), 0.01)

    def test_only_one_drone_wakes_and_it_rises_into_the_sky(self):
        self.at(frames_of("F4")[0])
        before = [feet(d) for d in drones()]
        self.at(frames_of("F4")[-1])
        rises = [feet(d) - low for d, low in zip(drones(), before)]
        self.assertTrue(0.6 < rises[rooftops.HERO] < 0.8, rises)
        self.assertEqual([r for k, r in enumerate(rises) if k != rooftops.HERO and abs(r) > 1e-4], [])

    def test_the_light_blinks_on_the_words(self):
        self.assertEqual(f4.lit(f4.BLINKS[0] - 0.1), 5.0)
        for blink in f4.BLINKS:
            self.assertEqual(f4.lit(blink), f4.ON)
        for blink in f4.BLINKS[:-1]:
            self.assertLess(f4.lit(blink + 0.3), 1.0)
        self.assertEqual(f4.lit(f4.BLINKS[-1] + 0.3), f4.LIT)

    def test_the_blinks_and_the_rise_are_on_his_words(self):
        """He: 103.09, did: 104.14, read on the spectrogram. The risen drone, its light on, is on the screen for half a second."""
        self.assertAlmostEqual(f4.BLINKS[0], 103.09, delta=0.03)
        self.assertAlmostEqual(f4.BLINKS[-1], 104.14, delta=0.03)
        end = frames_of("F4")[-1]
        self.assertEqual(f4.risen(f4.BLINKS[0]), 0)
        self.at(end - 12)
        high = feet(drones()[rooftops.HERO])
        self.at(end)
        self.assertAlmostEqual(feet(drones()[rooftops.HERO]), high, delta=0.04)
        self.assertEqual(f4.lit(end / 24), f4.LIT)

    def test_hands_are_not_in_the_desk(self):
        for number in list(frames_of("F4"))[::6]:
            self.at(number)
            self.assertEqual(world.crossing(world.named("hand_"), world.named("desk", "candle", "laptop")), [], number)

    def test_the_resting_hand_is_on_the_desk(self):
        for number in list(frames_of("F4"))[::6]:
            self.at(number)
            self.assertLess(world.gap(world.named("hand_"), world.named("desk")), 0.015)

    def test_he_sits_on_the_chair_with_shoes_on_the_floor(self):
        self.at(frames_of("F4")[0])
        self.assertLess(abs(world.lowest(world.named("body"))[2]), 0.02)
        self.assertLess(world.gap(world.named("body"), world.named("chair")), 0.02)

    def test_the_hero_drone_is_in_frame_and_not_hidden(self):
        camera = bpy.context.scene.camera
        for number in (frames_of("F4")[0], frames_of("F4")[-1]):
            self.at(number)
            spot = world.world_to_camera_view(bpy.context.scene, camera, drones()[rooftops.HERO].matrix_world.translation)
            self.assertTrue(0.5 < spot.x < 0.9 and 0.2 < spot.y < 0.9, spot)

    def test_at_the_end_it_is_against_the_sky(self):
        """Higher in the picture than any roof that stands in the same columns."""
        scene = bpy.context.scene
        self.at(frames_of("F4")[-1])
        look = [world.world_to_camera_view(scene, scene.camera, Vector(p)) for p in world.points([drones()[rooftops.HERO]])]
        left, right, middle = min(v.x for v in look), max(v.x for v in look), sum(v.y for v in look) / len(look)
        tops = [self._top(roof, (left, right)) for roof in world.named("roof")]
        self.assertGreater(middle, max(tops))

    def _top(self, roof, columns):
        """The highest corner of a roof's mass seen between two columns of the picture. Thin masts don't count."""
        scene, best = bpy.context.scene, 0.0
        for x, y, z in world.points([roof])[:8]:
            spot = world.world_to_camera_view(scene, scene.camera, Vector((x, y, z)))
            best = max(best, spot.y if columns[0] <= spot.x <= columns[1] else 0.0)
        return best

    def _box(self, thing):
        """(left, right, bottom, top) of a thing in the picture."""
        spots = [world.on_screen(p) for p in world.points([thing])]
        return min(x for x, _, _ in spots), max(x for x, _, _ in spots), min(y for _, y, _ in spots), max(y for _, y, _ in spots)

    def test_once_up_nothing_parked_is_behind_it(self):
        self.at(frames_of("F4")[-1])
        left, right, low, high = self._box(drones()[rooftops.HERO])
        for k, drone in enumerate(drones()):
            if k == rooftops.HERO:
                continue
            x0, x1, y0, y1 = self._box(drone)
            self.assertFalse(x0 < right and x1 > left and y0 < high + 0.01 and y1 > low - 0.01, k)

    def test_no_drone_is_cut_by_the_bar_or_the_edge(self):
        """The curtain may hide some: it is in front. Along each drone's height, the lens must see the bar's columns clear of it."""
        self.at(frames_of("F4")[0])
        for k, drone in enumerate(drones()):
            left, right, low, high = self._box(drone)
            self.assertLess(right, 1.0, k)
            middle = (low + high) / 2
            across = [x for x in (left + (right - left) * j / 24 for j in range(25)) if x > 0.6]   # the curtain is at the left
            seen = {world.first_hit(x, middle) for x in across}
            self.assertNotIn("frame", {name.split(".")[0] for name in seen}, k)

    def test_nothing_pops(self):
        self.check_surprises()


if __name__ == "__main__":
    opening.run("verse2_f4")
