"""What v1's J1-J2 still take from v1's bridge. It goes with them."""

from . import kit, people, props, sets

CAGE_R, CAGE_H = 1.5, 3.6


def pit(s, state="throne", dust=True):
    """The professor's end of the revolve: cage at the centre of the floor, rows rising round. Returns (cage, chief)."""
    sets.hall(s, state)
    kit.lamp("SPOT", ((0, -1.5, 11), (0, 0, 0.8)), (5200, "#FFD08A", 30))
    kit.lamp("AREA", ((-2.5, -4, 3.5), (0, 0, 1.2)), (160, "#FFD8B0", 1.5))
    kit.lamp("AREA", ((4, 2, 4), (0, 0, 1)), (300, "#7F86FF", 2))
    cage, _ = props.cage(CAGE_R, CAGE_H, 16)
    return cage, people.Person("chief")
