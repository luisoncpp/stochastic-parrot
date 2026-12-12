"""One person of the crowd, a whole body in one mesh, for each look, stance and height of the form."""

import math
from dataclasses import replace

import bpy
from mathutils import Matrix, Quaternion, Vector

from ... import human, kit, pictures
from ...build import Build
from .plan import FORM

COATS = ("#2A2E44", "#3A2C34", "#24343A", "#40352C", "#2C2838", "#33383A")
LIFTS = (0.0, 0.35, 0.7, 1.0)          # the heights a form is modelled at
THICK, EDGE = 0.01, 0.015              # of the board; how far it stands out round the form
GRIP = Vector((0.0, -0.067, -0.0238))   # where the board's edge is in a hand's own space: between the fingers, in front of it, and the thumb, behind
FAR_SHARE = 0.09                       # of the faces, for those far off


def look_of(k):
    return replace(human.find(k), jacket=COATS[k])


def board_at(lift):
    """(middle, rotation) of the form in the body's own space. Down, its back is to us; up, its face is to the sky and to us."""
    middle = Vector((0.0, -0.33, 1.1)).lerp(Vector((0.0, -0.26, 1.72)), lift) + Vector((0, -0.12, 0)) * 4 * lift * (1 - lift)
    return middle, Quaternion((1, 0, 0), math.radians(-68 + 106 * lift))


def grips(look, lift):
    """Both hands take the board by its sides, fingers on its back and the thumb on its face. {side: (elbow, wrist, the way the fingers go, what the palm faces)}."""
    middle, turn = board_at(lift)
    pose = {}
    for side in (-1, 1):
        edge = middle + turn @ Vector((side * (FORM[0] / 2 + EDGE - 0.004), 0.05 - 0.14 * lift, -0.001 - THICK / 2))
        way, palm = (turn @ Vector((-side, -0.3 + 0.1 * lift, 0.0))).normalized(), turn @ Vector((0, 0, 1))
        origin = edge - human.aim(way, palm) @ GRIP
        elbow, wrist = human.solve(human.shoulder(look, side), origin - way * 0.018, Vector((side * 1.0, 0.15, -0.7)))
        pose[side] = (elbow, wrist, way, palm)
    return pose


def _limbs(shape, look, lift):
    for side, (elbow, wrist, way, palm) in grips(look, lift).items():
        start = human.shoulder(look, side)
        pieces = ((start, human.hang(elbow - start), human.upper(look)), (elbow, human.hang(wrist - elbow), human.fore(look)),
                  (wrist + way * 0.018, human.aim(way, palm), human.hand(look, side, "board")))
        for spot, turn, mesh in pieces:
            shape.put((spot, turn), lambda s, m=mesh: s.copy(m))


def _whole(look, stance, lift):
    up, shape = Quaternion((1, 0, 0), -0.22), Build().copy(human.body(look, stance))
    _limbs(shape, look, lift)

    def head(inner):
        inner.copy(human.head(look)).copy(human.pupils())
        for mesh, spot in ((human.lips(look), human.mouth_spot()), *((human.brow(look, side), human.brow_spot(side)) for side in (-1, 1))):
            inner.put((spot, Quaternion()), lambda s, m=mesh: s.copy(m))
    shape.put(((0, -0.006, human.NECK), up), head)
    return shape


def _thin(mesh):
    thing = bpy.data.objects.new("thin", mesh)
    bpy.context.scene.collection.objects.link(thing)
    thing.modifiers.new("thin", "DECIMATE").ratio = FAR_SHARE
    made = bpy.data.meshes.new_from_object(thing.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(thing)
    return made


def person(k, stance, lift):
    """(near mesh, far mesh) of someone without the form. The floor under them is z = 0."""
    look = look_of(k)
    mesh = _whole(look, stance, lift).mesh(f"plaza_{k}_{stance}_{lift}")
    mesh.transform(Matrix.Scale(look.height, 4) @ Matrix.Translation((0, 0, -human.DROP[stance])))
    return mesh, _thin(mesh)


def form(k, stance, lift):
    """(the form's mesh, its place in those hands)."""
    (wide, tall), steel, shape = FORM, kit.mat("#A4A8B0", metal=1.0, rough=0.3), Build()
    shape.box((0, 0, -0.001 - THICK / 2), (wide + 2 * EDGE, tall + 2 * EDGE, THICK), kit.wood("#8A6238"))
    for k, (slip, code) in enumerate(((0.006, "#E6DCC6"), (0.003, "#F0E7D4"))):     # the sheets under the form: they stick out at the top
        shape.box((slip, -tall / 2 - 0.004 - 0.005 * k, -0.0004), (wide - 0.02, 0.05, 0.0006), kit.mat(code, rough=0.9))
    shape.poly([(x * wide / 2, y * tall / 2, 0.0) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], pictures.printed("ticked", FORM))
    shape.box((0, -tall / 2 + 0.005, 0.005), (0.17, 0.05, 0.01), steel)
    shape.tube([(-0.06, -tall / 2 - 0.024, 0.004), (0.06, -tall / 2 - 0.024, 0.004)], 0.012, steel, round=True)
    middle, turn = board_at(lift)
    place = Matrix.Scale(look_of(k).height, 4) @ Matrix.Translation(middle + Vector((0, 0, -human.DROP[stance]))) @ turn.to_matrix().to_4x4()
    return bpy.data.meshes.get("plaza_form") or shape.mesh("plaza_form"), place
