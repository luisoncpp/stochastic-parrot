"""Verse 1, 20.59-27.45: the experts who can't see it, and the one who does an impression of him."""

import math

from mathutils import Euler, Matrix, Vector

from . import casting, finish, holding, human, kit, lights, people, pictures, room
from .build import Build
from .clock import FPS, lin, mix, pulse, seg, talk
from .registry import shot

ROW = (279.0, 272.6, 265.6)                       # where the three sit, the nearest first
OFF, WIPE, ON = (21.02, 21.5), (21.6, 22.35), (22.42, 22.82)  # the glasses leave his nose, are wiped, go back
LENS = Vector((0.0, human.lens_spot(1)[1], human.lens_spot(1)[2]))
RIM = Vector((0.113, LENS.y + 0.002, LENS.z - 0.012))       # where his left hand takes them
CLOTH = (0.0, -0.118, -0.052)                     # of the hand that holds it, the cloth's underside


def _cloth():
    """A handkerchief bunched under the fingers of a right hand."""
    rows = []
    for j in range(13):
        v = j / 12 - 0.5
        rows.append([])
        for i in range(13):
            u = i / 12 - 0.5
            rows[-1].append((0.13 * u, CLOTH[1] + 0.12 * v, CLOTH[2] + 0.004 + 0.075 * (u * u + 0.6 * v * v) + 0.005 * math.sin(19 * u + 7 * v) * math.sin(15 * v)))
    return Build().sheet(rows, (finish.cloth("#D9E2EA", 380.0), True)).obj("cloth")


def _away(t):
    """How far the glasses are from the nose, 0 to 1."""
    return seg(t, *OFF) * (1 - seg(t, *ON))


def _glasses(person, t):
    """Moves the loose glasses between the nose and his chest. Returns their place in the body's space."""
    neck, away = person.neck, _away(t)
    worn = Matrix.Translation(neck.location) @ neck.rotation_euler.to_matrix().to_4x4()
    turn = Euler((-0.62, 0, -0.5)).to_matrix().to_4x4()
    held = Matrix.Translation(Vector((-0.02, -0.37, 1.395)) - turn @ LENS) @ turn
    spot = worn.to_translation().lerp(held.to_translation(), away) + Vector((0, -0.07, 0.015)) * math.sin(math.pi * away)
    place = Matrix.Translation(spot) @ worn.to_quaternion().slerp(held.to_quaternion(), away).to_matrix().to_4x4()
    person.glasses.parent, person.glasses.rotation_mode = person.root, "QUATERNION"
    person.glasses.location, person.glasses.rotation_quaternion = place.to_translation(), place.to_quaternion()
    person.eyes.hide_render = away > 0.03
    return place


def _hold_glasses(person, t, place):
    """His left hand comes up from the desk, takes the rim, and goes back when they are on."""
    near = seg(t, 20.64, OFF[0] - 0.03) * (1 - seg(t, ON[1] + 0.05, ON[1] + 0.5))
    world, turn = person.place() @ place, (person.place() @ place).to_3x3().normalized()
    _, rest, way = people.rest(person.style, "sit")[1]
    low = person.place().to_3x3().normalized()
    spot = (person.place() @ (rest + way * 0.1)).lerp(world @ RIM, near)
    ahead = (low @ way).lerp(turn @ Vector((-0.42, 0.34, 0.84)), near)
    palm = Vector((0, 0, -1)).lerp(turn @ Vector((-0.75, 0.55, -0.35)), near)
    out = low @ Vector((0.1, -0.12, 0.0)) * math.sin(math.pi * near)
    person.bring(1, spot + out, holding.PINCH, way=ahead, palm=palm, pole=low @ Vector((0.8, 0.1, -0.8)), hand="pinch" if near > 0.2 else "relaxed")


def _wipe(person, t, place):
    """His right hand rubs the cloth over one lens, then the other."""
    near = seg(t, WIPE[0] - 0.4, WIPE[0]) * (1 - seg(t, WIPE[1], WIPE[1] + 0.4))
    world, low = person.place() @ place, person.place().to_3x3().normalized()
    turn = world.to_3x3().normalized()
    _, rest, way = people.rest(person.style, "sit")[-1]
    lens = mix(-0.066, 0.056, seg(t, 21.9, 22.06))
    spin = (t - WIPE[0]) * 2 * math.pi * 3.2
    rub = Vector((lens + 0.017 * math.cos(spin), LENS.y - 0.0035, LENS.z + 0.014 * math.sin(spin)))
    table = person.place() @ (rest + Vector((0, 0, -0.004))) + low @ way * 0.14 * person.style.height
    table.z = DESK + 0.004
    spot = table.lerp(world @ rub, near) + (turn @ Vector((0, -0.05, 0.0))) * math.sin(math.pi * near)
    ahead = (low @ way).lerp(turn @ Vector((0.8, 0.1, 0.45)), near)
    palm = Vector((0, 0, -1)).lerp(turn @ Vector((0.1, 1.0, 0.0)), near)
    person.bring(0, spot, CLOTH, way=ahead, palm=palm, pole=low @ Vector((-0.8, 0.1, -0.8)), hand="relaxed")


