"""Chorus 1, 64.71-71.47: the experts in the square, copying each other; then on their knees, and one of them ticks a box."""

import math

from mathutils import Vector

from . import city, holding, kit, landing, people
from .clock import land, lin, mix, pulse, seg, talk
from .registry import shot
from .tempo import GROUND, HUSH, KNEES, STEP, chorus, cut

FLOOR = landing.SQUARE
CREW = ((0, -2.75, 7.5), (3, -1.75, 8.1), (1, -0.65, 7.6), (4, 0.5, 8.0), (2, 1.6, 7.5), (5, 2.7, 8.0))  # look, x, y
LAST_LAMP = Vector((0.4, 17.2, FLOOR + 3.6))
PASS = (66.2, 67.75)                 # his shadow crosses them
LOOK_UP = (67.0, 67.22)


def light_square(s):
    """The square at the foot of the dark tower, the city out. Its lamp posts are all that is left. Returns their lamps."""
    city.City(s, ground=landing.GROUND).show(0.0, dark=1.7)
    before = set(s.scene.objects)
    landing.Outside().show(dark=1.0)
    s.air("#1B2048", 0.22)
    posts = [o for o in set(s.scene.objects) - before if o.type == "LIGHT"]
    for post in posts:
        post.data.energy = 260
    return posts


def _chatter(t):
    """How far all their hand-beaks are open, 0 to 24: twice a beat, together."""
    open_ = abs(math.sin(math.pi * (t - chorus(16)) / STEP * 1.0))
    quiet = seg(t, LOOK_UP[0] - 0.1, LOOK_UP[0])
    return round(24 * min(open_ * 0.8, 1) * (1 - quiet))


def _mime(person, t):
    """His left hand is a beak that talks. The right arm hangs."""
    place, up = person.place(), seg(t, 64.6, 64.95)
    turn = place.to_3x3().normalized()
    gap = _chatter(t)
    spot = Vector((0.25, -0.2, 1.0)).lerp(Vector((0.41, -0.35, 1.4)), up)
    way = Vector((0.0, -0.5, -0.9)).lerp(Vector((-1.0, -0.2, 0.0188 * gap - 0.06)), up)
    person.reach(1, place @ spot, way=turn @ way, palm=(0, 0, -1), pole=turn @ Vector((0.8, 0.3, -0.7)), hand=f"beak{gap}" if up > 0.35 else "relaxed")
    person.arm(0, 0.12)


@shot("D3", cut("D3"), cut("D4"))
def d3(s):
    posts = light_square(s)
    crew = [people.Person(look).put((x, y, FLOOR), math.pi + 0.05 * x) for look, x, y in CREW]
    for post in posts:
        post.data.energy = 60
    key = kit.lamp("SPOT", (LAST_LAMP, (0, 5, FLOOR + 1.8)), (15000, "#FFCE94", 70))
    key.data.shadow_soft_size = 0.02
    kit.lamp("AREA", ((-7, 4.5, FLOOR + 4), (0, 7.5, FLOOR + 1.4)), (110, "#6E8CFF", 2))
    kit.lamp("AREA", ((7, 4.5, FLOOR + 4), (0, 7.5, FLOOR + 1.4)), (100, "#FF6A9E", 2))

    def show(t):
        up = seg(t, *LOOK_UP)
        for k, person in enumerate(crew):
            person.look(mix(0.12 * math.sin(math.pi * (t - chorus(16)) / STEP), 0.1 * (k - 2.5) / 2.5, up), mix(0.03, -0.38, up))
            person.glance(0.0, mix(-0.1, 0.7, up)).mood(mix(0.1, 0.7, up), mix(-0.3, 0.0, up)).speak((1 - up) * (0.25 + 0.6 * talk(t, 0)))
            _mime(person, t)
        share = lin(t, *PASS)
        flap = 0.16 * (0.5 + 0.5 * math.sin(14 * (t - PASS[0])))
        s.bird(t, base="upright", yaw=0.0, at=LAST_LAMP + Vector((mix(1.75, -1.75, share), -1.5, -0.65 + 0.12 * math.sin(math.pi * share))), fold=flap, lean=0.25, crest=0.9, tail_lift=0.2,
               roll=mix(0.22, -0.22, share))
        x = mix(1.9, -1.5, seg(t, cut("D3") - 0.4, cut("D4") + 0.4))
        s.cam((x, 11.0, FLOOR + 0.7), (x * 0.66, 6.0, FLOOR + 1.72), 24, focus=(x * 0.7, 7.7, FLOOR + 1.5), fstop=4.0)
    return show


# D4: they kneel in a ring. The near one has his back to us and his form before him; three face us from the far side
EYE, AHEAD = Vector((0.0, 12.0, FLOOR + 1.12)), Vector((0.0, -1.0, 0.0))
ASIDE = Vector((-1.0, 0.0, 0.0))                        # the picture's right
NEAR = (-0.43, 10.28)
FAR = ((1, 0.98, 7.3), (4, 0.36, 7.05), (2, -0.26, 7.4), (5, -0.95, 7.1))
TICK = (HUSH[0] + 0.02, HUSH[1] - 0.05)


