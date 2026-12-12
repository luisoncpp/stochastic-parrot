"""The bird's mouth, claw, wardrobe and motion test. Run from blender/: python -m unittest discover tests"""

import dataclasses
import functools
import importlib.util
import os
import sys
import unittest

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import stochastic  # noqa: E402
from stochastic.Private import feather_mesh, solids, vec  # noqa: E402
from stochastic.Private.body import Body  # noqa: E402
from stochastic.Private.head import RADII, Head  # noqa: E402

# bird_studio needs bpy, but its motion is plain numbers
SPEC = importlib.util.spec_from_file_location("c4_test", os.path.join(HERE, "bird_studio", "Private", "c4_test.py"))
c4 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(c4)


def posed(name, **changes):
    return dataclasses.replace(stochastic.POSES[name], **changes)


@functools.lru_cache(maxsize=32)
def parts(pose):
    return {part.name: part for part in stochastic.anatomy(pose)[1]}


def points(part):
    return solids.arrays(part)[0]


def gap(one, other):
    """Smallest distance between two point clouds."""
    return min(np.linalg.norm(other - p, axis=1).min() for p in one)


class LegsTest(unittest.TestCase):
    def test_a_planted_foot_stays_put_while_the_body_walks_over_it(self):
        pace, spots = 0.22, []
        for stride in np.linspace(1.05, 1.95, 7):
            foot = points(parts(posed("hunched", stride=float(stride), pace=pace))["toe_0"])
            spots.append(foot[:, 1].mean() - pace * stride)  # the body has come this far toward -Y
        self.assertLess(np.ptp(spots), 0.004)

    def test_the_swinging_foot_clears_the_floor(self):
        pose = posed("hunched", stride=0.5, pace=0.22)
        self.assertGreater(points(parts(pose)["shank"])[:, 2].min() - points(parts(posed("hunched"))["shank"])[:, 2].min(), 0.04)

    def test_he_sits_down_to_the_seat(self):
        low = {sit: points(parts(posed("upright", sit=sit))["torso"])[:, 2].min() for sit in (0.0, 1.0)}
        self.assertLess(abs(low[1.0]), 0.06)
        self.assertGreater(low[0.0], 0.2)

    def test_the_chalk_goes_where_the_foot_reaches(self):
        still, moved = (posed("writing", reach=reach, foot_turn=0.9) for reach in ((0.0, 0.0, 0.0), (0.1, 0.2, 0.15)))
        np.testing.assert_allclose(stochastic.chalk_tip(moved) - stochastic.chalk_tip(still), (0.1, -0.2, 0.15), atol=1e-9)
        self.assertLess(np.linalg.norm(points(parts(moved)["chalk"]) - stochastic.chalk_tip(moved), axis=1).min(), 0.01)


class ShapeTest(unittest.TestCase):
    def test_the_shut_wings_bone_stays_under_the_skin(self):
        for name in ("hunched", "upright"):
            body, arm = Body(posed(name)), parts(posed(name))["arm"]
            self.assertLess(max(body.nearest(p)[2] for p in arm.centres), 0.0, name)

    def test_every_feather_ends_in_a_point(self):
        groups = stochastic.anatomy(posed("upright"))[0].values()
        for feather in {f.kind: f for group in groups for f in group}.values():
            tip = feather_mesh.build([feather])[0].reshape(2, -1, feather_mesh.COLUMNS, 3)[0, -1]
            self.assertLess(np.ptp(tip, axis=0).max(), 0.004, feather.kind)

    def test_the_jaw_opens_the_beak(self):
        shut, wide = (parts(posed("upright", jaw=j))["beak_lower"].centres[-1] for j in (0.0, 0.5))
        self.assertGreater(shut[2] - wide[2], 0.04)

    def test_the_open_beaks_halves_are_joined_at_both_corners(self):
        for jaw in (0.15, 0.3, 0.45, 0.6):
            made = parts(posed("king", jaw=jaw))
            for name in ("gape", "gape_r"):
                for half in ("beak_upper", "beak_lower"):
                    self.assertLess(gap(points(made[name]), points(made[half])), 0.012, (jaw, name, half))

    def test_nothing_of_the_mouth_shows_while_it_is_shut(self):
        for jaw in (0.0, 0.05):
            pose = posed("king", jaw=jaw)
            head = Head(pose, Body(pose))
            for name in ("gape", "gape_r", "mouth_lining"):
                local = (points(parts(pose)[name]) - head.centre) @ head.turn
                self.assertLess(np.linalg.norm(local / RADII, axis=1).max(), 0.97, (jaw, name))

    def test_the_grin_lifts_the_corners_of_the_mouth(self):
        level, curled = (parts(posed("upright", grin=g))["mouth_corner"].centres[-1] for g in (0.0, 1.0))
        self.assertGreater(curled[2] - level[2], 0.02)


