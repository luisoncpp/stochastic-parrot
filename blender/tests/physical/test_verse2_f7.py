"""F7, the seal: blender -b --factory-startup -P tests/physical/test_verse2_f7.py"""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
import opening  # noqa: E402
import stochastic  # noqa: E402
import world  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
from film.Private import parliament, shots_v2_f7 as shot  # noqa: E402
from film.Private.clock import FPS, darkness  # noqa: E402

FIRST, AFTER = opening.frames_of("F7")[0], opening.frames_of("F7")[-1] + 1
PRESSED, DARK_OVER, OFF = (math.ceil(t * FPS) for t in (shot.PRESS, shot.LIGHT, shot.LIFT))
MARK = 0.0235 * parliament.SIZE     # nothing of the mark is further out, and the rim round it is
SOME = (FIRST, FIRST + 18, PRESSED - 10, PRESSED - 3, PRESSED + 1, DARK_OVER + 1, OFF + 6, AFTER - 1)


class F7(opening.Shot, unittest.TestCase):
    name = "F7"

    def unposed(self):
        """Posing him costs seconds a frame, and some tests need only the places of things."""
        poser, stochastic.Bird.pose = stochastic.Bird.pose, lambda bird, pose: None
        self.addCleanup(setattr, stochastic.Bird, "pose", poser)

    def test_he_stands_on_the_desk(self):
        self.stands(*SOME)

    def test_the_claw_holds_the_seal_all_along(self):
        for frame in SOME:
            self.at(frame)
            claws = world.bird_parts("claw_")[:4]
            self.near(claws, world.named("seal"), 0.004)

    def test_the_leg_stays_a_leg(self):
        self.check_leg(*SOME)

    def test_the_seal_rests_on_the_wax_while_it_is_down(self):
        self.at(DARK_OVER + 1)
        low = world.points(world.named("seal"))[:, 2].min()
        self.assertAlmostEqual(low, shot.PAPER + parliament.WAX, delta=0.003)

    def test_it_covers_the_lens(self):
        self.unposed()
        for frame in range(PRESSED, DARK_OVER):
            self.at(frame)
            for x, y in ((0.02, 0.02), (0.98, 0.02), (0.5, 0.5), (0.02, 0.98), (0.98, 0.98)):
                self.assertEqual(world.first_hit(x, y), "seal_shade", (frame, x, y))

    def test_it_never_cuts_him(self):
        for frame in (*SOME, PRESSED - 12, PRESSED - 7, OFF + 2, OFF + 12):
            self.at(frame)
            solid = [o for o in world.bird_parts("torso", "shank", "beak") if "001" not in o.name]
            self.assertEqual(world.crossing(world.named("seal"), solid), [], frame)

    def test_the_mark_is_seen_and_he_is_in_the_picture(self):
        for frame in (DARK_OVER, OFF + 6, AFTER - 1):
            self.at(frame)
            self.assertTrue(world.in_frame(world.named("wax")[0]))
            whole = world.points(world.bird_parts("skull", "head"))  # the crest's feathers are part of "head"
            self.assertLess(max(world.on_screen(p)[1] for p in whole), 1.0, frame)

    def test_the_mark_is_on_the_screen_for_half_a_second(self):
        """Rays from the lens reach the middle of the mark and six places round it, with nothing in the way."""
        wax = world.named("wax")[0]
        for frame in range(AFTER - 12, AFTER):
            self.at(frame)
            for k in range(7):
                spot = wax.matrix_world @ Vector((0.016 * math.cos(k) * (k > 0), 0.016 * math.sin(k) * (k > 0), parliament.WAX))
                x, y, _ = world.on_screen(spot)
                self.assertEqual(world.first_hit(x, y), "wax", (frame, k))
                self.assertGreater(y, 0.08, (frame, k))

    def test_nothing_pops(self):
        """The wax and the shade come and go only in the dark: up to the first frame after it, whose picture is a cut away."""
        self.unposed()
        found = world.surprises(self.at, range(FIRST, AFTER), opening.FACE)
        self.assertEqual([f for f in found if not (f[1] in ("wax", "seal_shade") and PRESSED <= f[0] <= DARK_OVER)], [])

    def points_up(self, thing, turn):
        """The mark's own up is up in the picture, within 12 degrees."""
        up = Vector((-math.sin(turn), math.cos(turn), 0)) * 0.005
        (x0, y0, _), (x1, y1, _) = (world.on_screen(thing.matrix_world @ (Vector(thing.data.vertices[0].co) * Vector((0, 0, 1)) + k * up)) for k in (-1, 1))
        self.assertLess(abs(math.degrees(math.atan2((x1 - x0) * 16 / 9, y1 - y0))), 12, thing.name)

    def test_the_crest_is_upright_on_the_seal_and_in_the_wax(self):
        """Where the mark's up is, is read off the mesh by check_profile: it fails with the mark turned otherwise."""
        self.at(PRESSED - 6)
        self.points_up(world.named("seal")[0], math.pi)
        self.at(AFTER - 1)
        self.points_up(world.named("wax")[0], parliament.LEAN)

    def check_profile(self, thing, how):
        """The mark's outline, read off the mesh: a head that looks one way, with three feathers on it, and nothing like a leaf."""
        turn, inside = how
        c, s, size = math.cos(turn), math.sin(turn), parliament.SIZE / 1000
        local = [v.co for v in thing.data.vertices]
        faces = [tuple(p.vertices) for p in thing.data.polygons if all(inside(local[i]) for i in p.vertices)]
        tree = BVHTree.FromPolygons(local, faces)

        def there(x, y):
            return tree.ray_cast(Vector((size * (x * c - y * s), size * (x * s + y * c), 1)), Vector((0, 0, -1)))[0] is not None
        spots = [(x, y) for x in range(-22, 23) for y in range(-22, 23)]
        mine = {spot for spot in spots if there(*spot)}
        other = {(-x, y) for x, y in mine}
        self.assertLess(len(mine & other) / len(mine | other), 0.7, "the same on both sides, as a leaf is")
        self.assertTrue(all(there(-2.5 + 7 * math.cos(a), -1 + 7 * math.sin(a)) for a in (0.6, 1.5, 2.5, 3.5, 4.5, 5.5)), "no round head")
        arc = [there(-2.5 + 15.2 * math.cos(math.radians(a)), -1 + 15.2 * math.sin(math.radians(a))) for a in range(55, 165)]
        self.assertEqual(sum(b and not a for a, b in zip(arc, arc[1:])), 3, "not three feathers")
        self.assertTrue(there(17, -8) and not there(12, -10.5), "no hook on the beak")
        self.assertTrue(all(there(x, y) for x in range(5, 9) for y in range(0, 5)), "the beak hangs apart from the head")
        self.assertEqual(len(self.pieces(mine)), 1, "in pieces, as a paw is: the crest and the beak must grow out of the head")
        tips = [there(-2.5 + 20.5 * math.cos(math.radians(a)), -1 + 20.5 * math.sin(math.radians(a))) for a in range(55, 180)]
        self.assertLess(20.5 * sum(tips), 0.8 * 15.2 * sum(arc), "feathers as wide at the tip as fingers are")

    def pieces(self, spots):
        """The groups of spots that touch, biggest first."""
        left, groups = set(spots), []
        while left:
            edge = group = {left.pop()}
            while edge:
                edge = {(x + i, y + j) for x, y in edge for i in (-1, 0, 1) for j in (-1, 0, 1)} & left
                left -= edge
                group = group | edge
            groups.append(group)
        return sorted(groups, key=len, reverse=True)

    def luma(self, thing, spot):
        """How light the paint is under a place of the thing's own."""
        tree = BVHTree.FromPolygons([v.co for v in thing.data.vertices], [tuple(p.vertices) for p in thing.data.polygons])
        which = tree.ray_cast(Vector((*spot, 1)), Vector((0, 0, -1)))[2]
        shader = next(n for n in thing.data.materials[thing.data.polygons[which].material_index].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        return float(np.dot(shader.inputs["Base Color"].default_value[:3], (0.2126, 0.7152, 0.0722)))

    def test_the_mark_is_wax_on_a_darker_field(self):
        """As red as the rim, not a pale pink, and much lighter than what is behind it and than the eye."""
        self.at(AFTER - 1)
        wax, turn = world.named("wax")[0], Matrix.Rotation(parliament.LEAN, 3, "Z") * (parliament.SIZE / 1000)
        rim = max((v.co for v in wax.data.vertices), key=lambda p: p.z)
        mark, field, eye = (self.luma(wax, (turn @ Vector(p))[:2]) for p in ((-4, -10, 0), (12, -13, 0), (0.6, 0.4, 0)))
        edge = self.luma(wax, tuple(0.999 * c for c in rim[:2]))
        self.assertLess(mark, 1.6 * edge)
        self.assertGreater(mark, 6 * field)
        self.assertGreater(mark, 6 * eye)

    def test_the_mark_is_his_profile_on_the_seal_and_in_the_wax(self):
        self.at(AFTER - 1)
        self.check_profile(world.named("wax")[0], (parliament.LEAN, lambda p: p.z > parliament.WAX - 0.00101 and math.hypot(p.x, p.y) < MARK))
        self.check_profile(world.named("seal")[0], (math.pi, lambda p: p.z < -parliament.NECK + 0.00001 and math.hypot(p.x, p.y) < MARK))

    def test_his_plumage_is_as_dark_as_the_story_is(self):
        self.at(FIRST)
        node = next(n for m in bpy.data.materials if m.name.startswith("plumage") for n in m.node_tree.nodes if n.name == "feathers_dark")
        self.assertAlmostEqual(node.outputs[0].default_value, darkness(FIRST / FPS), delta=0.01)

    def test_the_members_are_different_people(self):
        self.at(FIRST)
        roots = {o.parent for o in world.named("crowd_head")}
        self.assertGreaterEqual(len({r.data.name for r in roots}), 25)
        self.assertGreater(len(roots), 150)


if __name__ == "__main__":
    opening.run("test_verse2_f7.py")
