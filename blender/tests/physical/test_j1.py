"""What must hold physically in J1. From blender/: blender -b --factory-startup -P tests/physical/test_j1.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import opening  # noqa: E402
import world  # noqa: E402
from film.Private import shots_j1, tempo5  # noqa: E402
from film.Private.clock import to_frame  # noqa: E402

SILENCE = range(to_frame(tempo5.SILENT) + 1, to_frame(tempo5.NOW_PROVE) - 1)


def bars():
    return [o for o in world.meshes() if o.name.startswith("cage")]


class J1(opening.Shot, unittest.TestCase):
    name = "J1"

    def hand(self, side):
        return [o for o in world.named("hand_") if o.name.startswith(f"hand_{side}_")]

    def test_the_board_is_in_both_hands_on_the_word(self):
        self.at(to_frame(tempo5.HUMAN))
        print("J1 hand", world.gap(self.hand(-1), world.named("clipboard")), "claw", world.gap(world.bird_parts("claw_", "toe_"), world.named("clipboard")))
        self.near(self.hand(-1), world.named("clipboard"), 0.004)
        self.near(world.bird_parts("claw_", "toe_"), world.named("clipboard"), 0.012)

    def test_the_hand_keeps_it(self):
        for t in (184.9, 185.3, 185.75, 186.4):
            self.at(to_frame(t))
            self.near(self.hand(-1), world.named("clipboard"), 0.004)

    def test_the_board_goes_through_no_bar(self):
        for frame in range(to_frame(tempo5.J1), to_frame(tempo5.J2), 4):
            self.at(frame)
            self.assertEqual(world.crossing(world.named("clipboard"), bars()), [], frame)

    def test_the_paper_is_in_the_other_hand(self):
        self.at(to_frame(tempo5.HUMAN))
        self.near(self.hand(1), world.named("page"), 0.006)

    def test_the_leg_is_a_leg(self):
        self.check_leg(to_frame(tempo5.J1), to_frame(tempo5.HUMAN), to_frame(184.6))

    def test_only_he_breathes_in_the_silence(self):
        """Nothing but the Chief moves between the last word and "now", and the lens rests."""
        def places():
            chief = world.people()[0]
            return {o.name: np.array(o.matrix_world) for o in bpy.data.objects if not world.part_of(o, chief) and o.name != "clipboard"}
        self.at(SILENCE[0])
        first = places()
        for frame in SILENCE:
            self.at(frame)
            moved = [name for name, at in places().items() if np.abs(at - first[name]).max() > 1e-5]
            self.assertEqual(moved, [], frame)

    def test_he_tilts_his_head_on_now(self):
        self.assertEqual(shots_j1.still(tempo5.NOW_PROVE - 0.01), tempo5.SILENT)


opening.run(__file__)
