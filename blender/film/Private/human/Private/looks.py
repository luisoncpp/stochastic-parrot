"""Who they are: colours, height, girth, hair."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Look:
    skin: str
    hair: str
    jacket: str
    tie: str
    trousers: str = "#4A4B52"
    waistcoat: str = ""
    height: float = 1.0
    broad: float = 1.0      # of the torso
    belly: float = 0.0      # metres the waist bulges forward
    style: str = "short"    # of the hair: short, swept, curly, bun, fringe, bald
    glasses: str = "square"
    beard: bool = False
    moustache: bool = False
    cap: bool = False


PANEL = (
    Look("#D9A47C", "#4A2E1C", "#E4D8C2", "#8A3B3B", height=1.0, style="short"),
    Look("#C08A64", "#241E1A", "#DCD0BA", "#3B5A8A", height=0.97, style="swept"),
    Look("#E6BC98", "#A79D90", "#E8DECB", "#4B6B4B", height=1.03, style="short", beard=True),
    Look("#9C6440", "#5A3218", "#DED2BC", "#6B4B7A", height=0.96, style="bun"),
    Look("#DCAE8C", "#BDB2A4", "#E2D7C4", "#8A6B2B", height=1.04, style="curly", belly=0.04, broad=1.06),
    Look("#7E5238", "#211A16", "#DCD0BC", "#2B6B6B", height=0.99, style="fringe"),
)
CHIEF = Look("#E2B594", "#CFC6B8", "#6E4B30", "#5A2B2B", waistcoat="#5C3F28", height=1.06, broad=1.14, belly=0.09,
             style="bald", glasses="round", moustache=True)
GENERAL = Look("#CFA07A", "#4A4438", "#4A5238", "#2B2B22", height=1.03, style="short", cap=True)
MASTER = Look("#D6A582", "#B9B2A6", "#2C2A33", "#6B2430", height=1.01, style="swept", beard=True)   # G1's grandmaster


def find(look):
    """look: an index of the panel, "chief", "general" or "master"."""
    return {"chief": CHIEF, "general": GENERAL, "master": MASTER}.get(look) or PANEL[look % len(PANEL)]
