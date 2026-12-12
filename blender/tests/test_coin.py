"""F2's coin obeys gravity, the floor and rolling. From blender/: python -m unittest tests.test_coin"""

import importlib
import math
import os
import sys
import types
import unittest

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "film", "Private")


def _load(name):
    """A module of the film without the film, which needs Blender."""
    if "coinfilm" not in sys.modules:
        sys.modules["coinfilm"] = types.ModuleType("coinfilm")
        sys.modules["coinfilm"].__path__ = [HERE]
    return importlib.import_module(f"coinfilm.{name}")


coin, tempo2 = _load("coin"), _load("tempo2")
STEP = 1e-3


def slope(of, t):
    return (of(t + STEP) - of(t - STEP)) / (2 * STEP)


def ticks(start, end, count=200):
    return [start + (end - start) * (k + 0.5) / count for k in range(count)]


class Coin(unittest.TestCase):
    def test_the_order_of_things(self):
        self.assertLess(coin.START + 0.15, coin.LEAVES)
        self.assertLess(coin.LEAVES, coin.LANDS)
        self.assertLess(coin.ROLLS, coin.END - 1.0)

    def test_it_falls_under_gravity(self):
        edges = [coin.LEAVES, coin.LANDS]
        for hop in coin.HOPS[:2]:
            edges.append(edges[-1] + hop)
        for a, b in zip(edges, edges[1:]):
            for t in ticks(a + 0.01, b - 0.01, 10):
                bend = (coin.height(t + STEP) - 2 * coin.height(t) + coin.height(t - STEP)) / STEP ** 2
                self.assertAlmostEqual(bend, -coin.GRAVITY, delta=0.01)

    def test_it_touches_the_floor_and_never_enters_it(self):
        for t in ticks(coin.LEAVES, coin.END, 600):
            self.assertGreaterEqual(coin.height(t), -1e-9)
        for t in ticks(coin.ROLLS, coin.END):
            self.assertEqual(coin.height(t), 0.0)
            self.assertAlmostEqual(coin.centre(t)[2], coin.RADIUS * math.cos(coin.lean(t)))

    def test_it_rolls_without_slipping_along_its_heading(self):
        for t in ticks(coin.ROLLS + 0.01, coin.END - 0.01):
            vx, vy = (slope(lambda u, i=i: coin.ground(u)[i], t) for i in (0, 1))
            self.assertAlmostEqual(math.hypot(vx, vy), slope(coin.spin, t) * coin.RADIUS, delta=0.02)
            self.assertAlmostEqual(math.atan2(vx, -vy), coin.yaw(t), delta=0.03)

    def test_nothing_jumps(self):
        for t in ticks(coin.LEAVES, coin.END - STEP, 2000):
            self.assertLess(math.dist(coin.centre(t), coin.centre(t + STEP)), 0.008)
            self.assertLess(abs(coin.yaw(t + STEP) - coin.yaw(t)), 0.03)
            self.assertLess(abs(coin.spin(t + STEP) - coin.spin(t)), 0.06)

    def test_it_lands_on_its_edge_and_ends_face_on(self):
        self.assertAlmostEqual(math.cos(coin.flip(coin.LANDS)), 0.0)
        self.assertAlmostEqual(coin.yaw(coin.END), math.pi / 2)
        self.assertAlmostEqual(coin.spin(coin.END), 0.0)
        self.assertLess(math.hypot(*coin.ground(coin.END)), 1e-9)

    def test_it_leaves_on_its_word_and_lands_on_a_beat(self):
        self.assertAlmostEqual(coin.LEAVES, tempo2.WORDS["coin"])
        self.assertAlmostEqual(coin.LANDS, tempo2.at(1, 2))

    def test_the_portrait_can_be_read_before_the_cut(self):
        """Upright and facing the lens for the last half second, within 25 degrees."""
        for t in ticks(coin.CUT - 0.5, coin.CUT):
            self.assertLess(abs(coin.spin(t)), math.radians(25), t)
            self.assertLess(abs(coin.yaw(t) - math.pi / 2), math.radians(25), t)

    def test_it_falls_past_the_hand(self):
        fall = next(t for t in ticks(coin.LEAVES + 0.4, coin.LANDS, 2000) if coin.centre(t)[2] < coin.TOP - 0.05)
        self.assertGreater(math.dist(coin.ground(fall), coin.ground(coin.LEAVES)), 0.2)


if __name__ == "__main__":
    unittest.main()
