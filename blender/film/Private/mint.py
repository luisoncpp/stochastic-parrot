"""F2's coin as a thing: struck faces, a parrot's head on one and a falling line on the other. Its axis is X."""

import math

import numpy as np

from . import coin, kit, relief
from .build import Build

SCALE, HALF, RIM = coin.RADIUS / 0.022, 0.0016, 0.022   # it is drawn 22 mm in radius


def _ring(radius, x):
    return [(x, radius * math.cos(a), radius * math.sin(a)) for a in (2 * math.pi * k / 72 for k in range(72))]


def _face(shape, side, metal):
    """A struck face: rim, sunk field, beads. side: -1 looks at the lens at the end."""
    rows = [(RIM, HALF - 0.0004), (RIM - 0.0004, HALF), (RIM - 0.0022, HALF), (RIM - 0.0027, HALF - 0.0007)]
    shape.grid([_ring(radius, side * x) for radius, x in rows], (metal, True))
    if side > 0:
        shape.poly(_ring(RIM - 0.0027, HALF - 0.0007), metal)
    for k in range(60):
        a = 2 * math.pi * k / 60
        shape.ball((side * (HALF - 0.0006), 0.0181 * math.cos(a), 0.0181 * math.sin(a)), (0.0004, 0.0006, 0.0006), metal, sides=8)


def _portrait(shape, metal):
    """The field of the face that ends up at the lens, with the portrait raised out of it in one skin."""
    reach, rows = RIM - 0.0027, []
    turns = 2 * np.pi * np.arange(320) / 320
    for r in np.linspace(reach, 1e-5, 130):
        y, z = -r * np.cos(turns), r * np.sin(turns)
        x = -HALF + 0.0007 - relief.height(-y * 1000, z * 1000) / 1000
        rows.append(np.column_stack([x, y, z]).tolist())
    shape.grid(rows, (metal, True))


def _proof(metal):
    """Like a proof coin: whatever stands over the field is bright, the field is dark."""
    tree, shader = metal.node_tree, kit.shader_of(metal)
    spot, axes = tree.nodes.new("ShaderNodeTexCoord"), tree.nodes.new("ShaderNodeSeparateXYZ")
    level, tint = tree.nodes.new("ShaderNodeMapRange"), tree.nodes.new("ShaderNodeMix")
    tint.data_type = "RGBA"
    tree.links.new(spot.outputs["Object"], axes.inputs[0])
    tree.links.new(axes.outputs["X"], level.inputs["Value"])
    level.inputs["From Min"].default_value, level.inputs["From Max"].default_value = -HALF + 0.00065, -HALF + 0.0003
    tree.links.new(level.outputs["Result"], tint.inputs["Factor"])
    colours = [socket for socket in tint.inputs if socket.type == "RGBA"]
    colours[0].default_value, colours[1].default_value = (*kit.rgb("#8A5A1C"), 1), (*kit.rgb("#F4CC72"), 1)
    tree.links.new(next(o for o in tint.outputs if o.type == "RGBA"), shader.inputs["Base Color"])
    return metal


def _tail(shape, metal):
    spots = [(-0.0125, 0.006), (-0.007, 0.0035), (-0.003, 0.0065), (0.002, -0.0015), (0.006, 0.001), (0.012, -0.0085)]
    shape.tube([(HALF - 0.0004, y, z) for y, z in spots], 0.0011, metal, round=True)


def mint():
    gold, half = kit.mat("#E2B04A", metal=1.0, rough=0.32), HALF - 0.0004
    shape = Build().grid([_ring(RIM, -half), _ring(RIM, half)], (gold, True))
    for side in (-1, 1):
        _face(shape, side, gold)
    _portrait(shape, _proof(kit.mat("#E2B04A", metal=1.0, rough=0.34, key="proof")))
    _tail(shape, gold)
    thing = shape.obj("coin")
    thing.scale = [SCALE] * 3
    return thing
