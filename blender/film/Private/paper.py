"""D6's towers: reams of paper stacked crosswise, with the experts' pages hung on them. A page's top is tucked under a ream, and clipped to the one behind it."""

import math
import random

from . import finish, kit, pictures, props
from .build import Build

PAGE, REAM = (0.21, 0.297), (0.215, 0.3)
CLIP = 0.05
TONES = ("#B9A888", "#A8977A", "#C7B798", "#8E7F66")


def _edges(code):
    """Paper seen from the side: a thousand thin lines."""
    material, graph = finish.new(code, "ream", rough=0.9)
    if graph:
        spot = graph.split(graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"])
        lines = graph.noise(graph.join(*(graph.math("MULTIPLY", axis, by) for axis, by in zip(spot, (1.5, 1.5, 420.0)))), 1.0, 4.0)
        shade = graph.math("ADD", 0.55, graph.math("MULTIPLY", lines, 0.7))
        node = graph.tree.nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"
        graph.feed(node.inputs[0], shade)
        node.inputs[6].default_value, node.inputs[7].default_value = (*(c * 0.3 for c in kit.rgb(code)), 1), (*kit.rgb(code), 1)
        graph.tree.links.new(node.outputs[2], graph.shader.inputs["Base Color"])
    return material


def sheet(number):
    """One expert's page, hanging in XZ with its face to -Y, its middle at the origin. Its top is folded back, into the stack."""
    wide, tall = PAGE
    rows = []
    for j in range(13):
        z = tall * (j / 12 - 0.5)
        rows.append([(wide * (k / 8 - 0.5), -0.006 * (1 - j / 12) ** 2 * (1 + 0.6 * (k / 8 - 0.5)), z) for k in range(9)])
    rows.append([(wide * (k / 8 - 0.5), 0.03, tall / 2 + 0.0004) for k in range(9)])
    return Build().sheet(rows, (pictures.printed(f"words{number}", PAGE, (0, 2)), True)).mesh(f"page{number}")


class Press:
    """Makes the pages and clips a file needs, each mesh once."""

    def __init__(self):
        self._pages = [sheet(k) for k in range(6)]
        clip = props.paperclip(CLIP)
        self._clip, clip.hide_render = clip.data, True

    def hang(self, number, place, root):
        """place: (middle of the top edge, turn about z), in the root's space. A second page behind it, askew, shows the clip holds both."""
        (x, y, z), turn = place
        for k, (slip, deep) in enumerate(((0.0, 0.0), (0.012, 0.0012))):
            page = kit.add(self._pages[(number + 3 * k) % 6])
            page.parent, page.rotation_euler = root, (0, 0, turn)
            across, out = (math.cos(turn), math.sin(turn)), (math.sin(turn), -math.cos(turn))
            page.location = (x + across[0] * slip + out[0] * (0.004 - deep), y + across[1] * slip + out[1] * (0.004 - deep), z - PAGE[1] / 2 - 0.3 * slip)
        clip = kit.add(self._clip)
        clip.parent, clip.rotation_euler = root, (1.5708, 0, turn)
        clip.location = (x + across[0] * 0.045 + out[0] * 0.006, y + across[1] * 0.045 + out[1] * 0.006, z - CLIP * 0.3)
        return clip


def stack(dice, size):
    """A block of reams. size: (reams across, reams deep, height). Returns (mesh, heights of the layers' tops)."""
    (across, deep, height), shape, z, tops = size, Build(), 0.0, []
    tones = [_edges(code) for code in TONES]
    while z < height:
        tall = dice.uniform(0.05, 0.1)
        for i in range(across):
            for j in range(deep):
                x, y = (i - (across - 1) / 2) * REAM[0], (j - (deep - 1) / 2) * REAM[1]
                push = 0.0 if j else dice.uniform(0.0, 0.004)
                shape.box((x + dice.uniform(-0.002, 0.002), y + push, z + tall / 2), (REAM[0] - 0.004, REAM[1] - 0.004, tall - 0.001), dice.choice(tones), turn=dice.uniform(-0.008, 0.008))
        z += tall
        tops.append(z)
    return shape.mesh("stack"), tops


class Tower:
    """Blocks of reams, each smaller than the one below. rise(k, share) lifts block k out of the one under it."""

    def __init__(self, press, seed, plan):
        """plan: (x, y, floor), [(across, deep, height), ...]."""
        spot, blocks = plan
        dice, self.root, self._blocks, low = random.Random(seed), kit.add(None, spot), [], 0.0
        for k, size in enumerate(blocks):
            mesh, tops = stack(dice, size)
            if not k:
                self.layers = tops  # tops of the lowest block's layers
            block = kit.add(mesh)
            block.parent, block.location.z = self.root, low
            if press:
                self._dress(press, dice, (block, size, tops))
            self._blocks.append((block, low, tops[-1]))
            low += tops[-1]
        self.top = low

    def _dress(self, press, dice, block):
        """Pages on three faces, like windows."""
        thing, (across, deep, _), tops = block
        faces = [((i - (across - 1) / 2) * REAM[0], -deep * REAM[1] / 2, 0.0) for i in range(across)]
        faces += [(side * across * REAM[0] / 2, (j - (deep - 1) / 2) * REAM[1], side * 1.5708) for j in range(deep) for side in (-1, 1)]
        for x, y, turn in faces:
            last = 0.02
            for z in tops[:-1]:
                if z - last > PAGE[1] + 0.02:
                    if dice.random() < 0.82:
                        press.hang(dice.randrange(6), ((x, y, z), turn), thing)
                    last = z

    def rise(self, number, share):
        thing, low, tall = self._blocks[number]
        thing.location.z = low - tall * (1 - share)
