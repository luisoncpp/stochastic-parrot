"""Loose pages the last ream blows out of the streets: clouds of instances that each turn their own way. Pure in t."""

import math

import numpy as np

from ... import paper
from ...swarm import Cloud
from . import land, plan

CLOUDS, EACH, SPEED = 10, 90, 420.0                   # pages of a cloud; how fast the blast runs along the streets


class Sheets:
    def __init__(self):
        dice, self._clouds = np.random.default_rng(31), []
        for k in range(CLOUDS):
            cloud = Cloud(f"k6_leaves{k}", EACH, land.TIMES * 0.9)
            cloud.model.data = paper.sheet(k % 6)
            street = np.where(np.arange(EACH) < EACH * 0.7, dice.uniform(-9, 9, EACH), dice.uniform(-220, 220, EACH))
            along = np.where(np.arange(EACH) < EACH * 0.7, dice.uniform(60, plan.DEEP + 60, EACH), dice.uniform(plan.DEEP + 20, plan.DEEP + 140, EACH))
            self._clouds.append((cloud, np.column_stack([street, along, np.full(EACH, -6.0)]), dice.uniform(0, 1, (EACH, 3))))

    def places(self, k, late):
        """Where cloud k's pages are, `late` seconds after the landing. Before the blast gets to them they lie under the street."""
        _, spots, dice = self._clouds[k]
        reach = np.hypot(spots[:, 0] - plan.LAST[0], spots[:, 1] - plan.LAST[1])
        age = np.clip(late - reach / SPEED, 0, None)
        out = 1 - np.exp(-2.2 * age)
        way = np.column_stack([0.12 * (dice[:, 0] - 0.5), -np.ones(EACH), np.zeros(EACH)])
        up = 7 + (26 + 34 * dice[:, 1]) * out
        moved = spots + way * ((30 + 60 * dice[:, 2]) * out)[:, None]
        moved[:, 2] = np.where(age > 0, up * np.minimum(age * 9, 1) - 6 * (1 - np.minimum(age * 9, 1)), -6.0)
        return moved

    def show(self, t, at):
        for k, (cloud, _, _) in enumerate(self._clouds):
            turn = 2.5 * (t - at) * (1 + 0.15 * k)
            cloud.move(self.places(k, t - at), (turn + k, 0.5 * math.sin(turn + k), k * 0.9 + 0.7 * turn))
