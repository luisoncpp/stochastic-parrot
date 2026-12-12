"""K4 and the rows' experts: faces without goggles, lids that blink and shut as they bow, nothing in the desks over the wave or as hands go up (J2), the nib on the box at the tick."""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from opening import Shot, frames_of, run  # noqa: E402
import world  # noqa: E402
from film.Private import holding, room, shots_k4, tempo5  # noqa: E402
from film.Private.arena.Private import crowd, heads, sitter  # noqa: E402

FIRST, DEPTH = 7.0, 1.25            # room's seating: the front row's radius and a row's depth
SOLID = ((0.045, 0.06, -0.05, 0.006), (0.06, 0.56, -0.04, 0.0), (0.1, 0.14, -0.8, 0.0))   # the desk's parts: radii past the row's edge, heights from its top
INSIDE = 0.0025


def frame_of(t):
    return round(t * 24)


def in_desks(spots):
    """How many points are inside a desk's wood by more than INSIDE."""
    radius, count = np.hypot(spots[:, 0], spots[:, 1]), 0
    for row in range(room.ROWS):
        edge, top = FIRST + DEPTH * row, room.desk_spot(row, 270)[2]
        for near, far, low, high in SOLID:
            count += int(((radius > edge + near + INSIDE) & (radius < edge + far - INSIDE) & (spots[:, 2] > top + low + INSIDE) & (spots[:, 2] < top + high - INSIDE)).sum())
    return count


def lids():
    return [o for o in bpy.data.objects if o.name.startswith("crowd_lids")]


class Faces(Shot, unittest.TestCase):
    name = "K4"

    def test_no_goggles(self):
        self.at(frames_of("K4")[0])
        faces = world.named("crowd_head", "ticker_head")
        self.assertGreater(len(faces), 100)
        for thing in faces:
            names = [m.name for m in thing.data.materials]
            self.assertFalse([n for n in names if "#F4EEE0', 0.0, ('rough', 0.16)" in n or "#120D0A" in n], thing.data.name)

    def test_varied(self):
        self.at(frames_of("K4")[0])
        faces = world.named("crowd_head")
        self.assertGreaterEqual(len({o.data.name for o in faces}), 12)
        wide = np.array([o.scale[0] for o in faces])
        self.assertGreater(wide.std(), 0.02)

    def test_lids_blink_and_shut(self):
        self.assertGreater(len(lids()), 100)
        shut = set()
        for frame in range(frames_of("K4")[0], frame_of(shots_k4.FIRST)):
            self.at(frame)
            shut |= {o.name for o in lids() if o.rotation_euler[0] > heads.SHUT - 0.05}
        self.assertTrue(3 <= len(shut) < len(lids()) / 2, len(shut))
        self.at(frame_of(tempo5.GROUND + 0.4))
        front = [o for o in lids() if o.parent.parent.location[2] < 0.7]
        self.assertTrue(front and all(o.rotation_euler[0] > heads.SHUT - 0.05 for o in front))


class Desks(Shot, unittest.TestCase):
    name = "K4"

    def test_nothing_in_the_desks(self):
        for frame in frames_of("K4")[::3]:
            self.at(frame)
            people = world.named("crowd_body", "crowd_head", "ticker_", "pen")
            self.assertEqual(in_desks(world.points(people)), 0, frame)

    def test_hands_up_from_upright(self):
        """J2's raise: the hands leave the desk upward, from the most upright sitter on."""
        for kind in range(crowd.KINDS):
            body = sitter.Sitter(crowd.look_of(kind))
            for up in np.linspace(0, 1, 13):
                for upright in (0.5, 1.5):
                    lean = crowd.UPRIGHT * upright * (1 - up)
                    spots = np.vstack(body.pose(round(lean * 24) / 24, round(up * 24) / 24)[1:])
                    over = spots[spots[:, 1] < sitter.EDGE / body.look.height]
                    self.assertTrue(not len(over) or over[:, 2].min() > body._high - INSIDE, (kind, up, upright))


class Tick(Shot, unittest.TestCase):
    name = "K4"

    def nib(self):
        pen, board = world.named("pen")[0], world.named("clipboard")[0]
        return board.matrix_world.inverted() @ (pen.matrix_world @ (holding.PINCH + holding.NIB * 0.05))

    def test_nib_on_the_box(self):
        box = Vector(holding.form_box(1))
        for frame in range(math.ceil(shots_k4.TICK[0] * 24), math.floor(shots_k4.TICK[1] * 24) + 1):
            self.at(frame)
            nib = self.nib()
            self.assertTrue(0.0035 < nib.z < 0.008, (frame, nib.z))
            self.assertLess((nib.xy - box.xy).length, 0.03, frame)
        self.at(frame_of(shots_k4.TICK[0] - 0.35))
        self.assertGreater(self.nib().z, 0.02)


run(__file__)