DESK = 0.45 + 0.8  # height of the front row's top


def _mirror():
    """Lens glass that reflects what the slate shows. Returns (material, its Picture)."""
    glass, graph = finish.new("#F4EEE0", "lens", rough=0.16)
    (wide, tall), (x, _, z) = lights.SLIDER["size"], human.lens_spot(-1)
    part = pictures.sequence(graph, ("light", "slider"), (((x - wide / 2, z - tall / 2), (wide, tall), (0, 2)), lights.spans()["slider"][1] - lights.spans()["slider"][0]))
    part.colour.node.extension = "EXTEND"
    graph.tree.links.new(part.colour, graph.shader.inputs["Base Color"])
    return glass, part


def _trio():
    """The three experts, the nearest first. Two of them have glasses that come off."""
    made = [people.Person(look, "sit", loose=True) for look in (1, 2, 5)]
    for person, angle, aside in zip(made, ROW, (0.0, -0.22, -0.1)):
        spot = room.row_spot(0, angle)
        person.put(spot, room.facing(spot) + aside)
    cloth = _cloth()
    cloth.parent = made[1].hands[0]
    return made


def _clean(person, t):
    """He takes his glasses off, wipes them, puts them back, and squints harder."""
    lost, harder = _away(t), seg(t, ON[1], ON[1] + 0.25)
    person.look(-0.3, 0.3 * lost + 0.05 - 0.12 * harder, 0.05 * lost).glance(0.1, 0.0).mood(-0.9 * max(lost, harder), -0.55)
    person.neck.location.y = -0.006 - 0.05 * harder
    person.eyes.scale.z, person.eyes.location.z = 1 - 0.45 * harder, LENS.z * 0.45 * harder
    place = _glasses(person, t)
    _hold_glasses(person, t, place)
    _wipe(person, t, place)


@shot("B3", 20.59, 24.02)
def b3(s):
    room.hall(s, "day", written=("scribble",))
    near, middle, far = _trio()
    glass, reflection = _mirror()
    near.glasses.data = human.glasses(near.style, glass)
    casting.audience(range(4), [(0, a) for a in (*ROW, 286.4, 256.8)])
    others = [casting.seated(0, a, look) for a, look in ((286.4, 0), (256.8, 4))]
    face = [Vector(p.root.location) + Vector((0, 0, 1.66 * p.style.height)) for p in (near, middle, far)]
    kit.lamp("AREA", (face[1] + Vector((1.2, 3.0, 1.4)), face[1]), (70, "#FFE0B8", 1.0))
    eye = face[0] + Vector((0.4, 0.6, 0.03))
    look = eye + Matrix.Rotation(math.radians(181.0 + 28.2), 3, "Z") @ Vector((1, 0, -0.06))
    ahead = (look - eye).normalized()
    closeness = [1 / (spot - eye).dot(ahead) for spot in (face[1], face[0] + Vector((0.06, 0.14, 0.0)))]

    def show(t):
        reflection.show(t * FPS - lights.spans()["slider"][0])
        near.look(0.02, 0.0).glance(0.0, -0.3).mood(-0.25, -0.5)
        far.look(-0.25 + 0.1 * math.sin(t * 1.9), 0.02, 0.05).glance(0.1, 0).mood(0.1, -0.6)
        _clean(middle, t)
        for person in (near, far, *others):
            casting.rest_hands(person)
        s.cam(eye, look, 44, focus=eye + ahead / mix(*closeness, seg(t, 23.0, 23.3)), fstop=2.2)
    return show


SNAP = 26.54
MIME = 272.0


def _gap(t):
    """How far the hand's beak is open, 0 to 24: it chatters, gapes, and snaps shut."""
    chatter = 2.6 * abs(math.sin((t - 25.5) * 10.5)) * seg(t, 25.45, 25.6) * (1 - seg(t, 26.2, 26.3))
    return round(4.8 * (chatter + 5 * seg(t, 26.22, 26.4) * (1 - lin(t, SNAP - 0.06, SNAP))))


