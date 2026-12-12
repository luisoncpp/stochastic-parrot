"""The swarm's drone stand-in, 1 unit wide, nose towards +y: one mesh per colour, so Workbench can tell them apart."""

import math

import bpy

ROTOR_SPOTS = [(-0.36, -0.36), (0.36, -0.36), (-0.36, 0.36), (0.36, 0.36)]
ROTOR_RADIUS = 0.21
ROTOR_SIDES = 10


class _MeshBuilder:
    def __init__(self):
        self._corners, self._faces = [], []

    def box(self, centre, size, *, turn=0.0):
        base = len(self._corners)
        c, s = math.cos(turn), math.sin(turn)
        for i in (-0.5, 0.5):
            for j in (-0.5, 0.5):
                for k in (-0.5, 0.5):
                    x, y = i * size[0], j * size[1]
                    self._corners.append((centre[0] + x * c - y * s, centre[1] + x * s + y * c, centre[2] + k * size[2]))
        for face in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            self._faces.append([base + i for i in face])

    def disc(self, centre, radius):
        base = len(self._corners)
        for step in range(ROTOR_SIDES):
            angle = 2 * math.pi * step / ROTOR_SIDES
            self._corners.append((centre[0] + radius * math.cos(angle), centre[1] + radius * math.sin(angle), centre[2]))
        self._faces.append([base + i for i in range(ROTOR_SIDES)])

    def mesh(self, name):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self._corners, [], self._faces)
        return mesh


def _body():
    build = _MeshBuilder()
    build.box((0, 0, 0), (0.26, 0.46, 0.15))
    for turn in (math.pi / 4, -math.pi / 4):
        build.box((0, 0, 0.02), (1.02, 0.07, 0.05), turn=turn)
    for x, y in ROTOR_SPOTS:
        build.box((x, y, 0.03), (0.07, 0.07, 0.12))
        build.disc((x, y, 0.09), ROTOR_RADIUS)
    return build.mesh("swarm_body")


def _headlights():
    build = _MeshBuilder()
    for x in (-0.09, 0.09):
        build.box((x, 0.21, -0.05), (0.07, 0.08, 0.08))
    return build.mesh("swarm_headlights")


def _tail_light():
    build = _MeshBuilder()
    build.box((0, -0.23, 0.04), (0.08, 0.06, 0.08))
    return build.mesh("swarm_tail_light")


def parts():
    """(mesh, colour key) for each colour of the drone."""
    return [(_body(), "swarm_body"), (_headlights(), "drone_light"), (_tail_light(), "alarm")]
