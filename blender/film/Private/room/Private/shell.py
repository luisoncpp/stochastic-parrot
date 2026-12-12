"""Walls with real window openings, panelling, ceiling with beams and lamps, and the world outside."""

import math

from ... import finish, kit
from ...build import Build
from ...stage import polar

WALL = 5.15                                  # y of the board wall's face
OPENINGS = (-13.2, -8.6, 8.6, 13.2)          # x of its windows
SILL, HEAD, HALF = 1.9, 10.2, 1.2            # of an opening
TALL, REACH = 14.0, 18.0


def _board_wall(wall, trim):
    shape, thick = Build(), 0.45
    edges = [-REACH - 0.5, *(x + side * HALF for x in OPENINGS for side in (-1, 1)), REACH + 0.5]
    for a, b in zip(edges[::2], edges[1::2]):
        shape.box(((a + b) / 2, WALL + thick / 2, TALL / 2), (b - a, thick, TALL), wall)
    for x in OPENINGS:
        shape.box((x, WALL + thick / 2, SILL / 2), (2 * HALF, thick, SILL), wall)
        shape.box((x, WALL + thick / 2, (HEAD + TALL) / 2), (2 * HALF, thick, TALL - HEAD), wall)
        shape.box((x, WALL - 0.02, SILL - 0.04), (2 * HALF + 0.3, 0.2, 0.08), trim)
        for side in (-1, 1):
            shape.box((x + side * (HALF + 0.08), WALL - 0.02, (SILL + HEAD) / 2), (0.16, 0.08, HEAD - SILL), trim)
        shape.box((x, WALL - 0.02, HEAD + 0.1), (2 * HALF + 0.4, 0.1, 0.2), trim)
    return shape.obj("shell_front")


def _mullions(frame):
    shape = Build()
    for x in OPENINGS:
        for k in (-1.17, -0.4, 0.4, 1.17):
            shape.box((x + k, WALL + 0.22, (SILL + HEAD) / 2), (0.06, 0.09, HEAD - SILL), frame)
        for z in (SILL + 0.03, 3.6, 5.3, 7.0, 8.7, HEAD - 0.03):
            shape.box((x, WALL + 0.22, z), (2 * HALF, 0.08, 0.055), frame)
    return shape.obj("windows")


def _panelling(wood, dark):
    """Oak up to the dado along the board wall, with a picture rail and a cornice."""
    shape = Build()
    shape.box((0, WALL - 0.02, 0.4), (2 * REACH, 0.04, 0.8), wood)
    shape.box((0, WALL - 0.04, 0.83), (2 * REACH, 0.09, 0.06), dark)
    shape.box((0, WALL - 0.03, 0.07), (2 * REACH, 0.07, 0.14), dark)
    for k in range(-14, 15):
        shape.box((k * 1.25, WALL - 0.045, 0.45), (0.1, 0.03, 0.62), dark)
    for x in (-15.8, -10.9, -6.6, 6.6, 10.9, 15.8):
        shape.box((x, WALL - 0.06, 6.9), (0.5, 0.14, 12.2), wood)
        shape.box((x, WALL - 0.08, 1.0), (0.64, 0.2, 0.3), dark)
        shape.box((x, WALL - 0.08, 12.8), (0.7, 0.2, 0.35), dark)
    shape.box((0, WALL - 0.12, 13.2), (2 * REACH, 0.3, 0.3), dark)
    return shape.obj("shell_panels")


def _round_wall(wall, trims):
    wood, dark = trims
    shape = Build()
    shape.arc((178, 362), ((REACH, REACH + 0.4), (0, TALL)), wall)
    shape.arc((178, 362), ((REACH - 0.06, REACH), (4.4, 5.6)), wood)
    shape.arc((178, 362), ((REACH - 0.1, REACH), (5.6, 5.72)), dark)
    shape.arc((178, 362), ((REACH - 0.25, REACH), (12.9, 13.3)), dark)
    for degrees in range(190, 360, 10):
        x, y, _ = polar(REACH - 0.08, degrees)
        shape.box((x, y, 9.3), (0.2, 0.45, 7.2), wood, turn=math.radians(degrees))
    for x in (-REACH, REACH):
        shape.box((x, 2.4, TALL / 2), (0.4, 6, TALL), wall)
        shape.box((x - math.copysign(0.22, x), 2.4, 0.4), (0.06, 6, 0.8), wood)
        shape.box((x - math.copysign(0.22, x), 2.0, 1.6), (0.1, 1.9, 3.2), dark)
        for k in (-0.43, 0.43):
            shape.box((x - math.copysign(0.28, x), 2.0 + k, 1.5), (0.06, 0.78, 2.9), wood)
    return shape.obj("shell")


