"""L2's performance, for him and for the screen: the screen plays l2_act.pose(t + BEAT), so it can't help being one beat early."""

from .clock import mix, seg, spring
from .tempo5 import L2, MACHINE, NEXT, beat, count

BEAT = beat(393) - beat(392)
TURNS = NEXT + BEAT                       # when he turns the chalk; the screen does on NEXT
LOOKS = MACHINE + BEAT                    # when he looks at the lens; the screen does on MACHINE
CHALK = (-0.15, 1.75)                     # the claw's turn before and after
SITS = 1.0


def turned(t):
    """How far the chalk has gone over, 0 to 1: wound back, over, past, and still."""
    back = -0.08 * seg(t, TURNS - 0.22, TURNS - 0.03) * (1 - seg(t, TURNS - 0.03, TURNS + 0.05))
    return back + min(spring(t, TURNS - 0.03, 13.0), 1.12)


def pose(t):
    """His pose's fields."""
    over, looks = turned(t), min(spring(t, LOOKS - 0.06, 10.0), 1.08)
    down = 1 - seg(t, TURNS + 0.1, TURNS + 0.45)
    return {"base": "king", "wear": ("crown", "chalk"), "sit": SITS, "raise_foot": 1.0, "reach": (-0.02, 0.12, 0.02),
            "grip": mix(1.0, 0.86, 4 * max(over, 0) * max(1 - over, 0)), "foot_turn": CHALK[0], "foot_roll": mix(0.0, CHALK[1] - CHALK[0], over), "foot_tip": 0.0,     # the chalk turns about the shank: the ankle stays put
            "head_yaw": mix(mix(0.3, 0.05, 1 - down), -0.55, looks), "head_pitch": mix(mix(0.06, 0.24, down), 0.02, looks),
            "head_tilt": 0.1 * down * (1 - looks) + 0.14 * looks, "eye": mix(0.55, 0.72, looks), "crest": mix(0.5, 1.0, looks), "breath": 0.5}


def number(t):
    """Which of the screen's pictures plays at song time t. Picture k is him at l2_act.time(k)."""
    return round((t - L2) * 24)


def time(k):
    """The song time of his performance that picture k shows."""
    return L2 + k / 24 + BEAT


PICTURES = round((227.0 - L2) * 24)
assert PICTURES <= 100 and count(L2) > 0
