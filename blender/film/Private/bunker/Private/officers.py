"""Three generals who are three people: their looks, caps, and ribbons. Their eyes and brows are in faces.py."""

import math
from dataclasses import replace

from mathutils import Vector
from mathutils.bvhtree import BVHTree

from ... import finish, human, kit, people
from ...build import Build
from . import faces

UNIFORM = human.find("general")
# human's meshes are cached by skin, jacket and hair: each needs a combination of its own
LOOKS = (replace(UNIFORM, skin="#E3B494", hair="#D8D2C6", height=0.99, broad=1.2, belly=0.1, moustache=True, cap=False),
         replace(UNIFORM, skin="#C08A66", hair="#2A221C", height=1.07, broad=1.04, cap=False),
         replace(UNIFORM, skin="#8A5C40", hair="#B9B2A8", height=0.97, style="bun", glasses="round", cap=False))
CAPPED, GLASSES = (0, 1), (2,)
RIBBONS = ((("#B83A34", "#2F5FA0", "#D8B040"), ("#3E8A5A", "#E0DCD0", "#B83A34"), ("#2F5FA0", "#D8B040", "#7A3E8A")),
           (("#D8B040", "#B83A34", "#E0DCD0"), ("#2F5FA0", "#3E8A5A", "#D8B040")),
           (("#2F5FA0", "#E0DCD0", "#B83A34"),))


class Officer(people.Person):
    def __init__(self, who):
        """who: 0 the stout one, 1 the tall one at the switch, 2 the short one with the bun."""
        self.who = who
        super().__init__("general", loose=True)
        look = self.style = LOOKS[who]
        self.root.scale = [look.height] * 3
        self.body.data, self.neck.data = human.body(look, "stand"), human.bare_head(look)
        self.lips.data = human.lips(look)
        for side, brow, arm, fore in zip(people.SIDES, self.brows, self.arms, self.fores):
            brow.data, arm.data, fore.data = human.brow(look, side), human.upper(look), human.fore(look)
        self.glasses.data = human.glasses(look) if who in GLASSES else faces.eyes()
        self._part(faces.lids(who, look.skin).mesh("lids"), (0, 0, 0), self.neck)
        if who in CAPPED:
            self._part(_cap().mesh("cap"), (0, 0, 0), self.neck)
        self._part(self._ribbons(RIBBONS[who]).mesh("ribbons"))
        self.arm(0, 0.2).arm(1, 0.2)

    def mood(self, brow=0.0, smile=0.0):
        """As Person.mood(), from where this one's brows are at rest. The mouth, when shut, is firm."""
        super().mood(brow, smile)
        for side, thing in zip(people.SIDES, self.brows):
            thing.location, thing.rotation_euler = faces.brow(self.who, side, brow)
        self.lips.scale = (1.0, 1.0, 0.4)
        return self

    def speak(self, amount):
        """A wide, low mouth: a tall round one looks startled."""
        super().speak(amount)
        self.mouth.scale = (1.12, 1, max(0.14 + 0.62 * amount, 0.01))
        return self

    def _ribbons(self, rows):
        """Rows of ribbons that lie on the left breast, found by rays on the jacket."""
        mesh, shape = self.body.data, Build()
        tree = BVHTree.FromPolygons([v.co for v in mesh.vertices], [tuple(p.vertices) for p in mesh.polygons])

        def on(x, z):
            return tree.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))[0] + Vector((0, -0.004, 0))
        for j, row in enumerate(rows):
            for k, code in enumerate(row):
                x, z = self.style.broad * (0.104 + 0.026 * k), 1.275 - 0.017 * j
                corners = [on(x + a, z + b) for a, b in ((0, 0), (0.024, 0), (0.024, 0.014), (0, 0.014))]
                shape.poly(corners, kit.mat(code, rough=0.8))
        return shape


def _ring(radius, z):
    return [(radius * math.cos(a), -0.012 + 1.08 * radius * math.sin(a), z) for a in (2 * math.pi * k / 48 for k in range(48))]


def _cap():
    """A peaked cap. Its visor is a curved, dull sheet: a flat glossy one mirrored the lamp as white speckle."""
    felt, band, dull = finish.cloth("#3A4230"), kit.mat("#23271E", rough=0.8), kit.mat("#17170F", rough=0.9)
    kit.shader_of(dull).inputs["Specular IOR Level"].default_value = 0.0
    shape = Build().shut([_ring(0.155, 0.325), _ring(0.158, 0.37)], (band, True))
    shape.shut([_ring(r, z) for r, z in ((0.157, 0.369), (0.2, 0.405), (0.206, 0.42), (0.15, 0.441), (0.01, 0.443))], (felt, True))
    angles = [math.radians(-90 + 62 * k / 12) for k in range(-12, 13)]

    def edge(angle, out):
        """out: 0 at the band, 1 at the rim. It is longest in the middle."""
        reach = out * 0.085 * max(math.cos((angle + math.pi / 2) * 1.4), 0.0) ** 0.6
        return ((0.153 + reach) * math.cos(angle), -0.012 + (1.08 * 0.153 + reach) * math.sin(angle), 0.338 - 0.4 * reach)
    top = [[edge(a, j / 6) for a in angles] for j in range(7)]
    under = [[(x, y, z - 0.008) for x, y, z in row] for row in top]
    shape.sheet(top, (dull, True)).sheet(under, (dull, True)).sheet([top[-1], under[-1]], (dull, True))
    return shape.ball((0, -0.181, 0.349), (0.02, 0.007, 0.02), kit.mat("#C8A040", rough=0.5, metal=0.6), sides=16)