def _ceiling(wall, dark):
    shape = Build().arc((0, 360), ((0.2, REACH + 0.4), (TALL, TALL + 0.3)), wall)
    for k in range(12):
        x, y, _ = polar(9, k * 30)
        shape.box((x, y, TALL - 0.2), (18, 0.3, 0.4), dark, turn=math.radians(k * 30))
    shape.arc((0, 360), ((8.8, 9.2), (TALL - 0.35, TALL)), dark)
    shape.arc((0, 360), ((1.0, 1.4), (TALL - 0.4, TALL)), dark)
    return shape.obj("shell_ceiling")


def _rear_windows(pane, frame):
    shape = Build()
    for degrees in range(195, 350, 20):
        x, y, z = polar(REACH - 0.02, degrees, 9.3)
        shape.box((x, y, z), (0.06, 2.0, 5.4), pane, turn=math.radians(degrees))
        for k in (-0.98, 0.0, 0.98):
            sx, sy, _ = polar(REACH - 0.07, degrees + math.degrees(k / REACH))
            shape.box((sx, sy, z), (0.08, 0.1, 5.5), frame, turn=math.radians(degrees))
        for dz in (-2.7, -0.9, 0.9, 2.7):
            x, y, _ = polar(REACH - 0.07, degrees)
            shape.box((x, y, z + dz), (0.08, 2.05, 0.1), frame, turn=math.radians(degrees))
    return shape.obj("windows_rear")


def _sky(tone, glow):
    """What is outside: a bright sky and, far off and out of focus, the tops of trees in the haze."""
    material, graph = finish.new(tone, "outside", rough=1.0)
    if not graph:
        return material
    x, _, z = graph.split(graph.tree.nodes.new("ShaderNodeNewGeometry").outputs["Position"])
    colour = (*kit.rgb(tone), 1)
    for base, scale, leaf in ((3.0, 0.35, (0.5, 0.52, 0.34, 1)), (1.4, 0.7, (0.24, 0.29, 0.13, 1))):
        tops = graph.math("ADD", base, graph.math("MULTIPLY", graph.noise(graph.join(x, base, 0.0), scale, 3.0), 4.0))
        clear = graph.math("MINIMUM", graph.math("MAXIMUM", graph.math("ADD", graph.math("SUBTRACT", z, tops), 0.5), 0.0), 1.0)
        mottle = graph.math("MULTIPLY", graph.math("SUBTRACT", graph.noise(graph.join(x, base, z), 1.6, 3.0), 0.5), 1.4)
        layer = graph.tree.nodes.new("ShaderNodeMix")
        layer.data_type = "RGBA"
        shade = graph.math("MINIMUM", graph.math("MAXIMUM", graph.math("ADD", clear, graph.math("MULTIPLY", mottle, 0.35)), 0.0), 1.0)
        graph.tree.links.new(shade, layer.inputs[0])
        layer.inputs[6].default_value = leaf
        graph.feed(layer.inputs[7], colour)
        colour = layer.outputs[2]
    graph.tree.links.new(colour, graph.shader.inputs["Emission Color"])
    graph.shader.inputs["Emission Strength"].default_value = glow
    graph.shader.inputs["Base Color"].default_value = (0, 0, 0, 1)
    return material


def _lamps(glow):
    """Glass globes on rods."""
    metal, globe = kit.mat("#3A2E22", metal=1.0, rough=0.4), kit.mat("#FFE0B0", glow=glow, key="globe")
    for k in range(6):
        x, y, _ = polar(8.5, 190 + k * 32)
        shape = Build().tube([(0, 0, 10.9), (0, 0, TALL - 0.2)], 0.025, metal).tube([(0, 0, 10.75), (0, 0, 10.95)], [0.17, 0.07], metal)
        shape.ball((0, 0, 10.5), (0.3, 0.3, 0.3), globe).obj("shell_lamp", (x, y, 0))


def build(tones, glow):
    """tones: (wall, oak, outside). glow: (of the sky, of the lamps)."""
    wall, oak, outside = tones
    plaster, wood, dark = finish.plaster(wall), kit.wood(oak), kit.wood("#3E2818")
    frame, sky = kit.mat("#D8CDB8", rough=0.5), _sky(outside, glow[0])
    _board_wall(plaster, wood)
    _mullions(frame)
    _panelling(wood, dark)
    _round_wall(plaster, (wood, dark))
    _ceiling(plaster, dark)
    _rear_windows(sky, kit.mat("#2A1C14", rough=0.6))
    Build().box((0, 16, 8), (90, 0.1, 30), sky).obj("windows_outside")
    _lamps(glow[1])
