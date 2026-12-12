"""The game, and enough of chess to prove it is one. No bpy. Squares are 0 to 63, a1 to h8, White in capitals.

No castling, en passant or promotion: none is on the way of this game.
"""

START = "RNBQKBNR" + "P" * 8 + "." * 32 + "p" * 8 + "rnbqkbnr"
GAME = ("c2c4", "c7c5", "d1a4", "d8a5", "a4c6", "a5c3", "c6c5", "c3c1")  # Black copies, copies, copies, and then mates
PLAYED = 2                                                                # moves already made when G1 starts
_AROUND = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))
_LEAPS = ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1))
_WAYS = {"r": _AROUND[:4], "b": _AROUND[4:], "q": _AROUND, "k": _AROUND, "n": _LEAPS}


def square(name):
    return "abcdefgh".index(name[0]) + 8 * (int(name[1]) - 1)


def ends(move):
    return square(move[:2]), square(move[2:])


def mirrored(move):
    """The same move from the other side of the board."""
    return "".join(c if c in "abcdefgh" else str(9 - int(c)) for c in move)


def _free(board, at, white):
    return board[at] == "." or board[at].isupper() != white


def _pawn(board, start, white):
    file, rank, ahead, found = start % 8, start // 8, 8 if white else -8, []
    if board[start + ahead] == ".":
        found.append(start + ahead)
        if rank == (1 if white else 6) and board[start + 2 * ahead] == ".":
            found.append(start + 2 * ahead)
    return found + [t for t in _pawn_takes(start, white) if board[t] != "." and _free(board, t, white) and abs(t % 8 - file) == 1]


def _pawn_takes(start, white):
    ahead = 8 if white else -8
    return [start + ahead + side for side in (-1, 1) if 0 <= start % 8 + side < 8 and 0 <= start + ahead < 64]


def _slides(board, start, white):
    kind, found = board[start].lower(), []
    for across, up in _WAYS[kind]:
        file, rank = start % 8 + across, start // 8 + up
        while 0 <= file < 8 and 0 <= rank < 8:
            at = rank * 8 + file
            if _free(board, at, white):
                found.append(at)
            if board[at] != "." or kind in "kn":
                break
            file, rank = file + across, rank + up
    return found


def _targets(board, start, attacks=False):
    white = board[start].isupper()
    if board[start].lower() == "p":
        return _pawn_takes(start, white) if attacks else _pawn(board, start, white)
    return _slides(board, start, white)


def play(board, move):
    start, end = move
    return "".join(board[start] if i == end else "." if i == start else piece for i, piece in enumerate(board))


def in_check(board, white):
    king = board.find("K" if white else "k")
    return any(king in _targets(board, i, attacks=True) for i, p in enumerate(board) if p != "." and p.isupper() != white)


def legal(board, white):
    """Every legal (start, end) of one side."""
    moves = [(i, end) for i, p in enumerate(board) if p != "." and p.isupper() == white for end in _targets(board, i)]
    return [move for move in moves if not in_check(play(board, move), white)]


def mated(board, white):
    return in_check(board, white) and not legal(board, white)
