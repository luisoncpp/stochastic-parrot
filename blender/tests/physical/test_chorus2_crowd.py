"""What must hold physically in H4. From blender/: blender -b --factory-startup -P tests/physical/test_chorus2_crowd.py [-- H4]"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import opening  # noqa: E402
import world  # noqa: E402
from film.Private import human, plaza, shots_h4, tempo4  # noqa: E402
from film.Private.clock import FPS, to_frame  # noqa: E402
from film.Private.plaza.Private import models, plan  # noqa: E402


def lens():
    return np.array(bpy.context.scene.camera.matrix_world.translation)


class H4(opening.Shot, unittest.TestCase):
    name = "H4"

    def test_nobody_is_inside_anybody(self):
        spots = plaza.people()
        for first in range(0, len(spots), 400):
            gaps = np.linalg.norm(spots[first:first + 400, None] - spots[None], axis=2)
            self.assertGreater(gaps[gaps > 0].min(), 0.95)
        self.assertGreater(len(spots), 3000)

    def test_they_have_floor_under_their_knees_and_feet(self):
        for stance in ("stand", "kneel"):
            low = world.points([o for o in bpy.data.objects if o.type == "MESH" and o.data.name.startswith(f"plaza_0_{stance}_0.0")][:1])[:, 2].min()
            self.assertLess(abs(low), 0.03, stance)

    def on_the_board(self, lift, side):
        """The points of a hand that are over the board, in the board's own space. Its face is z = 0, the holder's side is above."""
        look, (middle, turn) = models.look_of(0), models.board_at(lift)
        elbow, wrist, way, palm = models.grips(look, lift)[side]
        self.assertLess((wrist - human.shoulder(look, side)).length, 0.545, (lift, side))
        place, aim = wrist + way * 0.018, human.aim(way, palm)
        local = np.array([turn.inverted() @ (place + aim @ v.co - middle) for v in human.hand(look, side, "board").vertices])
        wide, tall = plan.FORM[0] / 2 + models.EDGE, plan.FORM[1] / 2 + models.EDGE
        return local[(np.abs(local[:, 0]) < wide) & (np.abs(local[:, 1]) < tall)]

    def test_however_high_the_fingers_are_in_front_and_the_thumb_behind(self):
        back = -0.001 - models.THICK
        for lift in models.LIFTS:
            for side in (-1, 1):
                over = self.on_the_board(lift, side)
                fingers, thumb = over[over[:, 2] < back / 2], over[over[:, 2] >= back / 2]
                self.assertTrue(len(fingers) > 60 and len(thumb) > 8, (lift, side, len(fingers), len(thumb)))
                self.assertLess(abs(fingers[:, 2].max() - back), 0.002, (lift, side))      # the fingers lie on the back
                self.assertLess(abs(thumb[:, 2].min()), 0.006, (lift, side))               # the thumb lies on the face
                self.assertGreater(len(fingers), 3 * len(thumb))

    def test_the_front_row_has_its_fingers_on_the_boards(self):
        for t in (143.6, 144.4, 145.1):
            self.at(to_frame(t))
            for board in world.named("actor_form"):
                hands = [o for o in world.named("hand_") if world.root_of(o) == world.root_of(board)]
                self.assertEqual(len(hands), 2)
                for hand in hands:
                    self.near([hand], [board], 0.008)
                    self.assertIn("_board_", hand.data.name)

    def test_they_drop_on_knees(self):
        late = np.linspace(0, 1, 9)
        self.assertEqual(plan.sunk(tempo4.KNEES - 0.04, late).min(), 1.0)
        self.assertEqual(plan.sunk(tempo4.KNEES + 0.26, late).max(), 0.0)

    def test_the_tick_is_whole_before_the_cut_and_nobody_else_lifts_a_form(self):
        share = plaza.tick_share(plaza.people())
        self.assertEqual(plaza.raised(tempo4.ROLL[0] - 0.1, share).max(), 0.0)
        up = plaza.raised(tempo4.STEP - 1 / FPS, share)
        self.assertEqual((up[share >= 0].min(), up[share < 0].max()), (1.0, 0.0))
        for k, kick in enumerate(tempo4.ROLL):
            stretch = (share >= k / 6) & (share < (k + 1) / 6)
            self.assertGreater(plaza.raised(kick + 0.13, share)[stretch].min(), 0.95, k)

    def test_the_balloon_is_held_until_the_child_lets_go(self):
        def string_end():
            points = world.points(world.named("balloon"))
            return points[points[:, 2].argmin()]

        def hands(shape):
            return [o for o in world.meshes() if o.data.name.startswith(f"hand_1_{shape}")]
        for t in (143.3, 144.2, tempo4.KNEES - 0.05, shots_h4.LET_GO - 0.02):
            self.at(to_frame(t))
            hand = world.points(hands("fist"))
            self.assertLess(np.linalg.norm(hand - string_end(), axis=1).min(), 0.05, t)
        self.at(to_frame(145.4))
        self.assertGreater(np.linalg.norm(world.points(hands("flat")) - string_end(), axis=1).min(), 0.5)

    def test_the_lens_goes_through_nobody(self):
        spots = np.column_stack([plaza.people(), np.full(len(plaza.people()), 0.9)])
        for frame in opening.frames_of("H4"):
            self.at(frame)
            gaps = lens() - spots
            near = np.linalg.norm(gaps[:, :2], axis=1)
            self.assertGreater(near[np.abs(gaps[:, 2]) < 1.0].min() if (np.abs(gaps[:, 2]) < 1.0).any() else 9, 0.6, frame)


if __name__ == "__main__":
    opening.run("test_chorus2_crowd")