class ClawTest(unittest.TestCase):
    def test_the_chalk_is_inside_the_closed_toes(self):
        worn = parts(posed("writing"))
        for i in range(4):
            self.assertLess(gap(worn[f"toe_{i}"].centres, worn["chalk"].centres), 0.07, f"toe {i}")

    def test_the_chalk_is_as_thick_as_real_chalk(self):
        chalk = parts(posed("writing"))["chalk"]
        self.assertAlmostEqual(chalk.radii.max() * 2 * stochastic.SCALE, 0.01, delta=0.001)

    def test_only_the_left_foot_lifts(self):
        planted, lifted = (parts(posed("hunched", raise_foot=r, grip=r)) for r in (0.0, 1.0))
        np.testing.assert_allclose(planted["toe_0_r"].centres, lifted["toe_0_r"].centres)
        self.assertGreater(lifted["toe_0"].centres[:, 2].min(), 0.3)

    def test_planted_feet_do_not_slide_in_a_crouch(self):
        stood, sunk = (parts(posed("upright", crouch=c)) for c in (0.0, 1.0))
        for name in ("toe_0", "toe_2_r", "claw_1"):
            np.testing.assert_allclose(stood[name].centres, sunk[name].centres)


class WardrobeTest(unittest.TestCase):
    def test_the_folded_crest_lies_on_the_nape(self):
        head = parts(posed("hunched"))["skull"].centre
        crest = [f for f in stochastic.anatomy(posed("hunched", crest=-1.0))[0]["head"] if f.kind == "crest"]
        spots = feather_mesh.build(crest)[0] - head
        spots = spots[spots[:, 1] > 0.06]  # the quills are rooted under the skin
        self.assertGreater(np.linalg.norm(spots / [0.205, 0.213, 0.205], axis=1).min(), 0.93)
        self.assertLess(spots[:, 1].max(), 0.4)

    def test_the_crown_sits_outside_the_skull(self):
        worn = parts(posed("king"))
        skull = worn["skull"]
        inside = np.linalg.solve(skull.axes, (worn["crown"].points - skull.centre).T)
        self.assertGreater(np.linalg.norm(inside, axis=0).min(), 1.0)

    def test_the_medal_hangs_in_front_of_the_breast(self):
        pose = posed("medal")
        self.assertGreater(Body(pose).nearest(parts(pose)["medal"].centre)[2], 0.03)

    def test_the_held_ribbon_goes_round_the_face(self):
        for lift in (0.15, 0.3, 0.45):
            worn = parts(posed("writing", wear=("medal", "chalk"), medal_lift=lift))
            face = np.vstack([points(worn["skull"])[::5], points(worn["beak_upper"])[::5]])
            self.assertGreater(gap(worn["ribbon"].centres, face), 0.01, lift)


class ContinuityTest(unittest.TestCase):
    """Each field moves everything a little, and never changes what the bird is made of."""

    def assert_smooth(self, field, limit):
        base = posed("writing", wear=("medal", "crown", "chalk"), raise_foot=0.5, grip=0.5)
        for value in (0.0, 0.49, 0.99):
            before, after = (stochastic.anatomy(dataclasses.replace(base, **{field: v})) for v in (value, value + 0.01))
            for one, other in zip(before[1], after[1]):
                moved = np.linalg.norm(points(other) - points(one), axis=1).max()
                self.assertLess(moved, limit, f"{field} at {value}: {one.name}")
            for group in before[0]:
                for one, other in zip(before[0][group], after[0][group], strict=True):
                    self.assertLess(np.linalg.norm(one.root - other.root), limit, f"{field} at {value}: {group}")

    def test_new_fields_are_continuous(self):
        for field in ("crouch", "breath", "raise_foot", "grip", "jaw", "grin", "brow", "tail_lift", "crown_lift", "medal_lift", "crest", "foot_tip"):
            with self.subTest(field=field):
                self.assert_smooth(field, 0.035)


class MotionTest(unittest.TestCase):
    FRAMES = range(int(c4.BEAT) - 14, int(c4.BEAT) + 10)

    def tips(self):
        made = []
        for frame in self.FRAMES:
            wing = stochastic.anatomy(stochastic.Pose(**c4.pose_fields(frame)))[0]["wings"]
            longest = max((f for f in wing if f.tone == "flight"), key=lambda f: f.length)
            made.append(longest.root + vec.unit(longest.along) * longest.length)
        return np.array(made)

    def test_the_wings_open_on_the_beat_over_several_frames(self):
        speed = np.linalg.norm(np.diff(self.tips(), axis=0), axis=1)
        fast = [self.FRAMES[i] for i in np.flatnonzero(speed > 0.2)]
        self.assertGreaterEqual(len(fast), 4)
        self.assertLess(speed.max(), 1.1)
        self.assertLessEqual(abs(fast[-1] - c4.BEAT), 2)

    def test_the_span_is_hidden_before_the_beat(self):
        for frame in range(c4.START, int(c4.BEAT) - 8):
            self.assertGreater(c4.pose_fields(frame)["fold"], 0.99)

    def test_everything_settles_by_the_end(self):
        last, before = (c4.pose_fields(frame) for frame in (c4.END - 1, c4.END - 4))
        for field in ("fold", "crouch", "crest", "tail_lift", "posture"):
            self.assertLess(abs(last[field] - before[field]), 0.02, field)
        self.assertLess(abs(last["tail_lift"]), 0.04)


if __name__ == "__main__":
    unittest.main()
