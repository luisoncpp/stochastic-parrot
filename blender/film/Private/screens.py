"""D1's billboards: lit screens held off the towers' walls by brackets, showing Remotion's pictures."""

from . import finish, kit, pictures
from .build import Build

SIZE, OFF, LAST = (22.0, 16.5), 0.9, 23   # metres; how far off the wall; the number of the last picture


def _face(number, folder, last):
    """Glowing material and the Picture on it."""
    lamp, graph = finish.new("#05060F", f"screen_{number}", rough=0.3)
    low = (-SIZE[0] / 2, -SIZE[1] / 2)
    picture = pictures.sequence(graph, ("light", folder), ((low, SIZE, (0, 2)), last))
    graph.tree.links.new(picture.colour, graph.shader.inputs["Emission Color"])
    graph.shader.inputs["Emission Strength"].default_value = 1.6
    return lamp, picture


class Screen:
    def __init__(self, number, wall, shows=("copy", LAST)):
        """wall: (x of its middle, y of the tower's face, z of its middle), in the world. shows: its pictures' folder, and the last one's number."""
        x, y, z = wall
        (wide, tall), dark = SIZE, kit.mat("#14121C", rough=0.5)
        self._face, self._picture = _face(number, *shows)
        shape = Build().box((0, 0.35, 0), (wide + 0.7, 0.6, tall + 0.7), dark)
        for bx in (-wide * 0.36, 0, wide * 0.36):
            for bz in (-tall * 0.36, tall * 0.36):
                shape.box((bx, 0.65 + (OFF - 0.65) / 2, bz), (0.5, OFF - 0.64, 0.5), dark)
        shape.poly([(a * wide / 2, 0.0, b * tall / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], self._face)
        shape.obj("billboard", (x, y - OFF, z))
        self.glow = kit.lamp("AREA", ((x, y - OFF - 1.0, z), (x, y - 60, z - 24)), (0, "#FFC07A", 14.0))

    def show(self, frames, power=1.0):
        """frames: since it started to change. Before that, its ring stands still. power: 0 switched off."""
        self._picture.show(max(frames, 0))
        kit.glow_level(self._face, 1.6 * power)
        self.glow.data.energy = 9000 * power * min(max((frames - 9) / 4, 0), 1)
