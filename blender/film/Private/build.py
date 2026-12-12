"""The mesh builder: collects simple shapes into one mesh, one material slot per material."""

import math

import bpy
from mathutils import Matrix, Vector

from . import paths
from .kit import add

BOX_FACES = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


class Build:
    def __init__(self):
        self._points, self._faces, self._slots, self._mats, self._smooth = [], [], [], [], []

    def _add(self, points, faces, look):
        material, smooth = look
        if material not in self._mats:
            self._mats.append(material)
        base = len(self._points)
        self._points += [tuple(p) for p in points]
        self._faces += [[base + i for i in face] for face in faces]
        self._slots += [self._mats.index(material)] * len(faces)
        self._smooth += [smooth] * len(faces)
        return self

    def poly(self, points, material):
        return self._add(points, [list(range(len(points)))], (material, False))

    def grid(self, rows, look):
        """rows: point rings of equal length, closed around. look: (material, smooth)."""
        n = len(rows[0])
        points = [p for row in rows for p in row]
        faces = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i)
                 for r in range(len(rows) - 1) for i in range(n)]
        return self._add(points, faces, look)

    def box(self, centre, size, material, **how):
        """how: turn (radians about z), tip (radians about x)."""
        spin = Matrix.Rotation(how.get("turn", 0.0), 3, "Z") @ Matrix.Rotation(how.get("tip", 0.0), 3, "X")
        corners = [Vector((i * size[0], j * size[1], k * size[2])) / 2
                   for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
        return self._add([spin @ c + Vector(centre) for c in corners], BOX_FACES, (material, False))

    def ball(self, centre, radii, material, **how):
        n, m = how.get("sides", 24), how.get("sides", 24) // 2
        rows = []
        for j in range(m + 1):
            a = math.pi * min(max(j / m, 0.004), 0.996)
            rows.append([(centre[0] + radii[0] * math.sin(a) * math.cos(2 * math.pi * i / n),
                          centre[1] + radii[1] * math.sin(a) * math.sin(2 * math.pi * i / n),
                          centre[2] - radii[2] * math.cos(a)) for i in range(n)])
        return self.shut(rows, (material, True))

    def rod(self, ends, radius, material):
        return self.tube(list(ends), radius, material)

    def sheet(self, rows, look):
        """An open grid: rows of equal length, not closed around."""
        n = len(rows[0])
        faces = [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i) for r in range(len(rows) - 1) for i in range(n - 1)]
        return self._add([p for row in rows for p in row], faces, look)

    def shut(self, rows, look):
        """A grid with a flat cap on each open end."""
        self.grid(rows, look)
        n = len(rows[0])
        self._add(rows[0], [list(range(n))[::-1]], look)
        return self._add(rows[-1], [list(range(n))], look)

    def tube(self, path, radius, material, **how):
        """radius: one, or one per point. how: round (dome the ends), sides."""
        spots = [Vector(p) for p in path]
        radii = list(radius) if isinstance(radius, (list, tuple)) else [radius] * len(spots)
        if how.get("round"):
            spots, radii = paths.domed(spots, radii)
        sides = how.get("sides", 16)
        rows = [paths.ring(p, axes, r, sides) for p, r, axes in zip(spots, radii, paths.frames(spots))]
        self.grid(rows, (material, True))
        self._add(rows[0], [list(range(sides))[::-1]], (material, False))
        return self._add(rows[-1], [list(range(sides))], (material, False))

    def disc(self, centre, radius, material):
        """A flat disc facing up."""
        return self.poly([(centre[0] + radius * math.cos(a), centre[1] + radius * math.sin(a), centre[2])
                          for a in (2 * math.pi * k / 48 for k in range(48))], material)

    def arc(self, angles, spans, material):
        """A solid ring sector about z. angles: (first, last) degrees. spans: ((r0, r1), (z0, z1))."""
        (a0, a1), ((r0, r1), (z0, z1)) = angles, spans
        n = max(int(abs(a1 - a0) / 1.5), 2)
        rows = []
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            rows.append([(r * math.cos(a), r * math.sin(a), z) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
        self.grid(rows, (material, False))
        self._add(rows[0], [(0, 1, 2, 3)], (material, False))
        return self._add(rows[-1], [(3, 2, 1, 0)], (material, False))

    def put(self, place, draw):
        """Runs draw(self) and moves what it added. place: (location, rotation quaternion)."""
        first = len(self._points)
        draw(self)
        spot, turn = place
        self._points[first:] = [tuple(turn @ Vector(p) + Vector(spot)) for p in self._points[first:]]
        return self

    def copy(self, mesh):
        """Everything of another mesh."""
        for slot, material in enumerate(mesh.materials):
            used = [p for p in mesh.polygons if p.material_index == slot]
            self._add([v.co for v in mesh.vertices], [tuple(p.vertices) for p in used], (material, False))
        return self

    def mesh(self, name):
        data = bpy.data.meshes.new(name)
        data.from_pydata(self._points, [], self._faces)
        for material in self._mats:
            data.materials.append(material)
        data.polygons.foreach_set("material_index", self._slots)
        data.polygons.foreach_set("use_smooth", self._smooth)
        data.update()
        return data

    def obj(self, name, at=(0, 0, 0)):
        return add(self.mesh(name), at)
