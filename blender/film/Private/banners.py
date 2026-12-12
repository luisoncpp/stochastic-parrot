"""H6's banners: cloth printed with the experts' sentences, rolled up under a beam, that fall open and snap taut. Their own space: the hem is z = 0, they face -Y."""

import math

import bpy
import numpy as np

from . import finish, kit, pictures, props
from .build import Build

ROWS, COLUMNS = 140, 12
HEM = (52 / 130, 26 / 130, 6 / 112)     # the part printed finely: where it starts across, how wide, how tall, as shares of the banner
CLIP = 0.32


def _printed(name):
    """Cloth with a picture on it by the mesh's own UVs, so it goes where the cloth goes."""
    material, graph = finish.new("#EFE4CC", f"banner_{name}", rough=0.9)
    if graph:
        node = graph.tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(pictures.path_of("print", f"{name}.png"), check_existing=True)
        graph.tree.links.new(graph.tree.nodes.new("ShaderNodeTexCoord").outputs["UV"], node.inputs[0])
        graph.tree.links.new(node.outputs[0], graph.shader.inputs["Base Color"])
    return material


def _sheet(name, shape, material):
    """A grid of rows by columns with UVs over the whole of it, the first row on top."""
    rows, columns = shape
    thing = Build().sheet([[(0, 0, 0)] * columns] * rows, (material, True)).obj(name)
    layer, loops = thing.data.uv_layers.new(name="UVMap"), np.empty(len(thing.data.loops), int)
    thing.data.loops.foreach_get("vertex_index", loops)
    uv = np.column_stack([loops % columns / (columns - 1), 1 - loops // columns / (rows - 1)])
    layer.data.foreach_set("uv", uv.ravel())
    return thing


class Banner:
    def __init__(self, spot, size, detail=False):
        """spot: the middle of its hem. size: (width, height). detail: its hem is printed finely too, for a close look, and held by clips."""
        self._size, self._radius = size, 0.016 * size[1]
        self.cloth = _sheet("banner", (ROWS, COLUMNS), _printed("banner"))
        self.bar = Build().rod(((-size[0] / 2 - 0.2, 0, 0), (size[0] / 2 + 0.2, 0, 0)), 0.09, kit.brass()).obj("banner_bar")
        self.fine = _sheet("banner_hem", (12, 12), _printed("hem")) if detail else None
        parts = [self.cloth, self.bar] + ([self.fine] if detail else self._plain_hem())
        for thing in parts:
            thing.parent = self._root(spot)
        if detail:
            self._clips()

    def _root(self, spot):
        if not hasattr(self, "root"):
            self.root = kit.add(None, spot)
        return self.root

    def _plain_hem(self):
        wide = self._size[0]
        return [Build().box((0, 0.02, 0.06), (wide, 0.07, 0.22), kit.mat("#2A2030", rough=0.7)).obj("banner_rail")]

    def _clips(self):
        """The hem hangs from a rail, held by clips over both."""
        wide = self._size[0]
        Build().box((0, 0.035, 0.0), (wide, 0.05, 0.3), kit.wood("#3A2A22")).obj("banner_rail").parent = self.root
        for k in range(-4, 5):
            clip = props.paperclip(CLIP)
            clip.parent, clip.location, clip.rotation_euler = self.root, (k * wide / 9 + 0.02, -0.012, 0.02), (math.pi / 2, 0, 0)

    def show(self, share, shock=0.0):
        """share: how much of it has unrolled. shock: how hard the cloth is ringing, and where in its swing."""
        wide, tall = self._size
        v, x = np.linspace(0, 1, ROWS), np.linspace(-wide / 2, wide / 2, COLUMNS)
        out = v * tall <= share * tall
        wave = shock * 0.035 * tall * np.sin(v * 9.0) * v * (1 - 0.6 * v)
        left = np.maximum(v - share, 0) * tall
        r = self._radius * math.sqrt(max(1 - share, 0.0)) + 0.1
        turn = left / r
        y = np.where(out, -wave, -r * (1 - np.cos(turn)) * (1 - 0.5 * np.minimum(turn / 60, 1)))
        z = np.where(out, -v * tall, -share * tall - r * np.sin(turn) * (1 - 0.5 * np.minimum(turn / 60, 1)))
        drape = 0.012 * wide * np.sin(x[None, :] / wide * 17 + 1.0) * np.minimum(v * 2, 1)[:, None] * out[:, None]
        points = np.stack([np.broadcast_to(x, (ROWS, COLUMNS)), y[:, None] + drape, np.broadcast_to(z[:, None], (ROWS, COLUMNS))], axis=-1)
        self.cloth.data.vertices.foreach_set("co", points.astype(np.float32).ravel())
        self.cloth.data.update()
        self.bar.location = (0, 0.0 if share >= 1 else -r, -share * tall)
        if self.fine:
            self._fine(wide, tall)

    def _fine(self, wide, tall):
        """Over the cloth's top rows, a hair in front of it."""
        start, across, deep = HEM
        u, v = np.meshgrid(np.linspace(0, 1, 12), np.linspace(0, 1, 12))
        x = (start + across * u - 0.5) * wide
        drape = 0.012 * wide * np.sin(x / wide * 17 + 1.0) * np.minimum(2 * deep * v, 1)
        points = np.stack([x, drape - 0.004, -deep * v * tall], axis=-1)
        self.fine.data.vertices.foreach_set("co", points.astype(np.float32).ravel())
        self.fine.data.update()
