"""The members: thirty different people in dark suits. Each look is one mesh with its own gesture, shared by everyone who wears it."""

import math
import random
from dataclasses import replace

from mathutils import Vector

from ... import human, kit, people, room

KINDS, SPACING = 30, 1.0   # how many people are drawn; metres between sitters
SKIN = ("#E6BC98", "#D9A47C", "#C08A64", "#9C6440", "#7E5238", "#5B3824", "#EBC9AC")
HAIR = ("#17130F", "#2B1B12", "#4A2E1C", "#7A4A22", "#B08A4E", "#8C857C", "#CFC8BC", "#6E2C18")
JACKET = ("#1E2638", "#2A2A30", "#3A2E28", "#26342E", "#4A4F58", "#43232A", "#5C5348", "#1A1A1E", "#31445C", "#6B5A45")
TIE = ("#8A1F2A", "#1F4F8A", "#2E6B45", "#C08A22", "#5A2B7A", "#1B6F74", "#B5542A", "#7A7F88")
STYLES = ("short", "swept", "curly", "bun", "fringe", "bald")
# how the two arms are: (wrist, fingers' way) of the right one, mirrored for the left. None rests on the desk
GESTURES = {
    "rest": (None, None),
    "chin": (None, ((0.07, -0.235, 1.42), (-0.3, 0.45, 0.85))),
    "point": (None, ((0.3, -0.5, 1.36), (0.25, -1.0, 0.1))),
    "hail": (None, ((0.3, -0.2, 1.74), (0.05, -0.15, 1.0))),
    "open": (((0.36, -0.36, 1.2), (0.6, -0.8, 0.15)), ((0.36, -0.36, 1.2), (0.6, -0.8, 0.15))),
    "shut": (((0.06, -0.31, 1.235), (-1.0, -0.2, 0.0)), ((0.04, -0.27, 1.2), (-1.0, -0.2, 0.0))),
    "ear": (None, ((0.21, -0.16, 1.5), (-0.4, 0.1, 0.9))),
}
OFTEN = ("rest", "rest", "chin", "rest", "shut", "point", "rest", "open", "ear", "rest", "hail", "chin")


def _look(k, dice):
    """Distinct jackets: the meshes are cached by skin, jacket and hair style."""
    hue = JACKET[k % len(JACKET)]
    jacket = "#" + "".join("%02X" % min(max(int(hue[i:i + 2], 16) + (k // len(JACKET)) * 5 + dice.randint(0, 4), 0), 255) for i in (1, 3, 5))
    return replace(human.LOOKS[k % len(human.LOOKS)], skin=SKIN[k % len(SKIN)], hair=dice.choice(HAIR), jacket=jacket, tie=TIE[(3 * k) % len(TIE)],
                   style=STYLES[k % len(STYLES)], beard=k % 5 == 2, moustache=k % 7 == 4, broad=dice.uniform(0.92, 1.14), belly=dice.choice((0.0, 0.0, 0.03, 0.06)),
                   height=dice.uniform(0.93, 1.05), glasses=dice.choice(("square", "round")))


def _arms(look, name):
    pose = people.rest(look, "sit")
    for side, arm in zip((-1, 1), GESTURES[name]):
        if arm is None:
            continue
        (x, y, z), way = arm
        elbow, wrist = human.solve(human.shoulder(look, side), Vector((side * x, y, z)), Vector((side * 0.6, 0.2, -0.9)))
        pose[side] = (elbow, wrist, Vector((side * way[0], *way[1:])).normalized())
    return pose


def _pose(body, look, spot):
    """One member: linked copies of a look's body and head. spot: (x, y, floor, yaw)."""
    x, y, z, yaw = spot
    root = kit.add(body, (x, y, z - human.DROP["sit"] * look.height))
    root.rotation_mode, root.rotation_euler, root.scale = "ZXY", (0, 0, yaw), [look.height] * 3
    head = kit.add(human.head(look), (0, -0.006, human.NECK))
    head.name, head.parent, head.rotation_mode = "crowd_head", root, "ZXY"
    for mesh, at in ((human.pupils(), (0, 0, 0)), (human.lips(look), human.mouth_spot()), *((human.brow(look, s), human.brow_spot(s)) for s in (-1, 1))):
        kit.add(mesh, at).parent = head
    return root, head


def _spots(dice):
    """Places in the tiers, turned to climb toward +Y: (x, y, floor, yaw)."""
    for row in range(room.ROWS):
        step = math.degrees(SPACING / abs(room.row_spot(row, 270)[1]))
        for k in range(int(148 / step)):
            x, y, z = room.row_spot(row, 196 + (k + 0.5 * (row % 2) + dice.uniform(-0.12, 0.12)) * step)
            if dice.random() > 0.05:
                yield -x, -y, z, room.facing((x, y)) + math.pi + dice.uniform(-0.16, 0.16)


def seat():
    """Fills the tiers. Returns (root, head) pairs."""
    dice = random.Random(17)
    looks = [(_look(k, dice), OFTEN[(5 * k + k // 12) % len(OFTEN)]) for k in range(KINDS)]
    bodies = [human.statue(look, "sit", _arms(look, name)) for look, name in looks]
    made, last = [], -1
    for spot in _spots(dice):
        last = dice.choice([k for k in range(KINDS) if k != last])
        made.append(_pose(bodies[last], looks[last][0], spot))
    return made
