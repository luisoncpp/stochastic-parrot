"""G2: eight by eight blocks of the city are a chessboard, and its towers are the pieces, lit from inside.

A piece here is the mesh on the table, so the view of the board and the view of the city are the same view, SCALE times bigger.
"""

import bmesh
import bpy

from ... import finish, kit
from ...build import Build
from . import sky, towers

PITCH = towers.BLOCK + towers.STREET
CENTRE, KERB = (0.0, 5 * PITCH), 2.0                  # the board's middle in the city, and how high its blocks stand
PALE, DARK = ("#C9AE86", 0.5), ("#12111C", 0.0)       # of the squares: colour, how much lamp light lies on them


def _clear(half):
    """Takes the city's own towers off the board's blocks."""
    mesh, work = bpy.data.objects["city"].data, bmesh.new()
    work.from_mesh(mesh)
    x, y = CENTRE
    inside = [v for v in work.verts if abs(v.co.x - x) < half and -half - 2 * PITCH < v.co.y - y < half]
    bmesh.ops.delete(work, geom=inside, context="VERTS")
    work.to_mesh(mesh)
    work.free()


def _paving(pale):
    code, light = PALE if pale else DARK
    made, graph = finish.new(code, f"chess_block_{pale}", rough=0.5)
    if graph:
        x, y, _ = graph.split(graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"])
        lamps = graph.node("ShaderNodeTexVoronoi", Vector=graph.join(x, y, 0.0), Scale=0.11).outputs["Distance"]
        pool = graph.math("DIVIDE", light, graph.math("ADD", 0.55, graph.math("MULTIPLY", lamps, graph.math("MULTIPLY", lamps, 3.0))))
        graph.tree.links.new(pool, graph.shader.inputs["Emission Strength"])
        graph.shader.inputs["Emission Color"].default_value = (*kit.rgb("#FFC98C"), 1)
        sky.hazed(made)
    return made


def _facade(white, scale):
    """Windows on a turned tower: cells of its angle and its height. 'power' is its light."""
    stone, hue = ("#8E7C66", "#FFC884") if white else ("#15131F", "#8A7CFF")
    made, graph = finish.new(stone, f"chess_tower_{white}", rough=0.6)
    if not graph:
        return made
    x, y, z = graph.split(graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"])
    around = graph.math("MULTIPLY", graph.math("ADD", graph.math("DIVIDE", graph.math("ARCTAN2", y, x), 6.28319), 0.5), 44.0)
    up = graph.math("MULTIPLY", z, scale / 3.4)
    luck = graph.dice(graph.join(graph.math("FLOOR", around), graph.math("FLOOR", up), 1.0 if white else 2.0))
    pane = graph.math("MULTIPLY", graph.math("LESS_THAN", graph.math("FRACT", around), 0.6), graph.math("LESS_THAN", graph.math("FRACT", up), 0.55))
    upright = graph.math("LESS_THAN", graph.math("ABSOLUTE", graph.split(graph.tree.nodes.new("ShaderNodeNewGeometry").outputs["Normal"])[2]), 0.93)
    lit = graph.math("MULTIPLY", graph.math("MULTIPLY", pane, upright), graph.math("LESS_THAN", luck, 0.62 if white else 0.4))
    floor = graph.math("ADD", 0.07 if white else 0.02, graph.math("MULTIPLY", lit, 1.5 if white else 1.9))
    graph.tree.links.new(graph.math("MULTIPLY", floor, graph.value("power", 1.0)), graph.shader.inputs["Emission Strength"])
    graph.shader.inputs["Emission Color"].default_value = (*kit.rgb(hue), 1)
    return sky.hazed(made)


def _thin_air():
    """From up here the city's haze would hide it: it takes four times as far to fade."""
    for material in bpy.data.materials:
        for node in material.node_tree.nodes if material.node_tree else ():
            if node.type == "MATH" and node.operation == "DIVIDE" and node.inputs[1].default_value == -sky.DEPTH:
                node.inputs[1].default_value = -4 * sky.DEPTH


class Chessmen:
    """things: {name: (object, white)}, `put` by board places: ((file, rank) counted from the board's middle, in squares)."""

    def __init__(self, cell, meshes):
        """cell: a square of the table's board, metres. meshes: {name: (mesh on the table, white)}. Build the City first."""
        self.scale = PITCH / cell
        _clear(4 * PITCH)
        shape = Build()
        for k in range(64):
            spot = (CENTRE[0] + (k % 8 - 3.5) * PITCH, CENTRE[1] + (k // 8 - 3.5) * PITCH, KERB / 2 - 0.5)
            shape.box(spot, (towers.BLOCK + 8, towers.BLOCK + 8, KERB + 1), _paving(pale=(k % 8 + k // 8) % 2 == 1))
        shape.obj("chess_blocks")
        self.things, self.walls = {}, {white: _facade(white, self.scale) for white in (True, False)}
        for name, (mesh, white) in meshes.items():
            copy = mesh.copy()
            copy.materials[0] = self.walls[white]
            thing = kit.add(copy)
            thing.name, thing.scale = f"tower_{name}", [self.scale] * 3
            self.things[name] = (thing, white)
        _thin_air()

    def spot(self, place):
        return (CENTRE[0] + place[0] * PITCH, CENTRE[1] + place[1] * PITCH, KERB)

    def seen(self, point):
        """Where a point of the table's board (from the middle of its top face) is in the city."""
        x, y, z = (c * self.scale for c in point)
        return (CENTRE[0] + x, CENTRE[1] + y, KERB + z)

    def power(self, white, level):
        self.walls[white].node_tree.nodes["power"].outputs[0].default_value = level
