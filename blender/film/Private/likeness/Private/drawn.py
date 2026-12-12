"""Where the drones of a drawn bird are, in the model's metres: along the edges of his feathers, his beak's, and filling his eyes.

Which places are drawn is chosen once, so a drone keeps its feather from pose to pose. numpy only.
"""

import numpy as np
import stochastic

# tone of a feather: (drones' colour, spacing along its edges in model metres, share of its length that is drawn)
EDGES = {"flight": ("wing", 0.05, 0.12), "inner": ("wing", 0.055, 0.12), "tail": ("wing", 0.055, 0.3), "covert": ("covert", 0.06, 0.55), "shoulder": ("body", 0.07, 0.7),
         "crest": ("crest", 0.035, 0.1), "crest_mid": ("gold", 0.03, 0.05), "head": ("head", 0.035, 0.62), "cheek": ("gold", 0.035, 0.62), "mask": ("head", 0.026, 0.3),
         "bib": ("head", 0.055, 0.72), "breast": ("body", 0.06, 0.72), "belly": ("body", 0.07, 0.75), "trouser": ("body", 0.08, 0.8)}
SOLIDS = {"beak_upper": "beak", "beak_lower": "low", "crown": "gold", "eye_1": "eye", "eye_-1": "eye", "skull": "body"}
KEPT = {"shoulder": 0.5, "trouser": 0.35, "head": 0.75}     # share of the feathers of a tone that are drawn, unless it is drawn finely
AHEAD = np.array([0.0, -1.0, 0.0])


def _width(t):
    """Half a feather's width along its length, for a width of 1."""
    return 0.5 * np.sqrt(np.clip(3.2 * t, 0, 1)) * np.sqrt(np.clip(1 - t ** 5, 0, 1))


def _along(feather, t):
    """Points of its middle line."""
    if abs(feather.curl) < 1e-4:
        ahead, rise = feather.length * t, 0 * t
    else:
        angle, radius = feather.curl * t, feather.length / feather.curl
        ahead, rise = radius * np.sin(angle), radius * (1 - np.cos(angle))
    along = feather.along / np.linalg.norm(feather.along)
    side = np.cross(along, feather.up)
    side /= np.linalg.norm(side)
    return feather.root + np.outer(ahead, along) + np.outer(rise, np.cross(side, along)), side


def _edge_places(feather, fine):
    """(t, side) of the drones on its rim."""
    _, spacing, share = EDGES[feather.tone]
    long_ones = ("flight", "inner", "crest", "crest_mid", "tail")
    first = share if feather.tone in long_ones else 1 - share
    count = max(int((1 - first) * feather.length * fine / spacing), 2)
    t = first + (0.995 - first) * np.arange(count) / (count - 1)
    return np.concatenate([t, t[:-1]]), np.concatenate([np.ones(count), -np.ones(count - 1)])


def _swept(part, fine):
    """Points of a half of the beak and the way each faces."""
    rows = np.arange(2, len(part.centres), 1)
    side = np.broadcast_to(part.side, part.centres.shape)[rows]
    front = np.cross(side, np.gradient(part.centres, axis=0)[rows])
    front /= np.linalg.norm(front, axis=1, keepdims=True)
    angles, (a, b) = np.linspace(0, 2 * np.pi, int(14 * fine), endpoint=False), part.radii[rows].T[:, :, None]
    out = [side * np.sin(angle) + front * np.cos(angle) for angle in angles]
    points = [part.centres[rows] + side * a * np.sin(angle) + front * b * np.cos(angle) for angle in angles]
    return np.vstack(points), np.vstack(out)


def _ball(part, fine):
    """The skull, dotted evenly. Not where the beak is."""
    count = int(260 * fine ** 2)
    up = 1 - 2 * (np.arange(count) + 0.5) / count
    turn, reach = np.arange(count) * 2.39996, np.sqrt(1 - up ** 2)
    ways = np.column_stack([reach * np.cos(turn), reach * np.sin(turn), up])
    ways = ways[ways[:, 1] > -0.62]
    return part.centre + 0.97 * ways @ part.axes.T, ways @ part.axes.T


def _eye(part, fine):
    u, v = (grid.ravel() for grid in np.meshgrid(np.linspace(-1, 1, int(7 * fine)), np.linspace(-1, 1, int(17 * fine))))
    inside = u ** 2 + v ** 2 <= 1.02
    u, v = u[inside], v[inside]
    out = np.sqrt(np.clip(1 - u ** 2 - v ** 2, 0, 1)) + 0.4
    return part.centre + np.column_stack([u, out, v]) @ part.axes.T, np.tile(part.axes[:, 1], (len(u), 1))


def _solid(part, fine):
    if part.name == "crown":
        middle = part.points.mean(axis=0)
        rows = np.arange(0, len(part.points), max(int(9 / fine), 1))
        return part.points[rows], part.points[rows] - middle
    return (_eye if part.name.startswith("eye") else _ball if part.name == "skull" else _swept)(part, fine)


class Likeness:
    def __init__(self, pose, **how):
        """pose: the one that decides which places are drawn. how: only (groups of feathers, default all), fine (how much closer together),
        seen (the way to whoever looks, in his own space), solid (the skull's surface too)."""
        feathers, solids = stochastic.anatomy(pose)
        self._fine, self._seen, only = how.get("fine", 1.0), np.array(how.get("seen", AHEAD)), how.get("only")
        dice, self._plan, self.tones = np.random.default_rng(5), [], []
        for group, members in feathers.items():
            for k, feather in enumerate(members):
                if (only is None or group in only) and self._drawn(group, feather, dice.random()):
                    self._plan.append((group, k, *_edge_places(feather, self._fine)))
                    self.tones += [EDGES[feather.tone][0]] * len(self._plan[-1][2])
        self._parts = []
        for k, part in enumerate(solids):
            if part.name in SOLIDS and (part.name != "skull" or how.get("solid")):
                kept = np.flatnonzero(_solid(part, self._fine)[1] @ self._seen > -0.25 * np.linalg.norm(_solid(part, self._fine)[1], axis=1))
                self._parts.append((k, kept))
                self.tones += [SOLIDS[part.name]] * len(kept)

    def _drawn(self, group, feather, luck):
        if feather.tone not in EDGES or (luck > KEPT.get(feather.tone, 1.0) and self._fine <= 1):
            return False
        if group in ("body", "head", "trousers", "scapulars") and not feather.tone.startswith("crest"):
            return feather.up @ self._seen > 0.05
        return group != "wings" or feather.tone != "under"

    def at(self, pose):
        """The drones' places for a pose, in the order of `tones`."""
        feathers, solids = stochastic.anatomy(pose)
        found = []
        for group, k, t, sign in self._plan:
            feather = feathers[group][k]
            middle, side = _along(feather, t)
            found.append(middle + np.outer(sign * _width(t) * feather.width, side))
        return np.vstack(found + [_solid(solids[k], self._fine)[0][kept] for k, kept in self._parts])
