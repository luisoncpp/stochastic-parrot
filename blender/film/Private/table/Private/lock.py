"""A chest shut by a rusted letter lock. It springs, falls off its staple onto the table, and the lid comes up."""

import math

from mathutils import Matrix, Vector

from ... import finish, kit
from ...build import Build
from ...clock import lin, seg, spring

SIZE, SEAM = (0.36, 0.24, 0.21), 0.15            # of the chest; how high the lid begins
BODY, LEG, RISE = (0.1, 0.036, 0.074), 0.027, 0.026  # of the lock; half the shackle's width; how far it springs
STAPLE = 0.165                                   # height of the staple
WHEELS, WHEEL = 4, (0.0175, 0.019)               # how many, radius and pitch
FREE, FALL = 0.12, 0.13                          # seconds from the click until it slips off; that it falls


def _rust():
    material, graph = finish.new("#7A4B2E", "rust", rough=0.8, metal=0.55)
    if graph:
        spot = graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"]
        blotch = graph.math("ADD", graph.math("MULTIPLY", graph.noise(spot, 60.0, 5.0), 0.8), graph.math("MULTIPLY", graph.noise(spot, 300.0, 3.0), 0.3))
        node = graph.tree.nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"
        graph.feed(node.inputs[0], graph.math("MULTIPLY", graph.math("SUBTRACT", blotch, 0.32), 3.0))
        node.inputs[6].default_value, node.inputs[7].default_value = (*kit.rgb("#3A3230"), 1), (*kit.rgb("#A65A2A"), 1)
        graph.tree.links.new(node.outputs[2], graph.shader.inputs["Base Color"])
        bump = graph.node("ShaderNodeBump", Strength=0.6, Distance=0.002, Height=blotch)
        graph.tree.links.new(bump.outputs[0], graph.shader.inputs["Normal"])
    return material


