"""Someone seated at a desk, posed by numbers: the back curls, the arms are solved, and nothing goes into the wood. One mesh per look and pose, made when it is first needed.

Their own space is `human`'s: they face -Y, the hips at (0, 0), and everything is divided by their height.
"""

import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from ... import human, room
from . import spine
from .joined import joined, points

HIP, TOP = room.row_spot(0, 270), room.desk_spot(0, 270)
EDGE, HIGH = HIP[1] - TOP[1], TOP[2] - HIP[2]     # the desk's near edge, ahead of their hips (negative) and above their floor
BOWED = 0.42                                      # how much further the head goes than the neck
OVER, SLEEVE = 0.012, 0.006                       # between forehead and hands, between sleeve and desk
WRIST = (0.135, -0.455)
PAIR = (-1, 1)


def desk(look):
    """The height of the desk's top in their own space."""
    return HIGH / look.height + human.DROP["sit"]


def _moved(spots, place, turn):
    return spots @ np.array(turn.to_matrix()).T + np.array(place)


def face(look):
    """The head with everything on it, in one mesh."""
    name = f"crowd_head_{look.skin}{look.hair}{look.style}{look.glasses}"
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    mouth, brows = human.mouth_spot(), [(human.brow(look, side), human.brow_spot(side)) for side in PAIR]
    if look.glasses == "none":                    # bare: eyes under heavy lids, no lenses to stare out of
        return joined(name, [(human.bare_head(look), (0, 0, 0)), (human.eyes(look), (0, 0, 0)), (human.lips(look), mouth), *brows])
    return joined(name, [(human.head(look), (0, 0, 0)), (human.pupils(), (0, 0, 0)), (human.lips(look), mouth), *brows])


class Sitter:
    def __init__(self, look, shapes=("flat", "flat")):
        """shapes: of the right and the left hand."""
        self.look, self._made, self._high = look, {}, desk(look)
        self._parts = [human.body(look, "sit")]
        for side, name in zip(PAIR, shapes):
            self._parts += [human.upper(look), human.fore(look), human.hand(look, side, name)]
        self._cut = [points(mesh) for mesh in self._parts]
        self._mesh = joined("crowd_sitter", [(mesh, (0, 0, 0)) for mesh in self._parts])
        self._back = spine.upper_part(self._parts[0], self._cut[0])
        self._face = points(human.head(look))
        self.most = self._limit()

    def _limit(self):
        """How far the back can curl before the forehead is on the hands."""
        low, high = 0.0, 1.35
        top = max(piece[:, 2].max() for piece in self.pose(0, 0)[3::3])
        for _ in range(14):
            middle = (low + high) / 2
            place, pitch = self._skull(middle, 1.0)
            spots = _moved(self._face, place, Matrix.Rotation(pitch, 3, "X").to_quaternion())
            low, high = (middle, high) if spots[:, 2].min() > top + OVER else (low, middle)
        return low

    def _skull(self, curl, bow):
        place, turn = spine.bend(np.array([[0.0, -0.006, human.NECK]]), curl)
        return Vector(place[0]), turn + BOWED * bow

    def head(self, bow):
        """(place, pitch) of the head."""
        return self._skull(bow * self.most, bow)

    def pose(self, bow, up):
        """The points of each piece. bow, up: 0 to 1."""
        curl = bow * getattr(self, "most", 0.0)
        torso = np.array(self._cut[0])
        torso[self._back] = spine.bend(torso[self._back], curl)[0]
        made = [torso]
        for k, side in enumerate(PAIR):
            made += self._arm(side, (curl, up), self._cut[1 + 3 * k:4 + 3 * k])
        return made

    def _arm(self, side, acts, pieces):
        """acts: (curl, up)."""
        (curl, up), start = acts, human.shoulder(self.look, side)
        start = Vector(spine.bend(np.array([start]), curl)[0][0])
        low, high = -0.6, 1.2
        for _ in range(9):
            middle = (low + high) / 2
            low, high = (low, middle) if self._clear(self._laid(side, (start, up, middle), pieces)[1]) else (middle, high)
        return self._laid(side, (start, up, high), pieces)

    def _laid(self, side, how, pieces):
        """how: (the shoulder, up, the elbow's height as an angle)."""
        start, up, lift = how
        palm, way = Vector((0, -math.sin(up * 1.52), -math.cos(up * 1.52))), Vector((-side * 0.22 * (1 - up), -math.cos(up * 1.45), math.sin(up * 1.45) - 0.24 * (1 - up)))
        turn = human.aim(way, palm)
        hand = _moved(pieces[2], (0, 0, 0), turn)
        rest = Vector((side * WRIST[0], WRIST[1], self._high + 0.0015 - hand[:, 2].min())) - way.normalized() * 0.018
        wrist = start + self._toward(rest - start, up, side)
        pole = Vector((side * math.cos(lift), 0.15, math.sin(lift))).lerp(Vector((side, 0.35, -0.2)), up)
        elbow, wrist = human.solve(start, wrist, pole)
        return [_moved(pieces[0], start, human.hang(elbow - start)), _moved(pieces[1], elbow, human.hang(wrist - elbow)), hand + np.array(wrist + way.normalized() * 0.018)]

    def _toward(self, rest, up, side):
        high = Vector((side * 0.05, -0.06, 0.535))
        along = rest.normalized().lerp(high.normalized(), up).normalized()
        return along * (rest.length + (high.length - rest.length) * up)

    def _clear(self, spots):
        near = spots[spots[:, 1] < EDGE / self.look.height + 0.02]
        return not len(near) or near[:, 2].min() > self._high + SLEEVE

    def mesh(self, bow, up):
        """The body in a pose, rounded to the nearest one that was made."""
        key = (round(bow * 24), round(up * 24))
        if key not in self._made:
            mesh = self._mesh.copy()
            self.fill(mesh, *(k / 24 for k in key))
            self._made[key] = mesh
        return self._made[key]

    def fill(self, mesh, bow, up):
        mesh.vertices.foreach_set("co", np.vstack(self.pose(bow, up)).astype(np.float32).ravel())
        mesh.update()