def _sunk(t):
    """How far they still are above their knees, as a share of it."""
    return 1 - land(t, KNEES - 0.04, 0.2) if t > KNEES - 0.04 else 1.0


def legs(person, t):
    """Standing legs until they drop, kneeling ones from then on: the upper body is the same. Returns how high above its knees it still is."""
    person.body.data = people.human.body(person.style, "kneel" if t > KNEES - 0.04 else "stand")
    return people.human.DROP["kneel"] * person.style.height * _sunk(t)


def _nib(t, form):
    x, y, z = holding.form_box(1)
    pieces, at = form.mark
    share = seg(t, *TICK)
    near = seg(t, HUSH[0] - 0.35, HUSH[0] - 0.05)
    for k, piece in enumerate(pieces):
        piece.hide_render = share * len(pieces) < k + 0.6
    spot = at(share)
    return form.spot(x + spot.x + 0.045 * (1 - near), y + spot.y - 0.03 * (1 - near), z + 0.001 + 0.03 * (1 - near))


class Ticker:
    """The one with the form."""

    def __init__(self):
        self.person = people.Person(0, "kneel")
        self.form, self._pen = holding.Thing(holding.clipboard(), self.person), holding.Pen(self.person, 0)
        self.form.mark = holding.tick(1.0)
        for piece in self.form.mark[0]:
            piece.parent, piece.location = self.form.thing, holding.form_box(1)

    def show(self, t):
        person, form = self.person, self.form
        high = legs(person, t)
        person.put((*NEAR, FLOOR + high), 0.12)
        person.look(0.1 + 0.12 * seg(t, GROUND, GROUND + 0.4), 0.08 + 0.2 * seg(t, GROUND, 70.4))
        form.put(Vector((-0.165, 9.93, FLOOR + 1.0 + high)), ASIDE, AHEAD * 0.5 + Vector((0, 0, 0.86)))
        holding.grasp(form, 1, ((-0.117, -0.05), (0.75, 0.66)), thick=0.009, pole=-ASIDE * 0.6 - Vector((0, 0, 1)))
        self._pen.write(_nib(t, form), way=AHEAD * 0.75 - ASIDE * 0.5 + Vector((0, 0, 0.1)), palm=Vector((0, 0, -0.9)) - ASIDE * 0.35 + AHEAD * 0.2,
                        pole=ASIDE * 0.7 - Vector((0, 0, 1)))


def _rest(person, high):
    """Both hands on the thighs of someone who kneels. high: 1 while he still stands, with his arms down."""
    place = person.place()
    turn = place.to_3x3().normalized()
    for side, (_, wrist, way) in enumerate(people.rest(person.style, "kneel").values()):
        wrist = wrist.lerp(Vector((people.SIDES[side] * 0.27, -0.05, 0.83)), min(max(high, 0), 1))
        way = Vector(way).lerp(Vector((0, -0.15, -1.0)), min(max(high, 0), 1))
        person.reach(side, place @ wrist, way=turn @ way, palm=(0, 0, -1), pole=turn @ Vector((people.SIDES[side] * 0.8, 0.4, -0.7)), hand="relaxed")


@shot("D4", cut("D4"), cut("D5"))
def d4(s):
    light_square(s)
    ticker = Ticker()
    far = [people.Person(look, "kneel") for look, *_ in FAR]
    kit.lamp("AREA", ((2.6, 11.4, FLOOR + 3.0), (0, 8.6, FLOOR + 1.0)), (230, "#FFC890", 0.9))
    kit.lamp("AREA", ((-3.2, 5.6, FLOOR + 2.4), (0, 7.4, FLOOR + 1.1)), (130, "#6E8CFF", 1.2))
    kit.lamp("AREA", ((3.4, 5.4, FLOOR + 2.2), (0, 7.4, FLOOR + 1.1)), (90, "#FF6A9E", 1.2))

    def show(t):
        ticker.show(t)
        hush = seg(t, GROUND + 0.9, HUSH[0] - 0.02)
        for k, ((_, x, y), person) in enumerate(zip(FAR, far)):
            person.put((x, y, FLOOR + legs(person, t)), math.pi + 0.18 * x)
            _rest(person, _sunk(t))
            jolt = pulse(t, KNEES + 0.16, 8)
            sway = (1 - hush) * 0.06 * math.sin(2.1 * t + 2 * k)
            person.look(sway + 0.1 * (1 - hush) * math.sin(t * 5 + k), 0.04 + 0.12 * jolt).glance(0.2 * sway, 0.15).mood(0.35, 0.15)
            person.speak((1 - hush) * max(talk(t, k) - 0.1, 0) * 0.8)
        nearer = seg(t, 70.75, HUSH[0] - 0.1)
        s.cam(EYE, EYE + AHEAD * 4 + Vector((0, 0, -0.12)), 85, focus=(0, mix(7.2, 9.95, nearer ** 0.35), FLOOR + 1.1), fstop=mix(5.6, 6.3, nearer), shake=0.006 * pulse(t, KNEES + 0.16, 10), t=t)
    return show
