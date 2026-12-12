"""The medal on its ribbon: worn, or held open over him by two hands that lower it onto his neck."""

import numpy as np

from . import vec
from .parts import Ball, Sweep

HELD = 0.12                 # share of the ribbon where a hand holds it; before that its end hangs loose
ROUND = np.radians(93)     # from straight ahead to the hand
LOOP = (0.325, 0.44)        # half width and how far ahead of the head the held ribbon goes
SWING, FURTHER = -0.4, 1.5  # radians a raised leg pushes the medal round the breast, to his right; how much more per metre it crosses to that side
RADIUS, WIDE = 0.115, 0.04  # of the disc; half the ribbon's width. A human's, so they are big on him
HANG, BLEND = 0.3, 0.36    # how low it hangs below the hands; the lift over which it settles


def _worn(body, swing):
    shares = np.linspace(0, 1, 60)
    frames = [body.frame(u, theta) for u, theta in zip(0.97 - 0.362 * shares**1.5, np.pi - (np.pi - 0.045) * shares + swing * shares**2)]
    centres = np.array([point + out * (0.05 + 0.02 * np.sin(np.pi * s)) for s, (point, _, out) in zip(shares, frames)])
    return centres, np.array([out for _, _, out in frames])


def _held(head, lift):
    """The left half of the ribbon round the front of the head, and which way its face looks."""
    shares = np.linspace(0, 1, 60)
    along = np.clip((shares - HELD) / (1 - HELD), 0, 1)
    angles = ROUND * (1 - along)
    loose = np.clip(HELD - shares, 0, None) / HELD
    drop = HANG * along**1.5 + 0.12 * loose
    centres = head.centre + np.column_stack([LOOP[0] * np.sin(angles), -LOOP[1] * np.cos(angles) + 0.03 * loose, lift - 0.15 - drop])
    outs = np.column_stack([np.sin(angles), -np.cos(angles), np.zeros(60)])
    return centres, outs


def _path(body, head, how):
    lift, swing = how
    worn, outs = _worn(body, swing)
    share = float(vec.ease(lift / BLEND))
    if share == 0:
        return worn, outs
    held, facing = _held(head, lift)
    mixed = vec.mix(outs, facing, share)
    return vec.mix(worn, held, share), mixed / np.linalg.norm(mixed, axis=1, keepdims=True)


def _ribbon(centres, outs):
    ahead = np.gradient(centres, axis=0)
    sides = np.cross(outs, ahead / np.linalg.norm(ahead, axis=1, keepdims=True))
    return Sweep("ribbon", "ribbon", centres, np.full((60, 2), (WIDE, 0.0022)), sides)


def _disc(body, head, how):
    """(centre, out, down) of the medal."""
    lift, swing = how
    point, down, out = body.frame(0.545, swing)
    centre, share = point + out * 0.062, float(vec.ease(lift / BLEND))
    if share:
        bottom = head.centre + np.array([0, -LOOP[1], lift - 0.15 - HANG])
        centre = vec.mix(centre, bottom + [0, 0, -RADIUS], share)
        out, down = vec.mix_dir(out, [0, -1, 0], share), vec.mix_dir(down, [0, 0, -1], share)
    return centre, out, down


def spot(body, head, how):
    """A point of the left half of the ribbon and the way its face looks. how: (lift, share of its length)."""
    centres, outs = _path(body, head, (how[0], 0.0))
    return centres[round(how[1] * 59)], outs[round(how[1] * 59)]


def solids(pose, wearer):
    worn = 1 - float(vec.ease(min(pose.medal_lift / BLEND, 1.0)))
    swing = (SWING - FURTHER * float(np.clip(-pose.reach[0] - 0.1, 0, 0.5))) * float(vec.ease(pose.raise_foot)) * worn
    centre, out, down = _disc(wearer.body, wearer.head, (pose.medal_lift, swing))
    axes = np.column_stack([vec.unit(vec.cross(out, down)), out, down])
    disc = Ball("medal", "gold", centre, axes * [RADIUS, 0.012, RADIUS])
    boss = Ball("medal_boss", "gold", centre + out * 0.005, axes * [0.69 * RADIUS, 0.014, 0.69 * RADIUS])
    ring = Ball("medal_ring", "gold", centre - down * 1.08 * RADIUS, axes * [0.02, 0.01, 0.02])
    left, right = (_ribbon(*_path(wearer.body, wearer.head, (pose.medal_lift, side * swing))) for side in (1, -1))
    return [disc, boss, ring, left, right.mirrored()]
