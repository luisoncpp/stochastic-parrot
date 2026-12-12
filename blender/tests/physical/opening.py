"""Opens a shot for a physical test, and what every shot of verse 1 must hold."""

import os
import sys
import unittest

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(os.path.dirname(HERE))]
sys.dont_write_bytecode = True

import film  # noqa: E402
import stochastic  # noqa: E402
import world  # noqa: E402

MAKER = (stochastic.Bird, stochastic.Pose, stochastic.POSES)
FACE = ("lips", "gape", "beads", "pupils")  # parts of a face that take turns
LEG = 0.379 * stochastic.SCALE  # hip to ankle, standing
FLOORS = ("bowl", "floor", "bench", "lectern", "perch", "table")


def opened(name):
    _, show = film.open_shot(name, MAKER)

    def at(frame):
        show(frame)
        bpy.context.view_layer.update()
    return at


def frames_of(name):
    first, end, _ = film.SHOTS[name]
    return range(first, end)


def foot():
    return world.lowest(world.named("claw_", "toe_"))


def run(name):
    """Runs the calling file's tests. Arguments after -- choose some of them."""
    chosen = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    unittest.main(argv=[name, *chosen], exit=False)


class Shot:
    """Opens its shot once for all the tests of a class."""
    name = ""

    @classmethod
    def setUpClass(cls):
        cls.at = staticmethod(opened(cls.name))

    def near(self, some, others, limit):
        self.assertTrue(some and others, f"missing: {some} {others}")
        self.assertLess(world.gap(some, others), limit, f"{[o.name for o in some]} to {[o.name for o in others]}")

    def stands(self, *frames):
        for frame in frames:
            self.at(frame)
            self.assertLess(world.drop(foot(), world.named(*FLOORS)), 0.015, frame)

    def check_leg(self, *frames):
        """The lifted leg is a leg, not an arm: hip to ankle is at most 1.7 times what it is when he stands."""
        for frame in frames:
            self.at(frame)
            self.assertLess(world.length(world.bird_parts("thigh")[:1]) / LEG, 1.7, frame)

    def look_down(self, *frames):
        """He looks down at what he writes: the beak's tip is well below the middle of his head."""
        for frame in frames:
            self.at(frame)
            skull, beak = (world.points(world.bird_parts(name)) for name in ("skull", "beak_upper"))
            self.assertGreater(skull[:, 2].mean() - beak[:, 2].min(), 0.07, frame)

    def check_board(self, frame):
        self.at(frame)
        names = [os.path.basename(i.filepath) for i in world.images_on(world.named("slate")[0])]
        self.assertIn("board.png", names)
        self.assertEqual(world.named("stroke", "bar", "axis", "frame"), [])

    def check_surprises(self, forgiven=()):
        """The bird isn't re-posed, only moved: it would cost half a second a frame."""
        poser, stochastic.Bird.pose = stochastic.Bird.pose, lambda bird, pose: None
        self.addCleanup(setattr, stochastic.Bird, "pose", poser)
        self.assertEqual(world.surprises(self.at, frames_of(self.name), FACE + forgiven), [])
