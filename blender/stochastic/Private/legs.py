"""Legs and zygodactyl feet: feathered thigh, scaly shank, two toes forward and two back. A foot can lift and grip."""

import numpy as np

from . import vec
from .parts import Feather, Sweep

TOES = ((-0.24, 0.17), (0.3, 0.19), (2.72, 0.14), (3.5, 0.11))  # angle from straight ahead, length
GIRTH_AT, GIRTH = (0, 0.5, 1), (0.16, 0.12, 0.048)  # of the thigh
GRIP = 2.5   # radians a toe curls over its length
RAISED = -1.05  # the lifted foot turns its sole forward
SEATED, SEATED_TURN = np.array([0.2, -0.4, 0.1]), -1.0  # where a sitting bird's sole is, and how far it tips up
STEP_HEIGHT, STEP_DROOP = 0.075, 0.55  # of a foot in the air


def _step(pose, phase):
    """(metres ahead of its standing place, share of a step in the air) of a walking foot. A planted foot only moves back."""
    phase = phase % 2
    if phase >= 1:
        return pose.pace * (1.5 - phase), 0.0
    return pose.pace * (float(vec.ease(phase)) - 0.5), float(np.sin(np.pi * phase))


class Leg:
    """A left leg. The right one is mirrored. Only a leg that `may_lift` answers raise_foot and grip."""

    def __init__(self, pose, body, may_lift):
        lift = float(vec.ease(pose.raise_foot)) if may_lift else 0.0
        self._grip = pose.grip if may_lift else 0.0
        centre, _, (side, _) = body.station(0.24)
        self._hip = centre + np.array([side * 0.52, -0.05, 0.0])
        breast, _, out = body.frame(0.6, 0.42)
        planted = np.array([0.16, vec.mix(-0.04, 0.02, pose.posture), 0.0])
        ahead, air = _step(pose, pose.stride + (0 if may_lift else 1))
        planted = vec.mix(planted + [0, -ahead, STEP_HEIGHT * air], SEATED, pose.sit)
        swing = np.array([0.06, -0.12, 0.0]) * np.sin(np.pi * lift)
        held = breast + out * 0.2 + np.array(pose.reach) * [1, -1, 1]
        self._sole = vec.mix(planted, held, lift) + swing
        tip = (RAISED + pose.foot_tip) * lift + (STEP_DROOP * air * (1 - pose.sit) + SEATED_TURN * pose.sit) * (1 - lift)
        self._turn = vec.turn([0, 0, 1], -pose.foot_turn * lift) @ vec.turn(vec.X, tip)
        self._ankle = self._at([0.0, vec.mix(0.1, 0.05, pose.posture), vec.mix(0.155, 0.185, pose.posture)])
        if pose.foot_roll * lift:
            self._roll(pose.foot_roll * lift)

    def _roll(self, angle):
        """Twists the foot about the line from its ankle to its ball: neither moves, the toes turn round it."""
        twist = vec.turn(self._ankle - self._at([0, 0, 0.035]), angle)
        self._sole = self._ankle + twist @ (self._sole - self._ankle)
        self._turn = twist @ self._turn

    def _at(self, local):
        """From foot space (sole at the origin, toes along -Y) to the world."""
        return self._sole + np.asarray(local, float) @ self._turn.T

    def _curled(self, i):
        """Foot-space centres of a toe and the direction its tip points."""
        angle, length = TOES[i]
        ahead, up = np.array([np.sin(angle), -np.cos(angle), 0]), np.array([0, 0, 1.0])
        shares = np.linspace(0, 1, 30)
        bends = -GRIP * self._grip * shares
        steps = np.cos(bends)[:, None] * ahead + np.sin(bends)[:, None] * up
        run = np.vstack([np.zeros(3), np.cumsum((steps[:-1] + steps[1:]) / 2, axis=0)]) * length / 29
        rise = 0.03 + 0.026 * np.sin(shares * np.pi) - 0.008 * shares
        return run + rise[:, None] * up, (ahead, bends[-1])

    def _toe(self, i):
        centres, (ahead, bend) = self._curled(i)
        shares = np.linspace(0, 1, 30)
        knuckles = 1 + 0.1 * np.abs(np.sin(shares * np.pi * 3.5))
        radii = np.column_stack([(0.03 - 0.012 * shares) * knuckles] * 2)
        side = self._turn @ vec.cross(ahead, [0, 0, 1])
        return [Sweep(f"toe_{i}", "leg", self._at(centres), radii, side), self._claw(i, centres[-1], (ahead, bend))]

    def _claw(self, i, base, heading):
        ahead, bend = heading
        shares, up = np.linspace(0, 1, 14), np.array([0, 0, 1.0])
        onward = np.cos(bend) * ahead + np.sin(bend) * up
        over = np.cos(bend) * up - np.sin(bend) * ahead
        drop = 0.018 * np.sin(shares * 2.2) - 0.045 * shares**2
        centres = base - onward * 0.022 + shares[:, None] * 0.099 * onward + drop[:, None] * over
        centres[:, 2] = np.maximum(centres[:, 2], 0.004 - 0.4 * self._grip)
        radii = np.column_stack([(0.019 * (1 - shares)**0.7 + 0.001) * np.minimum(0.4 + shares * 3.5, 1)] * 2)  # rooted inside the toe
        return Sweep(f"claw_{i}", "claw", self._at(centres), radii, self._turn @ vec.cross(ahead, up))

    def held(self):
        """The foot-space place of a held stick: its middle and its direction, in the world."""
        return self._at([0.0, -0.035, -0.012]), self._turn @ vec.X

    def tips(self):
        """Where the four claws end."""
        return np.array([self._toe(i)[1].centres[-1] for i in range(len(TOES))])

    def solids(self):
        shares = np.linspace(0, 1, 36)
        ball = self._at([0, 0, 0.035])
        shank = np.array([vec.mix(self._ankle, ball, s) for s in shares])
        scales = 1 + 0.07 * np.abs(np.sin(shares * np.pi * 7))
        thigh = np.array([vec.mix(self._hip, self._ankle, s) for s in shares])
        girth = np.interp(shares, GIRTH_AT, GIRTH) * 0.94
        made = [Sweep("shank", "leg", shank, np.column_stack([0.033 * scales] * 2)),
                Sweep("thigh", "skin", thigh, np.column_stack([girth] * 2))]
        return made + [part for i in range(len(TOES)) for part in self._toe(i)]

    def _trouser_row(self, row, share):
        down = vec.unit(self._ankle - self._hip)
        front, girth = vec.unit(vec.cross(vec.X, -down)), np.interp(share, GIRTH_AT, GIRTH)
        count, length, made = 17 - row, 0.17 - 0.075 * max(share, 0.0), []
        lean = 0.06 - 0.3 * max(share, 0.0) ** 3  # the cuff closes round the ankle
        for i in range(count):
            theta = 2 * np.pi * (i + row % 2 / 2) / count
            out = np.sin(theta) * vec.X + np.cos(theta) * front
            root = vec.mix(self._hip, self._ankle, share) + out * girth * 0.95
            made.append(Feather("contour", "trouser", root, vec.unit(down + out * lean), out, length, length * 0.6,
                                curl=-0.35, arch=0.3))
        return made

    def feathers(self):
        """Trousers."""
        return [f for row, share in enumerate(np.linspace(-0.22, 0.92, 10)) for f in self._trouser_row(row, share)]
