"""His seal, sized for his claw, and the wax it leaves. Built round the point the claw's tips close on; its face looks down."""

import math

from ... import kit
from ...build import Build
from . import crest

NECK, FACE = 0.046, 0.03            # metres from the claw's tips down to the face, and the face's radius
STEM = 0.0055
WAX = 0.004                         # how thick the pressed wax is
LEAN = math.radians(30)             # the mark in the wax is turned to face the last camera, which is off to the side: it looked sheared
ROUND = 0.0282                      # the raised rim's radius
SIDES = [2 * math.pi * k / 72 for k in range(72)]


def _ring(shape, height, material):
    """The raised rim round the mark."""
    return shape.tube([(ROUND * math.cos(a), ROUND * math.sin(a), height) for a in (*SIDES, 2 * math.pi)], 0.0008, material, sides=8)


def _turned(profile):
    """Rings round z. profile: (radius, z)."""
    return [[(r * math.cos(a), r * math.sin(a), z) for a in SIDES] for r, z in profile]


def seal():
    """Seen from below, with its -Y side up, the mark is upright and mirrored, as a stamp is."""
    brass, wood, shape = kit.mat("#B8862F", rough=0.3, metal=1.0), kit.mat("#3A1B10", rough=0.3), Build()
    ground = kit.mat("#140B04", rough=0.7, metal=0.5)
    shape.grid(_turned([(FACE - 0.001, -NECK), (FACE, -NECK + 0.001), (FACE, -NECK + 0.007), (0.016, -NECK + 0.013),
                        (0.009, -NECK + 0.026), (STEM, -NECK + 0.034)]), (brass, True))
    shape.poly([((FACE - 0.001) * math.cos(a), (FACE - 0.001) * math.sin(a), -NECK) for a in reversed(SIDES)], ground)
    shape.rod(((0, 0, -NECK + 0.033), (0, 0, 0.018)), STEM, wood).ball((0, 0, 0.02), (0.011, 0.011, 0.012), wood)
    mark = kit.mat("#E0B050", rough=0.38, metal=1.0)
    return crest.add(_ring(shape, -NECK, brass), -NECK, (math.pi, -1, mark, ground)).obj("seal")


def shade():
    """What the lens sees when the face is on it: nothing. It lies just under the face, and is shown only then."""
    black = kit.mat("#000000", rough=1.0, key="seal_shade")
    shader = kit.shader_of(black)
    shader.inputs["Specular IOR Level"].default_value = 0.0
    return Build().disc((0, 0, -NECK - 0.0012), FACE, black).obj("seal_shade")


def wax(at):
    """The mark: a puddle of wax with his crest pressed in it, wax on a dark recessed field, upright from the last camera's side."""
    red, shape = kit.mat("#8E1420", rough=0.22), Build()

    def ring(share, z):
        rim = [share * (0.0375 + 0.0022 * math.sin(3 * a + 1) + 0.0015 * math.sin(7 * a)) for a in SIDES]
        return [(r * math.cos(a), r * math.sin(a), z) for r, a in zip(rim, SIDES)]
    shape.grid([ring(*p) for p in ((1.0, 0.0), (1.02, 0.002), (0.98, WAX + 0.001), (0.93, WAX + 0.001), (0.9, WAX - 0.001))], (red, True))
    field, mark = kit.mat("#1A0204", rough=1.0, key="wax_field"), kit.mat("#A01A22", rough=0.45, key="wax_mark")
    kit.shader_of(field).inputs["Specular IOR Level"].default_value = 0.0  # or the window's light washes it violet
    kit.shader_of(mark).inputs["Specular IOR Level"].default_value = 0.2
    shape.poly(ring(0.9, WAX - 0.001), field)
    return crest.add(_ring(shape, WAX - 0.001, field), WAX - 0.001, (LEAN, 1, mark, field)).obj("wax", at)
