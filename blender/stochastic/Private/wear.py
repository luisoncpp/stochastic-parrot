"""What he wears or holds: the medal, the crown, the chalk."""

from dataclasses import dataclass, replace

import numpy as np

from . import medal, vec
from .body import Body
from .head import Head
from .legs import Leg
from .parts import Ball, Shell, Sweep

POINTS = 7
THICK = 0.0185  # the chalk's radius: 5 mm in the film


@dataclass(frozen=True)
class Wearer:
    body: Body
    head: Head
    foot: Leg


def _moved(part, place, turn):
    """A part with its points sent through `place` and its directions through the matrix `turn`."""
    if isinstance(part, Shell):
        return replace(part, points=place(part.points))
    if isinstance(part, Ball):
        return replace(part, centre=place(part.centre), axes=turn @ part.axes)
    return replace(part, centres=place(part.centres), side=part.side @ turn.T)


def _crown_shell():
    phis, shares = np.linspace(0, 2 * np.pi, POINTS * 24, endpoint=False), np.linspace(0, 1, 9)
    wave = np.abs((phis * POINTS / (2 * np.pi)) % 1 - 0.5) * 2
    heights = 0.06 + 0.085 * wave**1.3
    rings = []
    for radius, order in ((0.158, shares), (0.146, shares[::-1])):
        for share in order:
            reach = radius * (1 + 0.14 * share * heights / 0.145)
            rings.append(np.column_stack([reach * np.sin(phis), -reach * np.cos(phis), share * heights]))
    grid = np.arange(len(rings) * len(phis)).reshape(len(rings), -1)
    below, across = np.roll(grid, -1, axis=0), np.roll(grid, -1, axis=1)
    faces = np.stack([grid, across, np.roll(below, -1, axis=1), below], axis=-1).reshape(-1, 4)
    return Shell("crown", "gold", np.vstack(rings), faces)


def _crown_tips():
    angles = 2 * np.pi * np.arange(POINTS) / POINTS
    reach = 0.152 * 1.14
    spots = np.column_stack([reach * np.sin(angles), -reach * np.cos(angles), np.full(POINTS, 0.15)])
    return [Ball(f"crown_tip_{i}", "gold", spot, np.eye(3) * 0.0155) for i, spot in enumerate(spots)]


def _crown(pose, wearer):
    tip = vec.turn(vec.X, -0.1)
    seat = np.array([0.0, 0.0, 0.17 + pose.crown_lift])
    turn = wearer.head.turn @ tip
    parts = [_crown_shell(), *_crown_tips()]
    return [_moved(part, lambda points: wearer.head.place(np.asarray(points) @ tip.T + seat), turn) for part in parts]


def chalk_tip(foot, longer=0.0):
    middle, way = foot.held()
    return middle + (0.105 + longer) * way


def _chalk(pose, wearer):
    middle, way = wearer.foot.held()
    shares = np.linspace(-0.045, 0.105 + pose.chalk, 12)
    radii = np.column_stack([np.interp(shares, [-0.045, -0.043, 0.1 + pose.chalk, 0.105 + pose.chalk], [0.85 * THICK, THICK, THICK, 0.5 * THICK])] * 2)
    return [Sweep("chalk", "chalk", middle + shares[:, None] * way, radii, vec.unit(np.array([0.0, 0.6, 0.8]) - way * (way @ [0.0, 0.6, 0.8])))]


PIECES = {"medal": medal.solids, "crown": _crown, "chalk": _chalk}


def solids(pose, wearer):
    return [part for piece in pose.wear for part in PIECES[piece](pose, wearer)]
