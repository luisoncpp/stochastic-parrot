"""The experts in the hall's rows: seated, all of them, and posed by numbers (`sitter`). What they do is a function of where they sit."""

import math
import random
from dataclasses import replace

import bpy

from ... import human, kit, pictures, room
from ...build import Build
from .sitter import Sitter, face

SPACING, SPREAD = 0.98, 74                         # metres between sitters; degrees each side of the middle
COATS = ("#2A2E44", "#3A2C34", "#24343A", "#5A4C3C", "#2C2838", "#4A4F53")
HAIR = ("#2B1C14", "#6A4A30", "#8C8478", "#15120F", "#C9BDA8", "#4A2A1A")
KINDS = 12
FORM = (0.21, 0.27)
UPRIGHT = 0.12                                     # nobody sits like a plank


GLASSES = ("none", "square", "none", "round", "none", "square", "round", "none", "square", "none", "round", "none")   # half of them bare-faced


def look_of(k):
    look = replace(human.find(k), glasses=GLASSES[k])
    return replace(look, jacket=COATS[k]) if k < 6 else replace(look, jacket=COATS[(k + 2) % 6], hair=HAIR[k - 6])


def seats(rows, free=()):
    """(row, degrees, look) of everyone. free: (row, degrees) kept for somebody else."""
    for row in rows:
        dice = random.Random(40 + row)
        step = math.degrees(SPACING / abs(room.row_spot(row, 270)[1]))
        count, before = int(2 * SPREAD / step), None
        for k in range(count):
            degrees = 270 + (k - (count - 1) / 2) * step + dice.uniform(-0.08, 0.08) * step
            kind = dice.choice([n for n in range(KINDS) if before is None or n % 6 != before % 6])
            before = kind
            if not any(r == row and abs(a - degrees) < 0.75 * step for r, a in free):
                yield row, degrees, kind


def _form():
    wide, tall = FORM
    return Build().poly([(x * wide / 2, y * tall / 2, 0.0009) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], pictures.printed("form", FORM)).mesh("crowd_form")


class _Expert:
    """One of them: a body that changes mesh, and a head that turns."""

    def __init__(self, seat, sitter, form):
        self.row, self.degrees, _ = seat
        spot, self._sitter = room.row_spot(self.row, self.degrees), sitter
        self._seed = 7.3 * self.row + 1.9 * self.degrees
        look = sitter.look
        self.body = kit.add(sitter.mesh(0, 0), (spot[0], spot[1], spot[2] - human.DROP["sit"] * look.height))
        self.body.name, self.body.rotation_euler, self.body.scale = "crowd_body", (0, 0, room.facing(spot)), [look.height] * 3
        self.head = kit.add(face(look))
        self.head.name, self.head.parent, self.head.rotation_mode = "crowd_head", self.body, "ZXY"
        x, y, z = room.desk_spot(self.row, self.degrees, 0.3)
        self.form = kit.add(form, (x, y, z))
        self.form.rotation_euler = (0, 0, room.facing(spot) + math.pi + 0.15 * math.sin(self._seed))

    def act(self, levels, t):
        """levels: (hands, bow, look), 0 to 1."""
        up, bow, look = levels
        lean = min(UPRIGHT * (1 + 0.5 * math.sin(self._seed)) * (1 - up) + bow * (1 - UPRIGHT), 1.0)
        self.body.data = self._sitter.mesh(lean, up)
        place, pitch = self._sitter.head(lean)
        calm, s = (1 - look) * (1 - bow), self._seed
        self.head.location = place
        turn = 0.22 * math.sin(0.9 * t + s) * calm
        self.head.rotation_euler = (pitch - 0.1 * look * (1 - bow) + 0.05 * math.sin(1.3 * t + 2 * s) * calm, 0.04 * math.sin(s) * (1 - bow), turn)


class Crowd:
    def __init__(self, rows, free=()):
        """rows: which ones are full. free: (row, degrees) kept for somebody else."""
        for litter in [o for o in bpy.data.objects if o.name.startswith("desk_litter")]:
            bpy.data.objects.remove(litter)
        sitters, form = [Sitter(look_of(k)) for k in range(KINDS)], _form()
        self.experts = [_Expert(seat, sitters[seat[2]], form) for seat in seats(rows, free)]
        self.act()

    def clear(self, row, degrees):
        """Takes away whoever sits nearest to a place, so that a shot can put its own person there. Returns where they sat."""
        gone = min((e for e in self.experts if e.row == row), key=lambda e: abs(e.degrees - degrees))
        self.experts.remove(gone)
        for thing in (gone.head, gone.body, gone.form):
            bpy.data.objects.remove(thing)
        return gone.degrees

    def act(self, **what):
        """hands, bow, look: each a function (row, degrees) -> 0..1. t: for the heads that look about; look 1 keeps them on the throne."""
        t = what.get("t", 0.0)
        acts = [what.get(name) for name in ("hands", "bow", "look")]
        for expert in self.experts:
            expert.act([act(expert.row, expert.degrees) if act else 0.0 for act in acts], t)
