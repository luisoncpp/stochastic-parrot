"""Promises of the film module that need no Blender: the shots cover the song, and its clock behaves."""

import ast
import functools
import importlib
import importlib.util
import os
import sys
import types
import unittest

PRIVATE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "film", "Private")


def load_clock():
    spec = importlib.util.spec_from_file_location("film_clock", os.path.join(PRIVATE, "clock.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sources():
    return {name: open(os.path.join(PRIVATE, name), encoding="utf-8").read()
            for name in os.listdir(PRIVATE) if name.startswith("shots_")}


@functools.lru_cache(maxsize=None)
def pure(name):
    """A module of film/Private that needs no Blender, relative imports included."""
    if "film_pure" not in sys.modules:
        package = types.ModuleType("film_pure")
        package.__path__ = [PRIVATE]
        sys.modules["film_pure"] = package
    try:
        return importlib.import_module(f"film_pure.{name}")
    except ImportError:
        return None  # it needs Blender


def names_for(tree):
    """What a shot's times are written with: pure modules, names taken from them, and the file's own constants."""
    known = {}
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.level == 1:
            for alias in node.names:
                found = pure(node.module or alias.name)
                if found is None:
                    continue
                known[alias.asname or alias.name] = getattr(found, alias.name) if node.module else found
        if isinstance(node, ast.Assign):
            try:
                exec(compile(ast.Module([node], []), "shots", "exec"), known)
            except Exception:
                continue  # not a constant made of times
    return known


@functools.lru_cache(maxsize=None)
def registered():
    found = []
    for text in sources().values():
        tree = ast.parse(text)
        calls = [c for n in tree.body if isinstance(n, ast.FunctionDef) for c in n.decorator_list
                 if isinstance(c, ast.Call) and getattr(c.func, "id", "") == "shot"]
        known = names_for(tree) if calls else {}
        for call in calls:
            name, start, end = (eval(compile(ast.Expression(a), "shots", "eval"), known) for a in call.args)
            found.append((start, end, name))
    return sorted(found)


class Coverage(unittest.TestCase):
    def test_every_registered_shot_is_seen(self):
        marks = sum(line.startswith("@shot(") for text in sources().values() for line in text.splitlines())
        self.assertEqual(len(registered()), marks)

    def test_every_frame_belongs_to_exactly_one_shot(self):
        shots, to_frame = registered(), load_clock().to_frame
        self.assertEqual(to_frame(shots[0][0]), 0)
        for (_, end, name), (start, _, after) in zip(shots, shots[1:]):
            self.assertEqual(to_frame(end), to_frame(start), f"{name} to {after}")

    def test_the_film_ends_with_the_song(self):
        self.assertAlmostEqual(registered()[-1][1], 235.60)

    def test_every_shot_file_is_imported_by_the_module(self):
        text = open(os.path.join(os.path.dirname(PRIVATE), "__init__.py"), encoding="utf-8").read()
        for name in sources():
            self.assertRegex(text, rf"\b{name[:-3]}\b")

    def test_shots_do_not_simulate_or_roll_unseeded_dice(self):
        for name, text in sources().items():
            self.assertNotRegex(text, r"random\.(random|uniform|randrange|choice)\(|rigidbody|\btime\.time", name)


class Clock(unittest.TestCase):
    def setUp(self):
        self.clock = load_clock()

    def test_easing_starts_and_ends_where_it_says(self):
        for ease in (self.clock.seg, self.clock.lin):
            self.assertEqual((ease(0, 1, 2), ease(3, 1, 2)), (0.0, 1.0))

    def test_moves_hold_still_between_paths(self):
        arrive, leave = ((0.0, (0.0, 0.0)), (0.5, (1.0, 2.0)), (1.0, (3.0, 1.0))), ((2.0, (3.0, 1.0)), (3.0, (5.0, 0.0)))
        self.assertEqual({self.clock.moves(t / 10, arrive, leave) for t in range(10, 21)}, {(3.0, 1.0)})
        self.assertEqual((self.clock.moves(-1, arrive, leave), self.clock.moves(9, arrive, leave)), ((0.0, 0.0), (5.0, 0.0)))
        steps = [self.clock.moves(f / 24, arrive, leave) for f in range(73)]
        self.assertLess(max(abs(a - b) for p, q in zip(steps, steps[1:]) for a, b in zip(p, q)), 0.4)

    def test_feathers_darken_and_never_lighten(self):
        levels = [self.clock.darkness(t) for t in range(236)]
        self.assertEqual(levels, sorted(levels))
        self.assertEqual((levels[0], levels[-1]), (0.0, 1.0))

    def test_darkness_never_jumps(self):
        levels = [self.clock.darkness(f / 24) for f in range(5654)]
        self.assertLess(max(b - a for a, b in zip(levels, levels[1:])), 0.01)


if __name__ == "__main__":
    unittest.main()
