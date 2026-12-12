"""What must hold physically in G1 and G2, measured on the built shots. From blender/: blender -b --factory-startup -P tests/physical/test_prechorus2_chess.py"""

import itertools
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opening  # noqa: E402
from opening import world  # noqa: E402
from film.Private import chess, game, shots_g1, shots_g2  # noqa: E402
from film.Private.chess.Private import pieces  # noqa: E402
from film.Private.clock import FPS, to_frame  # noqa: E402

CELL = chess.CELL
SHUTTER, SAMPLES = 0.5, 12  # render_film.SHUTTER, and G2B's shutter samples (its show.blur)
WINDOW = 3.4                # a tower's window cell is 3.4 m tall (city/Private/chessmen.py, _facade)


def frames(start, end):
    return range(math.ceil(start * FPS), math.floor(end * FPS) + 1)


def carried(side):
    """Frames in which a side's queen is off the board."""
    return [f for end in side["lands"] for f in frames(end - game.FLIGHT + 0.06, end - 0.03)]


class G1(opening.Shot, unittest.TestCase):
    name = "G1"

    def queen(self, name):
        return world.named(f"piece_{name}")

    def test_his_claw_holds_the_queen_he_moves(self):
        for frame in carried(game.BLACK):
            self.at(frame)
            self.near(self.queen("d8"), world.bird_parts("claw_", "toe_"), 0.004)

    def test_the_grandmasters_fingers_hold_his(self):
        hand = None
        for frame in carried(game.WHITE):
            self.at(frame)
            hand = hand or min(world.named("hand_"), key=lambda o: world.gap(self.queen("d1"), [o]))
            self.near(self.queen("d1"), [hand], 0.005)

    def test_no_piece_moves_unless_something_holds_it(self):
        for name, side in (("d1", game.WHITE), ("d8", game.BLACK)):
            held, before = set(carried(side)), None
            for frame in opening.frames_of("G1"):
                at = game.queen(frame / FPS, side)
                if before and (at - before).length > 0.004:
                    self.assertTrue({frame - 2, frame - 1, frame, frame + 1, frame + 2} & held, f"{name} at {frame}")
                before = at

    def test_pieces_at_rest_stand_on_the_board(self):
        for frame in (2834, 2866, 2889):
            self.at(frame)
            for thing in world.named("piece_"):
                if thing.name[6:] in ("d1", "d8", "c1", "c5", "e1"):
                    continue
                self.assertAlmostEqual(world.points([thing])[:, 2].min(), chess.spot("a1").z, delta=0.0006, msg=thing.name)

    def test_the_queens_stand_on_their_squares_after_each_move(self):
        for side in (game.WHITE, game.BLACK):
            for square, end in zip(side["way"][1:], side["lands"]):
                self.assertLess((game.queen(end + 0.02, side) - chess.spot(square)).length, 1e-5)

    def test_taken_and_fallen_pieces_lie_on_something(self):
        self.at(2898)
        for name in ("piece_c1", "piece_c5"):
            low = world.lowest(world.named(name))
            self.assertLess(world.drop(low, world.named("table", "chessboard")), 0.004, name)

    def test_the_king_is_touched_as_it_falls(self):
        self.at(to_frame(game.RESIGN))
        self.near(world.named("piece_e1"), world.named("hand_"), 0.006)

    def test_he_stands_on_the_table_between_hops(self):
        hops = [f for start, end, *_ in shots_g1.HOPS for f in frames(start, end)]
        self.stands(*(f for f in range(2831, 2898, 5) if f not in hops))

    def test_his_leg_is_a_leg(self):
        self.check_leg(*range(2832, 2898, 5))

    def test_he_looks_down_at_the_move(self):
        self.look_down(*(to_frame(end - 0.08) for end in game.BLACK["lands"]))

    def test_nothing_goes_through_anything(self):
        for frame in range(2831, 2898, 2):
            self.at(frame)
            bird = world.bird_parts("claw_", "toe_", "shank", "thigh", "beak", "skull", "torso")
            people = world.named("body_", "head_", "upper_", "fore_", "hand_")
            self.assertEqual(world.crossing(bird, people), [], frame)
            standing = [o for o in world.named("piece_") if o.name[6:] not in ("d8", "c1", "c5", "e1")]
            self.assertEqual(world.crossing(world.bird_parts("claw_", "toe_", "shank"), standing), [], frame)
            self.assertEqual(world.crossing(world.named("body_"), world.named("chessboard", "piece_", "window", "clock")), [], frame)

    def test_he_is_not_hidden_by_the_grandmaster_at_the_mate(self):
        self.at(to_frame(game.MATE + 0.1))
        for part in ("beak_upper", "eye"):
            x, y, _ = world.on_screen(world.centre(world.bird_parts(part)[0]))
            self.assertTrue(0.05 < x < 0.95 and 0.05 < y < 0.97, part)

    def test_nothing_pops(self):
        self.check_surprises()


