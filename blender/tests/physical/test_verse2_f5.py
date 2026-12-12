"""What must hold physically in verse 2's bunker, F5 and F6, measured on the built shots. From blender/:

blender -b --factory-startup -P tests/physical/test_verse2_f5.py
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opening  # noqa: E402
from film.Private import bunker, shots_v2_f5, tempo2  # noqa: E402
from opening import frames_of, world  # noqa: E402

REST_Z = 1.085   # the released cap's top


def frame_at(beat):
    return (tempo2.at(4) + beat * tempo2.BEAT) * 24


def pressed():
    return REST_Z - world.named("switch")[0].matrix_world.translation.z


def hands_up_front():
    return world.named("hand_")


def arms_of(root):
    return [o for o in world.named("hand_", "fore_") if world.part_of(o, root)]


class Bunker(opening.Shot):
    """What holds in both shots."""
    down = 0   # frames the switch is seen pressed for, at least

    def test_the_switch_moves_only_under_the_palm(self):
        seen = 0
        for frame in frames_of(self.name):
            self.at(frame)
            if pressed() > 0.0005:
                seen += 1
                self.near(hands_up_front(), world.named("switch"), 0.012)
        self.assertGreater(seen, self.down)

    def test_the_switch_is_never_inside_a_hand(self):
        cap = world.named("switch")
        for frame in frames_of(self.name):
            self.at(frame)
            top = cap[0].matrix_world.translation.z
            for hand in hands_up_front():
                over = [p for p in world.points([hand]) if (p[0] - 0.2) ** 2 + (p[1] - 1.28) ** 2 < 0.035 ** 2]
                self.assertGreater(min([p[2] for p in over], default=9) - top, -0.006, frame)

    def test_arms_cut_nothing(self):
        for frame in frames_of(self.name)[::3]:
            self.at(frame)
            for root in world.people():
                others = [o for o in world.named("body_", "head_", "ribbons") if not world.part_of(o, root)]
                found = world.crossing(arms_of(root), others + world.named("glass", "window", "ribbons"))
                fores = [o for o in arms_of(root) if o.name.startswith("fore_")]
                hands = [o for o in arms_of(root) if o.name.startswith("hand_")]
                mine = [o for o in world.named("body_", "head_") if world.part_of(o, root)]
                found += world.crossing(fores, world.named("console", "switch")) + world.crossing(hands, mine)
                self.assertEqual(found, [], frame)

    def parts(self, root, start):
        return [o for o in world.named(start) if world.part_of(o, root)]

    def test_every_eye_has_a_lid_over_the_top_of_its_pupil(self):
        self.at(frames_of(self.name)[len(frames_of(self.name)) // 2])
        for root in world.people():
            lids, pupils = world.points(self.parts(root, "lids")), world.points(self.parts(root, "pupils"))
            for side in (-1, 1):
                mine = [p for p in pupils if (p[0] - pupils[:, 0].mean()) * side > 0]
                top = max(mine, key=lambda p: p[2])
                over = [p for p in lids if abs(p[0] - top[0]) < 0.012]
                self.assertLess(min(p[2] for p in over), top[2] - 0.003, root.name)
                self.assertGreater(min(p[2] for p in over), min(p[2] for p in mine), root.name)

    def test_no_brow_is_raised_at_the_nose(self):
        """A brow whose inner end is the higher one looks worried."""
        for frame in frames_of(self.name)[::12]:
            self.at(frame)
            for root in world.people():
                brows = self.parts(root, "brow")
                self.assertEqual(len(brows), 2)
                for brow in brows:
                    outward = 1 if brow.location.x > 0 else -1
                    self.assertGreaterEqual(outward * brow.matrix_local.to_3x3().col[0].z, 0.0, (frame, brow.name))


class F5(Bunker, unittest.TestCase):
    name, down = "F5", 30

    def test_the_palm_lands_on_the_switch(self):
        for beat in shots_v2_f5.SLAMS:
            self.at(frame_at(beat))
            self.near(hands_up_front(), world.named("switch"), 0.008)
            self.assertAlmostEqual(pressed(), bunker.TRAVEL, places=3)

    def test_the_slams_are_on_hacked_and_on_tight_with_the_pause_between(self):
        self.assertGreater((shots_v2_f5.SLAMS[1] - shots_v2_f5.SLAMS[0]) * tempo2.BEAT, 1.5)
        for beat, word in zip(shots_v2_f5.SLAMS, (105.20, 106.86)):
            self.assertAlmostEqual(frame_at(beat) / 24, word, delta=0.04)
            self.at(frame_at(beat) - 3)
            self.assertAlmostEqual(pressed(), 0.0, places=4)

    def test_it_comes_back_up_between_the_slams(self):
        self.at(frame_at(3.4))
        self.assertAlmostEqual(pressed(), 0.0, places=4)
        self.assertGreater(world.gap(hands_up_front(), world.named("switch")), 0.02)

    def test_the_others_rest_their_hands_on_the_console(self):
        self.at(frame_at(3.0))
        for thing in (o for o in hands_up_front() if abs(world.root_of(o).location.x - 0.24) > 0.3):
            self.near([thing], world.named("console"), 0.012)

    def test_heads_and_the_cut_are_in_frame(self):
        self.at(frame_at(1.0))
        for thing in world.named("strands", "feather"):
            self.assertTrue(world.in_frame(thing))
        for thing in world.named("head"):
            spots = [world.on_screen(p) for p in world.points([thing])[::20]]
            self.assertTrue(all(0.01 < x < 0.99 and 0.01 < y < 0.99 for x, y, _ in spots), thing.name)

    def test_nothing_pops(self):
        self.check_surprises()


class F6(Bunker, unittest.TestCase):
    name, down = "F6", 4

    def test_the_take_goes_on_across_the_cut(self):
        self.at(frames_of("F6")[0])
        self.near(hands_up_front(), world.named("switch"), 0.012)
        self.assertAlmostEqual(pressed(), bunker.TRAVEL, places=3)

    def test_the_focus_ends_on_the_cut(self):
        import bpy
        self.at(frames_of("F6")[-1])
        depth = world.on_screen(bunker.CUT)[2]
        self.assertAlmostEqual(bpy.context.scene.camera.data.dof.focus_distance, depth, delta=0.06)

    def test_the_cable_is_cut(self):
        spots = world.points(world.named("cable"))
        middle = [p for p in spots if abs(p[0] - bunker.CUT.x) < 0.06]
        self.assertEqual(len(middle), 0)

    def test_the_hands_stay_out_of_the_console(self):
        for frame in frames_of("F6")[::6]:
            self.at(frame)
            lowest = min(world.lowest([hand])[2] for hand in hands_up_front())
            self.assertGreater(lowest, 1.0 - 0.02, frame)

    def test_nothing_pops(self):
        self.check_surprises()


if __name__ == "__main__":
    opening.run("test_verse2_f5")
