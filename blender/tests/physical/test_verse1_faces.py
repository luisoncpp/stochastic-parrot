"""What must hold physically in verse 1, B3 and B4, which have no bird, measured on the built shots. From blender/:

blender -b --factory-startup -P tests/physical/test_verse1_faces.py
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opening  # noqa: E402
from opening import frames_of, world  # noqa: E402


class B3(opening.Shot, unittest.TestCase):
    name = "B3"

    def test_hands_hold_the_glasses_while_they_are_off(self):
        off = 0
        for frame in frames_of("B3")[::2]:
            self.at(frame)
            for thing in world.named("glasses"):
                root = world.root_of(thing)
                head = [o for o in world.named("head") if world.part_of(o, root)]
                if world.gap([thing], head) > 0.02:
                    off += 1
                    self.near(world.hands_of(root), [thing], 0.012)
        self.assertGreater(off, 8)

    def test_the_cloth_wipes_the_lens(self):
        touching = 0
        for frame in frames_of("B3")[::2]:
            self.at(frame)
            touching += world.gap(world.named("cloth"), world.named("glasses")) < 0.006
            self.near(world.named("hand_"), world.named("cloth"), 0.012)
        self.assertGreater(touching, 6)

    def test_the_slider_is_a_reflection_in_the_lens(self):
        self.at(560)
        self.assertEqual(world.named("slider", "knob"), [])
        self.assertTrue([i for g in world.named("glasses") for i in world.images_on(g) if "slider" in i.filepath])

    def test_nothing_pops(self):
        self.check_surprises()


class B4(opening.Shot, unittest.TestCase):
    name = "B4"

    def test_every_hand_belongs_to_someone(self):
        self.at(620)
        self.assertEqual(world.named("fingers", "thumb"), [])

    def test_a_hand_holds_the_book(self):
        for frame in frames_of("B4")[::4]:
            self.at(frame)
            self.near(world.named("hand_"), world.named("book"), 0.01)

    def test_the_book_never_goes_into_the_desk(self):
        for frame in frames_of("B4")[::4]:
            self.at(frame)
            self.assertGreater(world.lowest(world.named("book"))[2], 0.45 + 0.8 - 0.003, frame)

    def test_the_hand_beak_is_shut_at_the_end(self):
        self.at(frames_of("B4")[-1])
        self.assertTrue(any("beak0" in o.data.name for o in world.named("hand_")))

    def test_nothing_pops(self):
        self.check_surprises()


if __name__ == "__main__":
    opening.run("verse1_faces")