def _beak(person, t):
    """His left hand comes up from the desk and becomes a beak, seen from the side, pointing to his right."""
    place, up = person.place(), seg(t, 25.0, 25.45)
    turn = place.to_3x3().normalized()
    _, wrist, way = people.rest(person.style, "sit")[1]
    spot = Vector((0.215, -0.47, 1.535 + 0.012 * math.sin((t - 25.5) * 10.5) * seg(t, 25.45, 25.7) * (1 - seg(t, 26.3, 26.4))))
    spot += Vector((0.0, -0.01, 0.0)) * pulse(t, SNAP, 9)
    local = wrist.lerp(spot, up) + Vector((0.05, -0.04, 0)) * math.sin(math.pi * up)
    ahead = way.lerp(Vector((-1.0, -0.2, 0.0188 * _gap(t) - 0.06)), up)
    shape = f"beak{_gap(t)}" if up > 0.35 else "relaxed"
    person.reach(1, place @ local, way=turn @ ahead, palm=(0, 0, -1), pole=turn @ Vector((0.6, 0.2, -0.8)), hand=shape)


def _show_book(person, book, t):
    """His right hand holds the book up to us, then stands it on the desk and keeps hold of it."""
    place, down = person.place(), seg(t, 25.15, 25.6)
    turn = place.to_3x3().normalized()
    up = place @ Vector((-0.235, -0.45, 1.49 + 0.01 * math.sin(t * 5)))
    rest = place @ Vector((-0.25, -0.55, 0.0))
    rest.z = DESK + holding.COVER[1] / 2 + 0.0005
    book.put(up.lerp(rest, down), turn @ Vector((1, -0.14 + 0.1 * down, -0.05 * (1 - down))), turn @ Vector((0.05 * (1 - down), 0.0, 1)))
    holding.grasp(book, 0, ((0.002 - holding.COVER[0] / 2, -0.045), (0.95, 0.3)), front=False, hand="clutch", thick=0.026,
                  pole=turn @ Vector((-0.8, 0.3, -0.7)))


@shot("B4", 24.02, 27.45)
def b4(s):
    room.hall(s, "day", written=("scribble",))
    mime = casting.seated(0, MIME, 3)
    mime.root.location = Vector(mime.root.location) + mime.place().to_3x3() @ Vector((0, -0.06, 0))
    crew = [casting.seated(0, a, i) for i, a in ((0, 256.5), (2, 264.5), (5, 279.5), (4, 287.5))]
    crew += [casting.seated(1, a, i) for i, a in ((4, 261.5), (0, 268.0), (5, 274.5), (1, 281.0))]
    casting.audience(range(1, 6), [(0, MIME), *((1, a) for a in (261.5, 268.0, 274.5, 281.0))])
    book = holding.Thing(holding.book(), mime)
    place = mime.place()
    kit.lamp("AREA", (place @ Vector((0.5, -2.4, 2.6)), place @ Vector((0, -0.2, 1.5))), (60, "#FFE0B8", 1.0))

    def show(t):
        _show_book(mime, book, t)
        _beak(mime, t)
        done = seg(t, SNAP, SNAP + 0.2)
        mime.look(0.12 * seg(t, 25.1, 25.5) - 0.1 * done, 0.03 - 0.03 * done).glance(mix(-0.3, mix(0.75, 0.0, done), seg(t, 25.0, 25.3)), -0.15 * (1 - done))
        mime.speak(0.75 * talk(t) * (1 - seg(t, 26.2, 26.3))).mood(0.5, 0.2 + 0.7 * done)
        for i, person in enumerate(crew):
            amount = seg(t, SNAP + 0.03 * (i % 3), SNAP + 0.14 + 0.03 * (i % 3))
            casting.laugh(person, t + 0.05 * i, amount)
            if amount < 0.1:
                person.look(0.06 * math.sin(i * 2.4 + t * 0.6), 0.02).glance(0.25 * (1 if person.root.location.x < place.translation.x else -1), 0).mood(0.2, 0.35)
        near = seg(t, 26.75, 27.4)
        eye, target = place @ Vector((-0.02 + 0.06 * near, -0.87, 1.585 - 0.02 * near)), place @ Vector((-0.02 + 0.09 * near, 0.0, 1.585 - 0.06 * near))
        s.cam(eye, target, 24, shake=0.012 * pulse(t, SNAP, 9), t=t, focus=tuple(place @ Vector((0, -0.45, 1.5))), fstop=5.6)
    show.blur = [(24.95, 25.65, 12), (SNAP - 0.09, SNAP, 24)]
    return show
