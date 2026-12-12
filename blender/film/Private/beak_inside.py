"""The inside of his beak, for a lens in his mouth: the two halves as horn troughs, and if asked the mouth (palate flesh, tongue, the skin at the corners). Cut from the beak's own sweeps.

Built in head space (model's metres), hung from `root`, which is scaled to the film's. The jaw turns about the bird's own hinge.
The upper half lifts too, as a parrot's does: otherwise its hook would hang across the gap.
"""

import numpy as np
import stochastic
from mathutils import Matrix, Vector

from . import kit
from .build import Build

HINGE = Vector((0, -0.08, -0.06))       # of the lower half, as in stochastic (tested)
ROOT = Vector((0, -0.12, 0.08))         # where the upper half bends
LIFT = 0.6                              # how much it lifts, against the jaw
THIN = 0.84                             # the inner wall's size, against the outer
CUTS = {"beak_upper": (np.radians(62), np.radians(298)), "beak_lower": (np.radians(-82), np.radians(82))}
CORNER, SKIN = 12, 8                    # how many rings the skin joins; its rows


def sweeps():
    """The bird's own parts by name, in head space. Shut."""
    pose = stochastic.Pose()
    parts = {p.name: p for p in stochastic.anatomy(pose)[1]}
    skull = parts["skull"].centre
    return {name: (parts[name].centres - skull, parts[name].radii) for name in ("beak_upper", "beak_lower", "tongue")}


def _arc(sweep, angles, size):
    """Rings of points at these angles; 0 is the belly side. size: a share of the outer radii, one per ring and angle, or one."""
    centres, radii = sweep
    way = np.gradient(centres, axis=0)
    way /= np.linalg.norm(way, axis=1, keepdims=True)
    down = np.cross([1.0, 0, 0], way)
    size = np.broadcast_to(size, (len(centres), len(angles)))
    x = (radii[:, :1] * np.sin(angles) * size)[..., None] * np.array([1.0, 0, 0])
    return centres[:, None] + x + (radii[:, 1:] * np.cos(angles) * size)[..., None] * down[:, None]


def _fine(sweep, count=84):
    old, new = np.linspace(0, 1, len(sweep[0])), np.linspace(0, 1, count)
    return tuple(np.column_stack([np.interp(new, old, column) for column in values.T]) for values in sweep)


def _shell(name, sweep, looks):
    """A half of the beak as a trough with a rounded edge. looks: (outside, flesh, horn): flesh lines its root, horn its point."""
    angles, (outside, flesh, horn) = np.linspace(*CUTS[name], 41), looks
    sweep = _fine(sweep)
    k = np.arange(len(sweep[0]))
    ridge = 0.02 * np.abs(np.sin(k * 0.42))[:, None] * np.sin(np.linspace(0, np.pi, 41)) ** 0.5
    outer, inner = _arc(sweep, angles, 1.0), _arc(sweep, angles, THIN - ridge)
    edge = lambda side: np.stack([outer[:, side], (outer[:, side] + inner[:, side]) / 2 * 1.0 + (outer[:, side] - outer[:, side * 0 + (1 if side == 0 else -2)]) * 0.5, inner[:, side]], axis=1)
    shape, cut = Build(), int(len(k) * 0.5)
    shape.sheet(outer.tolist(), (outside, True))
    shape.sheet(inner[:cut + 1].tolist(), (flesh, True)).sheet(inner[cut:].tolist(), (horn, True))
    shape.sheet(edge(0).tolist(), (horn, True)).sheet(edge(-1).tolist(), (horn, True))
    return shape.obj("inside_" + name[5:]), (outer[:, 0], outer[:, -1])


def _tongue(sweep, look):
    centres, radii = _fine(sweep, 40)
    angles = np.linspace(0, 2 * np.pi, 33)[:-1]
    groove = 1 - 0.16 * np.exp(-((angles - np.pi) / 0.35) ** 2)[None, :]
    rings = _arc((centres + [0, 0.006, -0.026], radii * [0.8, 0.72]), angles, np.broadcast_to(groove, (40, 32)))
    return Build().shut(rings.tolist(), (look, True)).obj("inside_tongue")


class Mouth:
    def __init__(self, flesh=True):
        """flesh: False builds the beak only, horn all through: no tongue, no skin at the corners (K7: a mouth seen from inside reads as polygons)."""
        own, horn = sweeps(), kit.mat("#A8742A", rough=0.3)
        lining = kit.mat("#5A2026", rough=0.22) if flesh else horn
        self.root = kit.add(None)
        self.upper, up = _shell("beak_upper", own["beak_upper"], (kit.mat("#C08A2C", rough=0.3), lining, horn))
        self.lower, low = _shell("beak_lower", own["beak_lower"], (kit.mat("#7E5320", rough=0.3), lining if flesh else kit.mat("#8E6224", rough=0.3), kit.mat("#6A4418", rough=0.3)))
        self.tongue = _tongue(own["tongue"], kit.mat("#8A4450", rough=0.2)) if flesh else None
        picks = np.linspace(2, 34, CORNER).astype(int)
        self._edges = [[(one[picks]) for one in edge] for edge in (up, low)]
        self.skin = [Build().sheet(np.zeros((SKIN, CORNER, 3)).tolist(), (kit.mat("#4A1820", rough=0.3), True)).obj("inside_gape") for _ in range(2)] if flesh else []
        for part in self.parts:
            part.parent = self.root
        self.root.scale = [stochastic.SCALE] * 3

    @property
    def parts(self):
        return [thing for thing in (self.upper, self.lower, self.tongue, *self.skin) if thing]

    def open(self, jaw):
        """jaw: radians the lower half is down, as Pose.jaw."""
        turn = lambda at, angle: Matrix.Translation(at) @ Matrix.Rotation(angle, 4, "X") @ Matrix.Translation(-at)
        up, down = turn(ROOT, -LIFT * jaw), turn(HINGE, jaw)
        self.upper.matrix_local, self.lower.matrix_local = up, down
        if self.tongue:
            self.tongue.matrix_local = turn(HINGE, 0.82 * jaw)
        for side, thing in enumerate(self.skin):
            top, low = (np.array([m @ Vector(p) for p in edge[side]]) for m, edge in ((up, self._edges[0]), (down, self._edges[1])))
            share = np.linspace(0, 1, SKIN)[:, None, None]
            out = -np.sin(np.pi * share) * np.array([0.012 * np.sign(top[0][0]), 0, 0])
            inward = np.sin(np.pi * share) * np.linspace(0, 1, CORNER)[None, :, None] ** 2 * np.array([0, 0.06, 0])
            thing.data.vertices.foreach_set("co", (top * (1 - share) + low * share + out + inward).astype(np.float32).ravel())
            thing.data.update()
