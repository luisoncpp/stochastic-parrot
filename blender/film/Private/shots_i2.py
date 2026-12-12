"""Bridge, "Throws his published papers all across the floor": the lens is on the floor, and a paperclip comes to it."""

from mathutils import Vector

from . import armful, holding, kit, lair, props
from .clock import lin, mix, path, pulse, seg
from .people import SIDES, Person
from .registry import shot
from .tempo_bridge import FLOOR_, SCREAMING, THROWS

SPOT = Vector((0.0, 4.2, 0.0))
OUT = armful.GONE
LANDS = OUT + 0.42                                 # the clip reaches the floor
SLIDE = (Vector((0.05, 3.25, 0.0035)), Vector((0.31, 2.11, 0.0035)))


def heave(t):
    """Where the pile is from its own place: it dips, then goes up and away."""
    return Vector(path(t, ((THROWS - 0.06, (0, 0.0, 0.0)), (THROWS + 0.03, (0, 0.05, -0.14)), (OUT, (0, -0.1, 0.16)), (OUT + 0.2, (0, -0.24, 0.5)))))


def arms(person, t):
    gone, fall = seg(t, OUT, OUT + 0.14), seg(t, OUT + 0.3, OUT + 1.0)
    middle = armful.HANDS + heave(min(t, OUT + 0.05))
    for side, sign in enumerate(SIDES):
        under = middle + Vector((sign * 0.06, 0.02, -0.02))
        wide = middle + Vector((sign * 0.42, 0.0, -0.22))
        rest = person.place() @ Vector((sign * 0.26, -0.14, 0.82))
        spot = under.lerp(wide, gone).lerp(rest, fall)
        way = Vector((-sign * 0.45 * (1 - gone) + sign * 0.5 * gone * (1 - fall), -1 + 0.6 * fall, 0.05 + 0.6 * gone * (1 - fall) - 0.9 * fall))
        palm = Vector((0, 0, 1)).lerp(Vector((-sign, 0, 0.0)), fall)
        person.bring(side, spot, holding.PALM, way=way, palm=palm, pole=(sign * 0.8, 0.5, -0.8), hand="flat" if t < OUT else "relaxed")


class Clip:
    def __init__(self):
        self.thing = props.paperclip(0.055)
        self.thing.name = "thrown_clip"

    def show(self, t):
        """It leaves with the papers, drops, and slides to the lens, which it reaches on "floor"."""
        up, slide = lin(t, OUT, LANDS), 1 - (1 - lin(t, LANDS, FLOOR_)) ** 2
        start, (a, b) = armful.HANDS + heave(OUT), SLIDE
        spot = start.lerp(a, up) if up < 1 else a.lerp(b, slide)
        if up < 1:
            spot.z += 1.0 * 4 * up * (1 - up) * 0.4
        self.thing.hide_render = t < OUT
        self.thing.location, self.thing.rotation_euler = spot, (6 * (1 - up), 0, 9.0 * slide + 2)
        return spot


@shot("I2", THROWS, SCREAMING)
def i2(s):
    set_, person = lair.Lair(s), Person("chief")
    papers, clip = armful.Armful(), Clip()
    kit.lamp("AREA", ((-2.6, 2.0, 2.6), (0, 4.1, 1.4)), (95, "#FFE9C4", 0.9))
    kit.lamp("AREA", ((2.4, 3.4, 3.2), (0, 4.1, 1.6)), (60, "#7F8CFF", 0.6))
    s.camera.data.clip_start = 0.01

    def show(t):
        set_.open_door(t)
        set_.eyes()
        throw = seg(t, THROWS, OUT + 0.1) * (1 - seg(t, OUT + 0.35, OUT + 0.9))
        person.put(SPOT, 0.0, lean=0.05 + 0.12 * throw + 0.06 * seg(t, 165.6, 166.5))
        person.look(0, 0.02 - 0.12 * throw + 0.06 * seg(t, 165.2, 166.0)).mood(-1.0, -0.6).speak(0.0).glance(0, -0.2)
        arms(person, t)
        papers.show(t, heave(min(t, OUT)))
        spot = clip.show(t)
        x = seg(t, LANDS - 0.1, FLOOR_)
        s.cam((mix(0.62, 0.36, x), mix(2.75, 1.92, x), mix(0.05, 0.045, x)), (mix(0.34, 0.22, x), 4.1, mix(1.1, 0.4, x)), mix(17, 18, x),
              focus=mix((0.0, 4.0, 1.2), (spot.x, spot.y, spot.z), seg(t, LANDS + 0.5, FLOOR_)), fstop=mix(8.0, 6.0, x), shake=0.006 * pulse(t, FLOOR_, 10), t=t)
    show.blur = [(THROWS, SCREAMING, 12)]
    return show
