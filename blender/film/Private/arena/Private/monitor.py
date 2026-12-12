"""The broadcast monitor on its posts. Its picture is any PNG of a sequence."""

import glob
import math
import os

import bpy

from ... import finish, kit, pictures
from ...build import Build
from .. import plan

GLARE = 1.5


def _picture(graph, size):
    """The image node over the screen, and the colour it gives through the screen's lines."""
    (wide, tall), spot = size, graph.split(graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"])
    place = [graph.math("ADD", graph.math("DIVIDE", spot[axis], long), 0.5) for axis, long in ((0, wide), (2, tall))]
    node = graph.node("ShaderNodeTexImage", Vector=graph.join(*place, 0.0))
    node.image, node.extension = bpy.data.images.new("monitor_dark", 8, 8), "EXTEND"
    wave = graph.math("SINE", graph.math("MULTIPLY", spot[2], 2 * math.pi * 240 / tall))
    lines = graph.math("ADD", 0.84, graph.math("MULTIPLY", wave, 0.16))
    mixed = graph.tree.nodes.new("ShaderNodeVectorMath")
    mixed.operation = "SCALE"
    graph.tree.links.new(node.outputs[0], mixed.inputs[0])
    graph.tree.links.new(lines, mixed.inputs["Scale"])
    graph.tree.links.new(mixed.outputs[0], graph.shader.inputs["Emission Color"])
    return node


def _case(size, low):
    """Case and posts. The picture's middle is the origin, its front faces -Y. low: how far under it the floor is."""
    (wide, tall), dark, steel = size, kit.mat("#14151A", rough=0.45), kit.mat("#4A4E5C", rough=0.3, metal=0.9)
    shape = Build().box((0, 0.07, 0), (wide + 0.08, 0.11, tall + 0.08), dark)
    for side in (-1, 1):
        shape.box((side * (wide / 2 + 0.025), -0.0, 0), (0.03, 0.05, tall + 0.08), dark).box((0, 0, side * (tall / 2 + 0.025)), (wide + 0.08, 0.05, 0.03), dark)
        x = side * wide * 0.34
        shape.rod(((x, 0.15, -low + 0.02), (x, 0.15, tall * 0.3)), 0.03, steel)
        shape.box((x, 0.14, tall * 0.2), (0.12, 0.06, 0.06), steel).box((x, 0.14, -tall * 0.35), (0.12, 0.06, 0.06), steel)
        shape.box((x, 0.1, -low + 0.018), (0.09, 0.8, 0.036), steel)
    shape.rod(((-wide * 0.34, 0.15, -low * 0.72), (wide * 0.34, 0.15, -low * 0.72)), 0.018, steel)
    return shape.obj("arena_monitor")


class Monitor:
    def __init__(self):
        middle, self.size, yaw = plan.MONITOR
        wide, tall = self.size
        self._face, graph = finish.new("#04050A", "arena_screen", rough=0.25)
        self._node, self._files, self._folder = _picture(graph, self.size) if graph else None, [], None
        self.root = _case(self.size, middle[2])
        screen = Build().poly([(a * wide / 2, 0.0, b * tall / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], self._face).obj("arena_screen")
        self._glow = kit.lamp("AREA", ((0, -0.06, 0), (0, -1, -0.15)), (0, "#CFE0FF", 0.9))
        screen.location, screen.parent, self._glow.parent = (0, 0, 0), self.root, self.root
        self.root.location, self.root.rotation_euler = middle, (0, 0, yaw)
        self.power(0.0)

    def power(self, level):
        kit.glow_level(self._face, GLARE * level)
        self._glow.data.energy = 14.0 * level

    def picture(self, path, frame):
        """path: the folder of a PNG sequence (or under textures/), or one file. frame: which one, from 0, kept inside the sequence. Switches it on."""
        folder = path if os.path.exists(path) else pictures.path_of(*path.replace("\\", "/").split("/"))
        if folder != self._folder:
            self._folder, self._files = folder, sorted(glob.glob(os.path.join(folder, "*.png"))) if os.path.isdir(folder) else [folder]
        if not self._files or not os.path.exists(self._files[0]):
            return
        name = self._files[min(max(int(frame), 0), len(self._files) - 1)]
        if not self._node.image or self._node.image.name == "monitor_dark" or self._node.image.name.startswith("monitor_dark"):
            self._node.image = bpy.data.images.load(name, check_existing=False)
        elif os.path.normpath(self._node.image.filepath) != os.path.normpath(name):
            self._node.image.filepath = name
            self._node.image.reload()
        self.power(1.0)
