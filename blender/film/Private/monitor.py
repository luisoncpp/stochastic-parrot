"""F8's monitor: a small old set on a post bolted to the rostrum. Its picture is three tiny pundits, a lit diorama with depth behind the glass."""

import math

import bpy
from mathutils import Vector

from . import finish, kit, panel, people
from .build import Build

WIDE, HIGH, DEEP = 0.27, 0.15, 0.14   # the screen's opening and the box behind it
CHIN, RIM = 0.078, 0.016              # under the screen, with the pundits' legs behind it; round it
TINY = 0.098                          # a pundit, against a person
PLACES = ((-0.082, 2, 0.22), (0.0, 3, 0.0), (0.082, 4, -0.22))   # where, who, and the turn to each other
JACKETS = ("#232B45", "#A3262E", "#C9962C")                      # dark, red, mustard: they must differ when they are a few pixels tall


def _case(shape):
    """Walls of the box. Its front faces -Y in its own space, its foot is the origin."""
    plastic, top = kit.mat("#2B2C33", rough=0.45), CHIN + HIGH
    for side in (-1, 1):
        shape.box((side * (WIDE / 2 + RIM / 2), DEEP / 2, (top + RIM) / 2), (RIM, DEEP, top + RIM), plastic)
    shape.box((0, DEEP / 2, top + RIM / 2), (WIDE, DEEP, RIM), plastic)
    shape.box((0, 0.006, CHIN / 2), (WIDE, 0.012, CHIN), plastic)
    shape.box((0, DEEP / 2, 0.004), (WIDE, DEEP, 0.008), plastic)
    shape.box((0, DEEP + 0.006, top / 2), (WIDE + 2 * RIM, 0.012, top), plastic)
    for k in range(7):
        shape.box((-0.1 + 0.012 * k, -0.001, 0.03), (0.005, 0.004, 0.028), kit.mat("#121217", rough=0.6))
    shape.box((0.1, -0.001, 0.03), (0.011, 0.006, 0.011), kit.mat("#FF3B30", glow=3))


def _studio(shape):
    """What the screen shows behind the pundits, and the long desk they sit at."""
    shape.box((0, DEEP - 0.004, CHIN + HIGH / 2), (WIDE, 0.004, HIGH), kit.mat("#3D6FC4", glow=0.9))
    for k in range(5):
        shape.box((-0.11 + 0.055 * k, DEEP - 0.008, CHIN + 0.085), (0.022, 0.003, 0.02 + 0.016 * (k % 3)), kit.mat("#86B4F2", glow=1.1))
    shape.box((0, 0.042, CHIN - 0.002), (WIDE, 0.046, 0.005), kit.mat("#E9EEF8", rough=0.4))
    shape.box((0, 0.019, CHIN + 0.001), (WIDE, 0.003, 0.03), kit.mat("#C9303C", glow=0.9))


def _words(text, size, at):
    data = bpy.data.curves.new("caption", "FONT")
    data.body, data.size, data.align_x, data.align_y = text, size, "CENTER", "CENTER"
    data.materials.append(kit.mat("#FFFFFF", glow=1.3))
    thing = kit.add(data, at)
    thing.name, thing.rotation_euler = "caption", (math.pi / 2, 0, 0)
    return thing


def _dress(person, code):
    """Gives one person a jacket of another colour, on copies of the meshes."""
    old, new = finish.cloth(person.style.jacket), finish.cloth(code)
    for thing in (person.body, *person.arms, *person.fores):
        thing.data = thing.data.copy()
        for k, material in enumerate(thing.data.materials):
            if material == old:
                thing.data.materials[k] = new


def _post(at, desk):
    """From the rostrum's top to the foot of the set, bolted down."""
    steel, (x, y, z) = kit.mat("#8D9098", rough=0.3, metal=0.9), at
    post = Build().box((x, y, desk + 0.005), (0.11, 0.11, 0.01), steel).rod(((x, y, desk + 0.008), (x, y, z)), 0.013, steel)
    post.box((x, y, z - 0.003), (0.12, 0.09, 0.006), steel)
    for a in (-0.04, 0.04):
        for b in (-0.04, 0.04):
            post.rod(((x + a, y + b, desk + 0.008), (x + a, y + b, desk + 0.016)), 0.007, steel)
    post.obj("monitor_post")


class Monitor:
    """at: the foot of the set, at the bottom of its front. facing: the yaw that turns its front, 0 is -Y."""

    def __init__(self, at, facing, desk):
        turn = kit.add(None, at)
        turn.name, turn.rotation_euler = "monitor_root", (0, 0, facing)
        case, studio = Build(), Build()
        _case(case)
        _studio(studio)
        glass = Build().box((0, 0.003, CHIN + HIGH / 2), (WIDE, 0.002, HIGH), kit.mat("#BFD4FF", alpha=0.07, rough=0.08))
        things = [case.obj("monitor_case"), studio.obj("monitor_studio"), glass.obj("monitor_glass")]
        things.append(_words("LIVE   BUT WHAT IS IT FOR?", 0.018, (0, 0.016, CHIN + 0.0105)))
        self.crew = [self._pundit(place, code) for place, code in zip(PLACES, JACKETS)]
        light = kit.lamp("AREA", ((0, 0.012, CHIN + HIGH - 0.006), (0, 0.09, CHIN + 0.05)), (0.16, "#FFF2E2", 0.12))
        for thing in (*things, *(p.root for p in self.crew), light):
            thing.parent = turn
        middle = turn.rotation_euler.to_matrix() @ Vector((0, DEEP / 2, 0)) + Vector(at)
        _post(tuple(middle), desk)

    def _pundit(self, place, code):
        x, look, yaw = place
        person = people.Person(look, "sit")
        _dress(person, code)
        person.root.name, person.root.scale = "pundit", [TINY] * 3
        person.root.location = (x, 0.088, CHIN - 0.78 * TINY - person.drop * TINY)
        person.root.rotation_euler = (0, 0, yaw)
        return person

    def show(self, beat):
        """beat: beats into the shot. The speaker beats the air, the other two turn to them and object (`panel`: who and when)."""
        for i, person in enumerate(self.crew):
            word, aim = panel.state(beat, i)
            arm, _ = panel.state(beat, i, lag=0.12)       # the hand follows the head
            brow, _ = panel.state(beat, i, lag=0.05)
            person.look(aim, 0.06 * math.sin(beat * 9 + i))
            person.speak(word * (0.5 + 0.5 * math.sin(beat * 8 + i)) + (1 - word) * 0.45 * abs(math.sin(beat * 5 + i * 2)))
            person.mood(0.7 - 1.3 * brow)
            jab = 0.35 * panel.jab(beat, i) * arm
            sway = 0.25 * math.sin(beat * 4 + i)
            person.arm(0, 1.0 + sway + arm * (0.35 - sway) + jab, 0.2)
            idle = 0.3 * max(math.sin(beat * 3 + i * 2), 0)
            person.arm(1, 1.05 + 0.2 * jab + (1 - arm) * idle, 0.2)
