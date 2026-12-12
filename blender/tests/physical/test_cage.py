"""What must hold physically in the cage, measured on it alone. From blender/:

blender -b --factory-startup -P tests/physical/test_cage.py
"""

import math
import os
import sys
import unittest

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opening  # noqa: E402
from opening import MAKER, world  # noqa: E402
from film.Private import cage, people, stage  # noqa: E402

SPOT, YAW = Vector((0.3, -3.2, -1.8)), math.pi
PARTS = ("cage_bars", "cage_rings", "cage_door", "cage_pane", "cage_hinges", "cage_lock", "cage_straps", "cage_shackle", "cage_staple")


def islands(thing):
    """The separate pieces of a mesh, as (low corner, high corner, tree)."""
    owner = list(range(len(thing.data.vertices)))

    def root(k):
        while owner[k] != k:
            owner[k] = owner[owner[k]]
            k = owner[k]
        return k
    for a, b in (e.vertices for e in thing.data.edges):
        owner[root(a)] = root(b)
    same = {}   # caps and seams are built with their own copies of a rim's points: weld them
    for k, v in enumerate(thing.data.vertices):
        owner[root(same.setdefault(tuple(round(c, 5) for c in v.co), k))] = root(k)
    groups, spots = {}, [thing.matrix_world @ v.co for v in thing.data.vertices]
    for face in thing.data.polygons:
        groups.setdefault(root(face.vertices[0]), []).append(tuple(face.vertices))
    made = []
    for faces in groups.values():
        used = np.array([spots[k] for face in faces for k in face])
        made.append((used.min(axis=0) - 0.001, used.max(axis=0) + 0.001, BVHTree.FromPolygons(spots, faces, epsilon=0.0008)))
    return made


def touching(one, other):
    return bool((one[0] <= other[1]).all() and (other[0] <= one[1]).all() and one[2].overlap(other[2]))


class Cage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        stage.Stage(MAKER)
        cls.cage = cage.Cage(SPOT, YAW)
        cls.chief = people.Person("chief").put(SPOT, YAW)
        bpy.context.view_layer.update()

    def setUp(self):
        self.shut(1.0)

    def shut(self, share, swing=0.0):
        self.cage.shackle(share).swing(swing).fall(0)
        bpy.context.view_layer.update()

    def part(self, name):
        return world.named(name)[0]

    def test_a_lens_fits_between_the_bars_and_a_man_does_not(self):
        feet = [self.cage.bar(k)[0] for k in range(self.cage.bars)]
        gaps = [(a - b).length - 0.05 for a, b in zip(feet, feet[1:])]
        self.assertGreater(min(gaps), 0.12)
        self.assertLess(max(gaps), 0.22)

    def test_bars_are_where_it_says(self):
        for k in range(self.cage.bars):
            foot, top = self.cage.bar(k)
            hit = self.cage.bars and world._tree(self.part("cage_bars")).find_nearest((foot + top) / 2)
            self.assertLess(hit[3], 0.026, k)

    def test_everything_is_held(self):
        for share in (0.0, 1.0):
            self.shut(share)
            left = [piece for name in PARTS for piece in islands(self.part(name))]
            reached, edge = [], [min(left, key=lambda piece: piece[0][2])]
            left = [other for other in left if other is not edge[0]]   # pieces hold arrays: remove() would compare them
            while edge:
                piece = edge.pop()
                near = [other for other in left if touching(piece, other)]
                left = [other for other in left if not any(other is one for one in near)]
                reached, edge = reached + [piece], edge + near
            self.assertEqual([tuple((a[0] + a[1]) / 2) for a in left], [], share)

    def test_no_floor(self):
        spots = world.points([self.part(name) for name in PARTS])
        low = spots[spots[:, 2] < SPOT.z + 0.08]
        self.assertGreater(np.hypot(low[:, 0] - SPOT.x, low[:, 1] - SPOT.y).min(), 1.05)
        self.assertAlmostEqual(spots[:, 2].min(), SPOT.z, 3)

    def test_lock_hangs_on_the_door(self):
        straps, lock = self.part("cage_straps"), self.part("cage_lock")
        for swing in (0.0, -1.2):
            self.shut(0.0, swing)
            self.assertTrue(world.crossing([straps], [lock]), swing)
            self.assertTrue(world.crossing([straps], [self.part("cage_door")]), swing)
        self.shut(1.0)
        height = world.centre(lock)[2] - SPOT.z
        self.assertTrue(1.82 < height < 1.95, height)

    def test_shackle_closes(self):
        bow, staple = self.part("cage_shackle"), self.part("cage_staple")
        eye = world.points([staple])
        middle = Vector(eye[eye[:, 1] > eye[:, 1].max() - 0.029].mean(axis=0))
        for share, through in ((0.0, False), (0.6, False), (1.0, True)):
            self.shut(share)
            near = world._tree(bow).find_nearest(middle)[3]
            self.assertEqual(near < 0.009, through, (share, near))
            self.assertEqual(world.crossing([bow], [staple]), [], share)
        for k in range(11):
            self.shut(k / 10)
            self.assertEqual(world.crossing([bow], [staple]), [], k)

    def test_claw_point_is_on_the_bow(self):
        for share in (0.0, 0.5, 0.7, 1.0):
            self.shut(share)
            self.assertLess(world._tree(self.part("cage_shackle")).find_nearest(self.cage.claw_at)[3], 0.006, share)

    def test_pane_fills_its_frame(self):
        middle, wide, tall, normal = self.cage.pane
        self.assertLess((normal - Vector((0, 1, 0))).length, 1e-5)  # toward the throne once it is turned
        pane, door = world.points([self.part("cage_pane")]), world._tree(self.part("cage_door"))
        self.assertAlmostEqual(float(np.ptp(pane[:, 0])), wide, 4)
        self.assertAlmostEqual(float(np.ptp(pane[:, 2])), tall, 4)
        for across, up in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)):
            self.assertLess(door.find_nearest(self.cage.on_pane(across, up))[3], 0.02, (across, up))
        self.assertIsNone(door.ray_cast(middle - normal * 0.2, normal, 0.4)[0])

    def test_the_door_swings_free_and_stays_on_its_hinges(self):
        fixed = [self.part(name) for name in ("cage_bars", "cage_rings", "cage_staple")]
        for swing in (0.0, -0.4, -1.2, -1.9):
            self.shut(0.0, swing)
            self.assertEqual(world.crossing([self.part("cage_door"), self.part("cage_pane")], fixed), [], swing)
            self.assertTrue(world.crossing([self.part("cage_door")], [self.part("cage_hinges")]), swing)

    def test_the_professor_stands_inside(self):
        skin = [o for o in world.meshes() if world.part_of(o, self.chief.root)]
        spots = world.points(skin) - np.array(SPOT)
        self.assertLess(np.hypot(spots[:, 0], spots[:, 1]).max(), 1.0)
        self.assertTrue(1.7 < spots[:, 2].max() < cage.HEIGHT - 1.0)

    def test_it_falls_whole(self):
        before = self.cage.claw_at, self.cage.pane[0]
        self.cage.fall(4.0)
        self.assertLess((self.cage.claw_at - before[0] - Vector((0, 0, 4))).length, 1e-5)
        bpy.context.view_layer.update()
        self.assertLess(world._tree(self.part("cage_shackle")).find_nearest(self.cage.claw_at)[3], 0.006)


if __name__ == "__main__":
    opening.run("test_cage")
