"""G1-G2's chess table. Public interface: Table, with every piece on it, and the game that is played. The board's middle is x = y = 0.

Files run along X (the a-file is at -X), ranks along Y (White is at -Y). He stands beside the a-file, on the table.
"""

from .Private import board, pieces, rules, room

__all__ = ["CELL", "EDGE", "TOP", "FELL", "GAME", "Table", "build_room", "facing", "grip_height", "spot", "topple"]

CELL, EDGE, TOP, FELL = board.CELL, board.EDGE, board.TOP, pieces.FELL  # TOP: the table's top. EDGE: half the board, border included
GAME = rules.GAME
Table, spot, facing, build_room = board.Table, board.spot, board.facing, room.build
grip_height, topple = pieces.grip_height, pieces.topple