class Chest:
    def __init__(self, spot, turn=0.0):
        """spot: on the table, under its middle. Its lock is on the side that faces -Y, turned by `turn` radians."""
        self._root, deep = kit.add(None, spot), SIZE[1]
        self._root.rotation_euler = (0, 0, turn)
        self._place = Matrix.Translation(spot) @ Matrix.Rotation(turn, 4, "Z")
        oak, iron = finish.wood("#6B3F20"), kit.mat("#3B3531", metal=0.9, rough=0.5)
        self._box(oak, iron)
        self._lid = self._cover(oak, iron)
        ring = [(0, -deep / 2 - 0.006 + 0.016 * math.cos(a), STAPLE + 0.016 * math.sin(a)) for a in (math.pi * 2 * k / 32 for k in range(33))]
        self._join(Build().tube(ring, 0.0042, iron).obj("chest_staple"))
        self._hung = Vector((0, -deep / 2 - 0.019, STAPLE - 0.0885))
        self._lock = self._join(kit.add(None, self._hung))
        self._parts()

    def _join(self, thing):
        thing.parent = self._root
        return thing

    def _box(self, oak, iron):
        (wide, deep, _), shape, thick = SIZE, Build(), 0.014
        shape.box((0, 0, thick / 2), (wide, deep, thick), oak)
        for y in (-1, 1):
            shape.box((0, y * (deep - thick) / 2, SEAM / 2), (wide, thick, SEAM), oak)
        for x in (-1, 1):
            shape.box((x * (wide - thick) / 2, 0, SEAM / 2), (thick, deep, SEAM), oak)
            for y in (-1, 1):
                shape.box((x * (wide / 2 - 0.012), y * deep / 2, SEAM / 2), (0.03, 0.005, SEAM), iron)
        shape.box((0, -deep / 2, 0.11), (0.06, 0.005, 0.07), iron).box((0, 0, thick + 0.002), (wide - 0.04, deep - 0.04, 0.004), kit.mat("#4A1F2E", rough=0.9))
        self._join(shape.obj("chest_box"))

    def _cover(self, oak, iron):
        """The lid. It turns about its back edge."""
        (wide, deep, tall), shape = SIZE, Build()
        rows = []
        for k in range(17):
            a = math.pi * k / 16
            rows.append([(x, -deep / 2 + deep / 2 * math.cos(a), (tall - SEAM) * math.sin(a)) for x in (-wide / 2, wide / 2)])
        shape.sheet(rows, (oak, True))
        for x in (-wide / 2, wide / 2):
            shape.poly([(x, y, z) for (_, y, z) in (row[0] for row in rows)], oak)
        shape.poly([(wide / 2, -deep, 0.0), (-wide / 2, -deep, 0.0), (-wide / 2, 0, 0.0), (wide / 2, 0, 0.0)], kit.mat("#2A170C", rough=0.9))
        for x in (-wide / 2 + 0.03, wide / 2 - 0.03):
            band = [(x, y * 1.01 + 0.0012, z * 1.02 + 0.001) for (_, y, z) in (row[0] for row in rows)]
            shape.tube(band, 0.005, iron, sides=8)
        for x in (-0.017, 0.017):  # the hasp, over the staple, open where the staple comes through
            shape.box((x, -deep - 0.0045, -0.004), (0.012, 0.004, 0.066), iron)
        for z in (0.026, -0.034):
            shape.box((0, -deep - 0.0045, z), (0.046, 0.004, 0.014), iron)
        return self._join(shape.obj("chest_lid", (0, deep / 2, SEAM)))

    def _parts(self):
        rust, steel, (wide, deep, tall) = _rust(), kit.mat("#8A8078", metal=1.0, rough=0.42), BODY
        shape = Build().box((0, 0, 0), (wide - 0.008, deep, tall), rust).box((0, 0, 0), (wide, deep - 0.008, tall - 0.004), rust)
        shape.box((0, -deep / 2 + 0.002, 0), (wide - 0.014, 0.008, 0.05), kit.mat("#2A211C", metal=0.8, rough=0.6))
        body = shape.obj("lock_body")
        top = [(LEG * math.cos(a), 0, tall / 2 + 0.024 + LEG * math.sin(a)) for a in (math.pi * k / 16 for k in range(17))]
        path = [(LEG, 0, -tall / 2 + 0.012), *top, (-LEG, 0, tall / 2 - 0.016)]
        self._shackle = Build().tube([(x - LEG, y, z) for x, y, z in path], 0.0066, steel, round=True).obj("lock_shackle")
        self._wheels, (radius, pitch) = [], WHEEL
        for k in range(WHEELS):
            wheel, x = Build(), (k - (WHEELS - 1) / 2) * pitch
            rows = []
            for side, r in ((-0.5, 0.8), (-0.42, 1.0), (0.42, 1.0), (0.5, 0.8)):
                rows.append([(side * pitch * 0.92, radius * r * (1 + 0.05 * math.cos(12 * a)) * math.cos(a), radius * r * (1 + 0.05 * math.cos(12 * a)) * math.sin(a))
                             for a in (2 * math.pi * i / 72 for i in range(72))])
            wheel.shut(rows, (kit.mat("#B58A3C", metal=1.0, rough=0.45), True))
            for i in range(12):
                a = 2 * math.pi * (i + 0.5) / 12
                wheel.box((0, radius * 1.0 * math.cos(a), radius * 1.0 * math.sin(a)), (pitch * 0.3, 0.003, 0.003), kit.mat("#2A1C10", rough=0.8))
            thing = wheel.obj("lock_wheel", (x, -deep / 2 + 0.002, 0))
            self._wheels.append(thing)
        for part in (body, self._shackle, *self._wheels):
            part.parent = self._lock

    def wheel(self):
        """The front of the last wheel, and which way is out of it."""
        x = (WHEELS - 1) / 2 * WHEEL[1]
        return self._place @ (self._hung + Vector((x, -BODY[1] / 2 - WHEEL[0] + 0.002, 0))), self._place.to_3x3() @ Vector((0, -1, 0))

    def show(self, t, click):
        """click: when the last wheel comes round. Before it a claw turns the wheel for a moment."""
        self._wheels[-1].rotation_euler = (-1.0 * (1 - seg(t, click - 0.2, click)), 0, 0)
        out = spring(t, click, 30.0)
        self._shackle.location = (LEG, 0, RISE * out)
        self._shackle.rotation_euler = (0, 0, 0.75 * seg(t, click + 0.03, click + FREE))
        slip, fall = seg(t, click + FREE - 0.05, click + FREE + 0.03), lin(t, click + FREE, click + FREE + FALL)
        bounce = 0.014 * abs(math.sin(math.pi * lin(t, click + FREE + FALL, click + FREE + FALL + 0.16) * 1.0))
        lying = Vector((0.012, -SIZE[1] / 2 - 0.08, BODY[1] / 2 + 0.0005))
        spot = (self._hung - Vector((0, 0, RISE * min(out, 1.1)))).lerp(lying, 0.0)
        spot.x += (lying.x - self._hung.x) * fall
        spot.y += (lying.y - self._hung.y) * (0.45 * slip + 0.55 * fall)
        spot.z += (lying.z - spot.z) * fall * fall + bounce
        self._lock.location = spot
        self._lock.rotation_euler = (-math.pi / 2 * fall ** 1.4, 0, 0.35 * fall)
        self._lid.rotation_euler = (-0.42 * spring(t, click + FREE + 0.1, 12.0), 0, 0)
