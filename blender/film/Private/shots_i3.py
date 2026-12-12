"""Bridge, "Screaming, 'Just an echo! Just a random guess!'": we go into his glasses, where somebody is copying him."""

import math

from mathutils import Vector

from . import armful, finish, human, lair, pictures
from .clock import lin, mix, path, seg
from .people import Person
from .registry import shot
from .tempo_bridge import GUESS, JUST, SCREAMING, YOU, beat

BEAT = beat(261) - beat(260)
SPOT = Vector((0.06, 0.95, lair.FLOOR))
# how wide his mouth is, syllable by syllable
SHOUT = ((SCREAMING, (0.3,)), (166.8, (1.2,)), (167.06, (0.5,)), (167.17, (0.15,)), (167.3, (1.0,)), (167.4, (0.5,)), (167.56, (1.15,)), (167.76, (0.1,)), (167.93, (1.1,)),
         (168.2, (0.7,)), (168.36, (0.12,)), (168.48, (1.0,)), (168.62, (0.5,)), (168.8, (1.2,)), (169.0, (0.5,)), (169.2, (0.1,)), (169.4, (1.3,)), (169.9, (1.0,)), (170.1, (0.4,)))
WORD = (167.40, 168.26)                    # "echo", from its first vowel to the end of its second
JABS = (JUST + 0.08, 168.48, GUESS + 0.06)
SIDE = 1                                   # the lens we go into
DARK = "#0B0D16"


def mouth(t):
    return max(path(t, SHOUT)[0], 0.0)


def beak(t):
    """How far the reflected beak is open, 0 to 1: the word he has just shouted, one beat later, and nothing else."""
    late = t - BEAT
    edge = seg(late, WORD[0], WORD[0] + 0.07) * (1 - seg(late, WORD[1] - 0.06, WORD[1] + 0.06))
    return edge * min(mouth(late) / 1.1, 1.0)


def glass():
    """Dark lenses that mirror the throne. Returns (material, their Pictures)."""
    material, graph = finish.new(DARK, "lens_echo", rough=0.08)
    wide, parts = 0.112, []
    for side in (-1, 1):
        x, _, z = human.lens_spot(side)
        parts.append(pictures.sequence(graph, ("echo",), (((x - wide / 2, z - wide / 2), (wide, wide), (~0, 2)), 7)))
    both = graph.tree.nodes.new("ShaderNodeVectorMath")
    for socket, part in zip(both.inputs, parts):
        graph.tree.links.new(part.colour, socket)
    graph.tree.links.new(both.outputs[0], graph.shader.inputs["Emission Color"])
    graph.shader.inputs["Emission Strength"].default_value = 0.75
    return material, parts


def chief(person, t):
    shout = mouth(t)
    jab = sum(seg(t, when - 0.1, when) * (1 - seg(t, when + 0.05, when + 0.3)) for when in JABS)
    person.put(SPOT, 0.02 * math.sin(t * 3), lean=0.16 + 0.03 * jab)
    person.look(0.02 * math.sin(t * 5.3), 0.06 - 0.06 * shout + 0.05 * jab, 0.03 * math.sin(t * 2.1)).mood(-1.0, -0.5).speak(shout)
    base = person.place() @ Vector((-0.2, -0.36, 1.2))
    person.reach(0, base + Vector((0.03, -0.1, 0.02)) * jab, way=(0.25, -1.0, -0.15 + 0.2 * jab), palm=(0.3, 0, -1), pole=(-0.8, 0.3, -0.6), hand="point")
    person.arm(1, 0.5, 0.1)


@shot("I3", SCREAMING, YOU)
def i3(s):
    set_, person = lair.Lair(s), Person("chief", loose=True)
    lair.fill(set_)
    papers = armful.Armful()
    material, parts = glass()
    person.glasses.data, person.eyes.scale = human.glasses(person.style, material), (0, 0, 0)
    s.camera.data.clip_start = 0.01

    def show(t):
        set_.open_door(t)
        set_.eyes()
        papers.show(t)
        chief(person, t)
        for part in parts:
            part.show(round(7 * beak(t)))
        x = seg(t, SCREAMING + 0.1, 168.35)
        far = 0.62 * (0.17 / 0.62) ** x * mix(1, 0.86, lin(t, 168.35, YOU))
        size = person.style.height
        local = Vector((0, -0.006, human.NECK)) + person.neck.rotation_euler.to_matrix() @ Vector(human.lens_spot(SIDE))
        eye_ = person.place() @ local
        face = person.place() @ Vector((0, -0.12, human.NECK + 0.13 * size))
        aim = face.lerp(eye_, x ** 0.8)
        way = Vector((0.05, -1.0, mix(-0.42, -0.1, x))).normalized()
        s.cam(aim + way * far, aim, mix(24, 34, x), focus=aim if x < 0.6 else eye_, fstop=mix(5.6, 8.0, x), shake=0.004 * mouth(t) * (1 - 0.8 * x), t=t)
    show.blur = [(SCREAMING, 168.35, 8)]
    return show
