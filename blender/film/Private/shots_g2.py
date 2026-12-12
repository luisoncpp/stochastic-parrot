"""Pre-chorus 2, "Stole your whole playbook and I broke your rules": up off the fallen king until the board is the city. Then everybody moves at once."""

import math

from mathutils import Vector

from . import chess, city, game, kit
from .clock import FPS, mix, path, pulse, seg
from .people import Person
from .registry import shot
from .shots_g1 import grandmaster, he
from .tempo3 import BROKE, KEEP, RULES, STOLE, beat, throb

CUT = beat(152)                                 # the board becomes the city, seen from right above
# the lens from the middle of the board's top face, in the table's metres, then where it looks as a heading and a pitch in degrees, and its
# focal length. One path through the cut
PATH = ((STOLE, (0.06, -0.285, 0.05, -22, -19, 45)), (121.35, (0.03, -0.13, 0.2, -6, -68, 32)), (CUT, (0.0, 0.02, 0.275, 0, -89.5, 28)),
        (122.45, (0.01, -0.13, 0.25, 0, -60, 27)), (BROKE + 0.05, (0.045, -0.25, 0.105, -10, -21, 26)), (KEEP, (0.05, -0.222, 0.052, -13, -8, 26)))
STEPS = (BROKE, beat(155), RULES)               # on each of these beats every dark tower slides, all at once
SLIDE = 0.26
CRISP = 0.25                                    # of the film's shutter a sliding tower is exposed for: at peak it jumps half a block a frame,
                                                # and the whole shutter smeared its windows away (the note at 2:03)
# every dark piece: where it stands when the game is over, and where it is after each of the three slides. Files and ranks from the board's middle
WAYS = {f"{file}7": tuple((k - 3.5, rank) for rank in (2.5, 0.5, -0.5, -1.5)) for k, file in enumerate("abcdefgh") if file != "c"}
WAYS |= {f"{file}8": tuple((k - 3.5, rank) for rank in (3.5, 1.5, 0.5, -0.5)) for k, file in enumerate("abcdefgh") if file not in "cd"}
WAYS |= {"c8": ((-1.5, 3.5), (-1.5, 1.5), (-0.5, 1.5), (-0.5, 0.5)), "d8": ((-1.5, -3.5), (-1.5, -3.5), (-1.5, -3.5), (-0.5, -3.5))}


def lens(t):
    """(eye, target, focal length) from the middle of the board's top."""
    *eye, heading, pitch, mm = path(t, PATH)
    a, b = math.radians(heading), math.radians(pitch)
    return Vector(eye), Vector(eye) + 0.25 * Vector((math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b))), mm


@shot("G2", STOLE, CUT)
def g2(s):
    chess.build_room(s)
    table, person, middle = chess.Table(), Person("master", "sit"), chess.spot("d4") + Vector((chess.CELL / 2, chess.CELL / 2, 0))

    def show(t):
        game.arrange(t, table.things)
        grandmaster(person, t)
        he(s, t)
        eye, target, mm = lens(t)
        near = middle + eye.lerp(target, max(0.155, eye.z * 1.02) / 0.25)
        s.cam(middle + eye, middle + target, mm, focus=near, fstop=8.0)
    show.blur = ((STOLE, CUT, 12),)
    return show


def place(name, t):
    """Where a dark tower is, in squares from the board's middle. Shutter samples are drawn CRISP times as far from their frame's middle."""
    middle = round(t * FPS) / FPS
    t = middle + CRISP * (t - middle)
    at = WAYS[name][0]
    for start, goal in zip(STEPS, WAYS[name][1:]):
        at = mix(at, goal, seg(t, start - 0.03, start - 0.03 + SLIDE))
    return at


@shot("G2B", CUT, KEEP)
def g2b(s):
    town, board = city.City(s, ground=0.0, seed=7), chess.Table()
    s.camera.data.clip_start = 0.5
    letters = {name: (thing.data, thing.data.name.split("_")[1] == "white") for name, (thing, _) in board.things.items()}
    for thing in list(s.scene.objects):
        if thing.name.startswith(("piece_", "table", "chessboard", "clock")):
            thing.hide_render = True
    men = city.Chessmen(chess.CELL, {name: found for name, found in letters.items() if name not in ("c1", "c5")})
    homes = {"d1": (-1.5, 0.5)}
    kit.lamp("SUN", ((-300, -500, 600), (0, 0, 0)), (0.5, "#AEB8FF", 3))

    def show(t):
        town.show(t, pulse=0.5 * throb(t))
        for name, (thing, white) in men.things.items():
            at = homes.get(name, ("abcdefgh".index(name[0]) - 3.5, int(name[1]) - 4.5)) if white else place(name, t)
            thing.location = men.spot(at)
            thing.rotation_euler = (0, 0, chess.facing(thing.data.name.split("_")[2][0], white))
        men.power(True, 1.0)  # the white side stays lit to the cut: put out in the last frames it read as the pieces losing their texture (the note at 2:03)
        men.power(False, 0.8 + 1.1 * sum(pulse(t, at, 5) for at in STEPS) + 0.5 * seg(t, RULES, KEEP))
        eye, target, mm = lens(t)
        s.cam(men.seen(eye), men.seen(target), mm, shake=2.0 * sum(pulse(t, at + SLIDE - 0.03, 12) for at in STEPS), t=t)
    show.blur = ((CUT, KEEP, 12),)
    return show
