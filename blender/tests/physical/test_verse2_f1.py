"""F1: the trader's chair, desk, yawn and cup. blender -b --factory-startup -P tests/physical/test_verse2_f1.py"""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
import opening  # noqa: E402
import world  # noqa: E402
from film.Private import tempo2  # noqa: E402
from mathutils import Vector  # noqa: E402

FIRST, END, _ = opening.film.SHOTS["F1"]
LENGTH = END - FIRST
WORD = int(tempo2.WORDS["yawned"] * 24)  # the last frame before it, or on it
MARKET = os.path.join(opening.HERE, "..", "..", "..", "video", "src", "verse2", "market.ts")


def moment(share):
    return FIRST + round(LENGTH * share)


class F1(opening.Shot, unittest.TestCase):
    name = "F1"

    def test_the_desk_stands_on_the_floor(self):
        for name in ("desk", "chair"):
            self.assertLess(abs(world.points([bpy.data.objects[name]])[:, 2].min()), 0.02, name)

    def test_he_sits_on_the_seat(self):
        self.at(FIRST)
        self.near(world.named("body_sit"), [bpy.data.objects["chair"]], 0.03)

    def test_the_saucer_is_on_the_desk_and_the_cup_in_it(self):
        for share in (0, 0.5, 0.9):
            self.at(moment(share))
            self.near(world.named("saucer"), [bpy.data.objects["desk"]], 0.006)
            self.near(world.named("cup"), world.named("saucer"), 0.012)

    def test_the_cup_and_saucer_are_at_rest(self):
        """Nothing on screen knocks the desk, so the cup never trembles (the user's note at 1:33)."""
        rest = {}
        for frame in range(FIRST, END):
            self.at(frame)
            for name in ("cup", "saucer"):
                spot = bpy.data.objects[name].matrix_world.copy()
                rest.setdefault(name, spot)
                gap = max(abs(a - b) for row, other in zip(spot, rest[name]) for a, b in zip(row, other))
                self.assertLess(gap, 1e-6, (name, frame))

    def test_the_yawning_hand_is_at_the_mouth(self):
        self.at(moment(0.88))
        self.near(world.named("hand"), world.named("gape"), 0.05)
        wrists = [o.matrix_world.translation for o in world.named("hand")]
        self.assertGreater(max(w.z for w in wrists), 0.95)

    def test_the_camera_clears_the_gallery(self):
        rails = [bpy.data.objects["gallery"]]
        for frame in range(FIRST, END, 2):
            self.at(frame)
            eye = bpy.context.scene.camera.matrix_world.translation
            for rail in rails:
                hit = world._tree(rail).find_nearest(Vector(eye))
                self.assertGreater(hit[3], 0.12, frame)

    def test_the_eyes_are_shut_during_the_yawn_and_open_before(self):
        """What the lens sees where each pupil is: the eye before the yawn, a lid during it."""
        scene = bpy.context.scene
        for share, seen in ((0.5, "pupils"), (0.88, "lid")):
            self.at(moment(share))
            spots = world.points(world.named("pupils"))
            middle = spots[:, 0].mean()
            for part in (spots[spots[:, 0] < middle], spots[spots[:, 0] >= middle]):
                look = world.world_to_camera_view(scene, scene.camera, Vector(part.mean(axis=0)))
                self.assertTrue(world.first_hit(look.x, look.y).startswith(seen), (share, world.first_hit(look.x, look.y)))

    def _face(self):
        """How far up the face points: 0 level, 1 at the ceiling."""
        neck = world.named("pupils")[0].parent
        return -(neck.matrix_world.to_3x3().normalized().col[1]).z

    def test_the_head_tips_back_in_the_yawn(self):
        self.at(moment(0.5))
        self.assertLess(self._face(), 0.0)
        self.at(moment(0.88))
        self.assertGreater(self._face(), 0.3)

    def test_the_other_arm_stretches_to_the_side_with_a_fist(self):
        self.at(moment(0.88))
        fists = [o for o in world.named("hand") if "fist" in o.data.name]
        self.assertEqual(len(fists), 1)
        self.assertGreater(fists[0].matrix_world.translation.x, 1.1)
        self.assertGreater(fists[0].matrix_world.translation.z, 0.92)

    def test_the_typing_hands_are_on_the_keys(self):
        self.at(moment(0.4))
        self.near(world.named("hand"), [bpy.data.objects["desk_things"]], 0.012)

    def test_hands_go_through_nothing_on_the_way(self):
        for frame in range(moment(0.55), END, 2):
            self.at(frame)
            self.assertEqual(world.crossing(world.named("hand"), world.named("desk", "cup", "head", "station")), [], frame)

    def test_the_other_desks_stand_on_the_floor_out_of_the_way(self):
        for station in world.named("station"):
            spots = world.points([station])
            self.assertLess(abs(spots[:, 2].min()), 0.02)
            self.assertGreater(spots[:, 1].min(), 3.6)
        self.assertEqual(len(world.named("station")), 2)

    def test_the_mouth_is_wide_open_on_the_word_and_stays(self):
        gapes = {}
        for frame in range(moment(0.5), END):
            self.at(frame)
            gapes[frame] = sum(o.scale.z for o in world.named("gape"))  # 0 while the lips are shown instead
        self.assertEqual(gapes[moment(0.5)], 0)
        self.assertGreater(max(gapes.values()), 1.5)
        for frame in range(WORD, END):
            self.assertGreater(gapes[frame], 0.97 * max(gapes.values()), frame)

    def test_the_hand_at_the_mouth_can_be_read(self):
        """For the last half second, with the camera at rest."""
        eyes = []
        for frame in range(END - 12, END):
            self.at(frame)
            self.near(world.named("hand"), world.named("gape"), 0.05)
            eyes.append(bpy.context.scene.camera.matrix_world.translation.copy())
        self.assertLess(max((eye - eyes[0]).length for eye in eyes), 0.05)

    def test_the_pictures_are_over_by_the_word(self):
        with open(MARKET, encoding="utf8") as file:
            source = file.read()
        fall, rescale = ([int(n) for n in re.search(name + r" = \[([\d, ]+)\]", source)[1].split(",")] for name in ("FALL", "RESCALE"))
        self.assertEqual(sorted(fall + rescale), fall + rescale)
        self.assertGreaterEqual(rescale[0] - fall[-1], 4)
        self.assertLessEqual(FIRST + rescale[1], WORD)

    def test_no_surprises(self):
        self.check_surprises()


opening.run("test_verse2_f1")
