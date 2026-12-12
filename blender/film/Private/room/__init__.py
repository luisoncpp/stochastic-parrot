"""The amphitheatre. Public interface: hall() in its lighting states, and where people sit in it.

The floor's centre is the origin, the board is at y = 5, the rows climb toward -Y.
"""

from .. import finish, kit
from ..build import Build
from .Private import decor, seating, shell, slate

__all__ = ["Chalked", "HALL", "ROWS", "bowl", "desk_spot", "facing", "hall", "litter", "row_spot"]

Chalked = slate.Chalked
ROWS = seating.ROWS
bowl, desk_spot, facing, litter, row_spot = seating.bowl, seating.desk_spot, seating.facing, seating.litter, seating.row_spot

# state: air, its strength, window colour, sky glow, lamp glow, sun (watts, colour), key (watts, colour), wood, wall
HALL = {
    "day": ("#EFE4D0", 0.42, "#FFE9C8", 2.6, 1.6, (6.0, "#FFD8A4"), (1500, "#FFEFD8"), "#94714C", "#B8A284"),
    "late": ("#CCC4C6", 0.41, "#DDD6DC", 1.9, 1.0, (3.2, "#EBD0C2"), (1400, "#E8DCE4"), "#8D6645", "#978678"),
    "cool": ("#A8ACC4", 0.4, "#BCCBF0", 1.3, 0.6, (1.2, "#C4CCF4"), (1300, "#D0D4FF"), "#86603F", "#76686A"),
    "dusk": ("#4A5090", 0.5, "#6A78D0", 1.2, 0.2, (0.5, "#8A96E8"), (1500, "#A8B0F4"), "#5C4034", "#4A4458"),
    "throne": ("#3A3468", 0.85, "#3F4C9A", 0.8, 0.0, (0.0, "#A0A6EC"), (1100, "#A0A6EC"), "#6A4A3A", "#4A3A54"),
    "blaze": ("#5A4636", 0.5, "#3A3050", 0.3, 0.0, (0.0, "#FFC27A"), (400, "#FFC27A"), "#6A4426", "#2A2030"),
}


def hall(s, state="day", written=False):
    """Builds the room. written: the board carries the proof, a tuple of layers on top of it, or a Chalked picture. Returns (bowl, slate)."""
    air, strength, outside, sky, globes, sun, key, wood, wall = HALL[state]
    s.air(air, strength)
    Build().disc((0, 0, 0), 18.2, finish.planks(wood)).obj("floor")
    rows = bowl(wood)
    shell.build((wall, wood, outside), (sky, globes))
    board = slate.Slate(written)
    decor.add()
    litter()
    if sun[0]:
        kit.lamp("SUN", ((-14, 22, 15), (0, 0, 0)), (*sun, 1.5))
    kit.lamp("AREA", ((-7, -2.0, 11.5), (0.5, 3.0, 1.5)), (key[0], key[1], 4.0))
    kit.lamp("AREA", ((9, -6, 11), (0, 0, 1)), (key[0] * 0.5, "#B8C4FF", 6.0))
    kit.lamp("AREA", ((4, 3.0, 10), (0, -10, 3)), (key[0] * 0.8, key[1], 5.0))
    return rows, board
