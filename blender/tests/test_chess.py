"""G1's game is chess: every move legal, Black copies until the last move, and that one is mate. From blender/: python -m unittest tests.test_chess"""

import importlib.util
import os
import unittest

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "film", "Private", "chess", "Private", "rules.py")
spec = importlib.util.spec_from_file_location("chess_rules", PATH)
rules = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rules)


def positions():
    board, seen = rules.START, []
    for move in rules.GAME:
        seen.append(board)
        board = rules.play(board, rules.ends(move))
    return [*seen, board]


class Game(unittest.TestCase):
    def test_every_move_is_legal(self):
        for k, (board, move) in enumerate(zip(positions(), rules.GAME)):
            self.assertIn(rules.ends(move), rules.legal(board, white=k % 2 == 0), move)

    def test_he_copies_every_move_but_the_last(self):
        pairs = list(zip(rules.GAME[::2], rules.GAME[1::2]))
        self.assertEqual([rules.mirrored(white) == black for white, black in pairs], [True, True, True, False])

    def test_the_last_move_is_mate_and_none_before_it(self):
        self.assertEqual([rules.mated(board, white=True) for board in positions()], [False] * 8 + [True])

    def test_three_moves_each_are_left_when_the_shot_starts(self):
        self.assertEqual(len(rules.GAME) - rules.PLAYED, 6)


class Rules(unittest.TestCase):
    """The checker itself must be able to say no."""

    def test_twenty_moves_from_the_start(self):
        self.assertEqual(len(rules.legal(rules.START, white=True)), 20)

    def test_a_check_one_can_answer_is_not_mate(self):
        board = rules.START
        for move in ("e2e4", "f7f6", "d1h5"):
            board = rules.play(board, rules.ends(move))
        self.assertTrue(rules.in_check(board, white=False))
        self.assertFalse(rules.mated(board, white=False))

    def test_fools_mate_is_mate(self):
        board = rules.START
        for move in ("f2f3", "e7e5", "g2g4", "d8h4"):
            board = rules.play(board, rules.ends(move))
        self.assertTrue(rules.mated(board, white=True))


if __name__ == "__main__":
    unittest.main()
