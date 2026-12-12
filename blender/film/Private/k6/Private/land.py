"""The towers as meshes: a layer of reams is a box. All of a letter is one mesh, so the country costs a few dozen objects."""

import bpy
import numpy as np

from ... import kit, paper, props
from ...build import Build
from ...clock import spring
from . import air, plan

CORNERS = np.array([(i, j, k) for i in (-0.5, 0.5) for j in (-0.5, 0.5) for k in (-0.5, 0.5)])
SIDES = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3)])
WHITE, CREAM, DARK = (np.array(kit.rgb(code)) for code in ("#F6F0E0", "#D9CBB0", "#3C4680"))
TIMES = 12.0                                          # a page here is a page of D6's, this many times
LAYER = (0.8, 1.5)


def boxes(name, rows, tones):
    """One mesh of boxes without undersides. rows: middle x, y, z, size x, y, z, turn."""
    rows, count = np.asarray(rows), len(rows)
    spots = CORNERS[None] * rows[:, None, 3:6]
    c, s = np.cos(rows[:, 6])[:, None], np.sin(rows[:, 6])[:, None]
    spots = np.stack([spots[..., 0] * c - spots[..., 1] * s, spots[..., 0] * s + spots[..., 1] * c, spots[..., 2]], axis=-1) + rows[:, None, :3]
    faces = (SIDES[None] + 8 * np.arange(count)[:, None, None]).reshape(-1)
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(8 * count)
    mesh.vertices.foreach_set("co", spots.astype(np.float32).ravel())
    mesh.loops.add(len(faces))
    mesh.loops.foreach_set("vertex_index", faces.astype(np.int32))
    mesh.polygons.add(5 * count)
    mesh.polygons.foreach_set("loop_start", np.arange(0, len(faces), 4, dtype=np.int32))
    mesh.attributes.new("tone", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.repeat(np.column_stack([tones, np.ones(count)]), 8, axis=0).astype(np.float32).ravel())
    mesh.materials.append(air.paper())
    mesh.polygons.foreach_set("use_smooth", np.zeros(5 * count, dtype=bool))
    mesh.update()
    return mesh


def towers(spots, seed):
    """Stacks of reams, layer by layer. Returns (rows, tones, heights)."""
    dice = np.random.default_rng(seed)
    rows, tones, tops = [], [], []
    for x, y in spots:
        z, high = 0.0, dice.uniform(*plan.TALL)
        while z < high:
            thick = dice.uniform(*LAYER)
            size = plan.WALL - dice.uniform(0, 0.25, 2)
            rows.append((*((x, y) + dice.uniform(-0.12, 0.12, 2)), z + thick / 2, *size, thick - 0.03, dice.uniform(-0.02, 0.02)))
            tones.append((WHITE * dice.uniform(0.8, 1.0)) if dice.random() < 0.8 else CREAM)
            z += thick
        tops.append(z)
    return np.array(rows), np.array(tones), np.array(tops)


def plain(spots, how):
    """One box a tower. how: ((lowest, highest), (wide, deep), tone, seed)."""
    (low, high), (wide, deep), tone, seed = how
    dice, n = np.random.default_rng(seed), len(spots)
    tall = dice.uniform(low, high, n)
    rows = np.column_stack([spots, tall / 2, np.full(n, wide), np.full(n, deep), tall, dice.uniform(-0.05, 0.05, n)])
    return rows, tone[None] * dice.uniform(0.75, 1.15, (n, 1))


class Letter:
    """One letter of the word. It comes up out of the ground it was printed on."""

    def __init__(self, number, pages):
        spots = plan.cells(number)
        rows, tones, tops = towers(spots, 60 + number)
        self.thing = kit.add(boxes(f"letter{number}", rows, tones))
        if number in (2, 3):
            self._dress(pages, spots, tops)

    def _dress(self, pages, spots, tops):
        """Their pages on the towers of the street and on the first row, hung by their clips."""
        dice, side = np.random.default_rng(6), np.abs(spots[:, 0]).min()
        places = {}
        for (x, y), top in zip(spots, tops):
            inner = -np.sign(x)
            for z in np.arange(top - 2.2, 3.0, -4.4):
                if abs(x) < side + 1 and dice.random() < 0.8:
                    places.setdefault((dice.integers(6), inner), []).append((x + inner * 2.16, y, z))
                if y < plan.PITCH and dice.random() < 0.8:
                    places.setdefault((dice.integers(6), 0.0), []).append((x, y - 2.16, z))
        for (number, turn), where in places.items():
            for mesh, size, drop, tip in (pages[number], pages[6]):
                cloud = bpy.data.meshes.new("page_cloud")
                cloud.from_pydata([(a, b, c + drop) for a, b, c in where], [], [])
                holder = kit.add(cloud)
                holder.parent, holder.instance_type, holder.show_instancer_for_render = self.thing, "VERTS", False
                one = kit.add(mesh)
                one.parent, one.scale, one.rotation_euler = holder, [size] * 3, (tip, 0, turn * np.pi / 2)

    def rise(self, share):
        self.thing.location.z = -(plan.TALL[1] + 3.0) * (1 - share)


def printed_pages():
    """The six pages and their clip: (mesh, scale, how much higher than the page's middle, tip)."""
    clip = props.paperclip(paper.CLIP)
    clip.hide_render = True
    return [(paper.sheet(k), TIMES, 0.0, 0.0) for k in range(6)] + [(clip.data, TIMES, TIMES * (paper.PAGE[1] / 2 - 0.015), np.pi / 2)]


class Country:
    def __init__(self):
        pages = printed_pages()
        self.letters = [Letter(k, pages) for k in range(6)]
        near, far = plan.blank()
        for name, what in (("blank_near", (near, (plan.LOW, (3.7, 3.4), DARK, 1))), ("blank_far", (far, ((1.0, 4.0), (17.0, 17.0), DARK, 2)))):
            kit.add(boxes(name, *plain(*what)))
        rest = np.vstack([plan.cells(*row) for row in plan.lines()])
        kit.add(boxes("lines", *plain(rest, (plan.TALL, (4.0, 4.0), WHITE, 3))))
        Build().poly([(x * 9000, y * 9000, 0) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], air.ground()).obj("ground")

    def show(self, t, times):
        """times: when each letter is up."""
        for letter, at in zip(self.letters, times):
            letter.rise(min(spring(t, at - 0.2, 9), 1.0))
