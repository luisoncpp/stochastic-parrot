"""The wall's screens. Each shows a Remotion sequence if it has been rendered, else the crash drawn by nodes."""

import glob
import os

from ... import finish, kit, pictures, tempo2
from ...build import Build
from ...clock import FPS, lin, seg, to_frame
from . import crash

SIZE, GLARE, DEEP = (2.72, 1.53), 1.1, 5.42
PLACES = (("crash1", (-3.7, 3.95)), ("crash2", (-0.65, 3.1)), ("crash3", (2.4, 2.25)))


def _folder(name):
    """(folder under textures, the number of its last picture), or None while nobody has rendered it."""
    for folder in ((name,), ("screen", name), ("screens", name), ("light", name), ("print", name)):
        files = glob.glob(pictures.path_of(*folder, "[0-9]*.png"))
        if files:
            return folder, max(int(os.path.splitext(os.path.basename(f))[0]) for f in files)
    return None


class Screen:
    def __init__(self, name, spot):
        """spot: (x, z) of its middle, on the wall."""
        (x, z), (wide, tall) = spot, SIZE
        self._number, self._picture, self._crash, found = int(name[-1]) - 1, None, None, _folder(name)
        face, graph = finish.new("#0A0D20", f"screen_{name}", rough=0.5)
        shader = kit.shader_of(face)
        shader.inputs["Specular IOR Level"].default_value = 0.05
        shader.inputs["Emission Color"].default_value = (*kit.rgb("#25306E"), 1)
        shader.inputs["Emission Strength"].default_value = GLARE
        if graph and found:
            low = (-wide / 2, -tall / 2)
            self._picture = pictures.sequence(graph, found[0], ((low, SIZE, (0, 2)), found[1]))
            graph.tree.links.new(self._picture.colour, shader.inputs["Emission Color"])
        elif graph:
            self._crash = crash.Crash(graph, SIZE, float(self._number))
            graph.tree.links.new(self._crash.colour, shader.inputs["Emission Color"])
        Build().box((0, 0, 0), (wide, 0.03, tall), face).obj("screen", (x, DEEP, z))
        _mount(x, z)

    def show(self, t):
        if self._picture:
            self._picture.show(to_frame(t) - to_frame(tempo2.cut(0)))
        if self._crash:
            frame, start = (t - tempo2.cut(0)) * FPS, 11 * self._number  # market.ts has the same numbers
            self._crash.show(lin(frame, start, start + 11), seg(frame, 38, 54) if self._number == 2 else 0)


def _mount(x, z):
    """A bezel all round, and the rails that hold it to the wall."""
    case, steel, (wide, tall) = kit.mat("#14161F", rough=0.35), kit.mat("#5A6070", rough=0.3, metal=1.0), SIZE
    shape = Build().box((x, DEEP + 0.045, z), (wide + 0.1, 0.06, tall + 0.1), case).box((x, DEEP + 0.17, z), (0.3, 0.24, 0.3), steel)
    for side in (-1, 1):
        shape.box((x + side * (wide / 2 + 0.025), DEEP, z), (0.05, 0.06, tall + 0.1), case)
        shape.box((x, DEEP, z + side * (tall / 2 + 0.025)), (wide, 0.06, 0.05), case)
    for dx in (-0.8, 0.8):
        shape.rod(((x + dx, 5.66, z - tall / 2 - 0.15), (x + dx, 5.66, z + tall / 2 + 0.15)), 0.04, steel)
    shape.obj("screen_mount")