class G2(opening.Shot, unittest.TestCase):
    name = "G2"

    def test_the_king_lies_on_the_table(self):
        self.at(to_frame(game.RESIGN + 0.55))
        low = world.lowest(world.named("piece_e1"))
        self.assertLess(world.drop(low, world.named("table", "chessboard")), 0.004)

    def test_nothing_comes_into_the_lens(self):
        for frame in range(2898, 2928, 3):
            self.at(frame)
            eye = [tuple(opening.bpy.context.scene.camera.matrix_world.translation)]
            self.assertGreater(min(math.dist(eye[0], p) for p in world.points(world.named("piece_", "hand_"))), 0.03, frame)


class G2B(opening.Shot, unittest.TestCase):
    name = "G2B"

    def radius(self, name):
        return pieces.BASE[{"1": "rnbqkbnr", "8": "rnbqkbnr"}.get(name[1], "pppppppp")["abcdefgh".index(name[0])]]

    def test_the_board_and_the_city_are_the_same_picture(self):
        cut = to_frame(shots_g2.CUT)
        self.at(cut)
        city = {k: world.on_screen(world.centre(world.named(f"tower_{k}")[0]))[:2] for k in ("a7", "e7", "h7", "c4", "e2")}
        board = opening.opened("G2")
        board(cut)
        for name, seen in city.items():
            x, y, _ = world.on_screen(world.centre(world.named(f"piece_{name}")[0]))
            self.assertLess(math.hypot(x - seen[0], y - seen[1]), 0.006, name)
        type(self).at = staticmethod(opening.opened("G2B"))

    def test_towers_never_go_through_each_other(self):
        for frame in range(2928, 2983):
            self.at(frame)
            found = [(o.name[6:], o.location) for o in world.named("tower_")]
            scale = found[0][1].length and world.named("tower_")[0].scale[0]
            for (a, p), (b, q) in itertools.combinations(found, 2):
                self.assertGreater((p - q).length, scale * (self.radius(a) + self.radius(b)), f"{a} {b} {frame}")

    def test_they_all_move_at_once_on_the_word(self):
        before, after = to_frame(shots_g2.BROKE - 0.05), to_frame(shots_g2.BROKE + shots_g2.SLIDE)
        self.at(before)
        start = {o.name: o.location.copy() for o in world.named("tower_")}
        self.at(after)
        moved = [n for n, p in start.items() if (p - opening.bpy.data.objects[n].location).length > 100]
        self.assertEqual(len(moved), 14)

    def test_sliding_towers_keep_their_windows(self):
        """While one frame's shutter is open a tower moves less than two windows, or the averaged samples smear its windows away (2:03)."""
        for frame in range(2928, 2983):
            self.at(frame - SHUTTER / 2)
            opened = {o.name: o.location.copy() for o in world.named("tower_")}
            self.at(frame + SHUTTER * ((SAMPLES - 1) / SAMPLES - 0.5))
            travel = max((p - opening.bpy.data.objects[n].location).length for n, p in opened.items())
            self.assertLess(travel, 2 * WINDOW, frame)


    def test_the_white_side_stays_lit_to_the_cut(self):
        """Put out in the last frames, the white towers read as pieces losing their texture (2:03)."""
        for frame in range(2928, 2983):
            for sample in (-SHUTTER / 2, SHUTTER / 2):
                self.at(frame + sample)
                powers = {n.outputs[0].default_value for m in opening.bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.name == "power"}
                self.assertGreaterEqual(min(powers), 0.8, frame)

opening.run(__file__)
