"""The long tail: a shallow fan off the rump that bends onto the floor and drags, or hangs straight when he is held up off it."""

from dataclasses import replace

import numpy as np

from . import vec
from .parts import Feather

COUNT = 11
LONGEST = 1.25
STRAIGHT = 0.05  # the bend of a tail with no floor in reach: stiff quills hang straight


def _coverts(root, bend):
    made = []
    for row, (count, length) in enumerate(((9, 0.46), (7, 0.32))):
        for rank in np.linspace(-1, 1, count):
            along = vec.unit([0.34 * rank, np.cos(bend - 0.06), -np.sin(bend - 0.06)])
            up = np.array([0.5 * rank, np.sin(bend), np.cos(bend)])
            spot = np.array([0.08 * rank, -0.02, 0.06 + 0.018 * row - 0.04 * abs(rank)])
            made.append(Feather("covert", "covert", root + spot, along, up, length, 0.12, curl=bend * 0.3, arch=0.2))
    return made


def _quills(root, bend):
    made = []
    for i in np.argsort(-abs(np.arange(COUNT) - COUNT // 2)):
        rank = (i - COUNT // 2) / (COUNT // 2)
        along = vec.unit([0.3 * rank, np.cos(bend), -np.sin(bend)])
        up = np.array([0.35 * rank, np.sin(bend), np.cos(bend)])
        spot = np.array([0.07 * rank, 0, 0.03 - 0.035 * abs(rank) + 0.002 * rank])
        made.append(Feather("tail", "tail", root + spot, along, up, LONGEST * (1 - 0.45 * abs(rank)**1.3), 0.125,
                            curl=bend * (1 - 0.3 * abs(rank)**1.3), arch=0.14))
    return made


def feathers(body, pose):
    root = body.station(0.03)[0]
    bends = np.linspace(0.05, 1.5, 60)
    bend = float(np.interp(root[2] + 0.02, LONGEST * (1 - np.cos(bends)) / bends, bends))  # lands flat on the floor
    floor = {}
    if pose.floor:  # skipped at 0, so every pose that never sets it keeps the same arithmetic
        bend += (STRAIGHT - bend) * min(pose.floor / LONGEST, 1.0)
        floor = {"floor": Feather.floor - pose.floor}
    turn = vec.turn([0, 0, 1], -pose.tail_sway) @ vec.turn(vec.X, pose.tail_lift)
    return [replace(f, root=root + turn @ (f.root - root), along=turn @ f.along, up=turn @ f.up, **floor)
            for f in _quills(root, bend) + _coverts(root, bend)]
