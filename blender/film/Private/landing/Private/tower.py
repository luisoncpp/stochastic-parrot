"""The university's tower, seen from outside: the face under the landing's window, its lit floors, and what is above it."""

from ... import finish, kit
from ...build import Build
from . import shell

HALF, DEEP = 7.2, 12.0                       # half its width; how far back it goes
STOREY, FLOORS = 3.6, 16                     # below the landing
COLUMNS = (-5.6, -3.5, -1.2, 1.2, 3.5, 5.6)  # x of the windows
FACE, TOP = shell.THICK, 10.5
WARM = "#FFC27A"
APEX = (0.0, FACE - DEEP / 2, TOP + 15)


def _floor_z(k):
    """The sill height of floor k, counted down from just under the landing."""
    return -3.4 - k * STOREY


def _wall(stone, trim, ground):
    shape, high = Build(), -1.5 - ground
    shape.box((0, FACE - DEEP / 2, ground + high / 2), (2 * HALF, DEEP, high), stone)
    for side in (-1, 1):
        shape.box((side * (HALF + shell.WIDE) / 2, FACE - 0.25, 4.0), (HALF - shell.WIDE, 0.5, 11.0), stone)
    shape.box((0, FACE - 0.25, (shell.CEILING + TOP) / 2 + 0.1), (2 * shell.WIDE, 0.5, TOP - shell.CEILING - 0.2), stone)
    shape.box((0, FACE - DEEP / 2, TOP), (2 * HALF + 1.2, DEEP + 1.2, 0.9), trim)
    for x in (-HALF, -2.35, 2.35, HALF):
        shape.box((x, FACE, (ground - 2) / 2), (0.7, 0.8, -ground - 2), trim)
    for k in range(FLOORS + 1):
        shape.box((0, FACE + 0.05, _floor_z(k) + 2.75), (2 * HALF, 0.5, 0.28), trim)
    for x, y in ((x, y) for x in (-HALF, HALF) for y in (FACE - 0.6, FACE - DEEP + 0.6)):
        shape.tube([(x, y, TOP), (x, y, TOP + 4), (x, y, TOP + 7.5)], [0.75, 0.65, 0.05], trim, sides=8)
    shape.tube([(0, FACE - DEEP / 2, TOP), (0, FACE - DEEP / 2, TOP + 3), (0, FACE - DEEP / 2, TOP + 15)], [5.4, 5.0, 0.05], stone, sides=4)
    return shape.obj("landing_tower")


def _windows(k, trim):
    """One floor's windows, with light of its own that can go out."""
    light, shape, z = kit.mat(WARM, glow=1.0, key=f"tower_{k}"), Build(), _floor_z(k)
    for x in COLUMNS:
        lit = (round(x * 10) * 7 + k * 13) % 10 > 2
        shape.box((x, FACE + 0.02, z + 1.05), (1.0, 0.08, 2.1), light if lit else kit.mat("#14162A", rough=0.15))
        for dx in (-0.58, 0.58):
            shape.box((x + dx, FACE + 0.06, z + 1.05), (0.16, 0.22, 2.3), trim)
        shape.box((x, FACE + 0.07, z + 1.05), (0.07, 0.07, 2.1), trim)
        for dz in (0.7, 1.45):
            shape.box((x, FACE + 0.07, z + dz), (1.0, 0.07, 0.07), trim)
        shape.box((x, FACE + 0.1, z - 0.06), (1.4, 0.36, 0.14), trim)
    shape.obj("landing_floorlight")
    return light


class Tower:
    """Its floors are numbered from the top."""

    def __init__(self, ground):
        stone, trim = finish.plaster("#4E4858"), finish.plaster("#6A6270")
        _wall(stone, trim, ground)
        self._lights = [_windows(k, trim) for k in range(FLOORS)]

    def show(self, dark, flash):
        """dark: 0 all lit to 1 all out, from the street up. flash: how much brighter for a moment."""
        for k, light in enumerate(self._lights):
            left = min(max((1 - dark) * FLOORS - k, 0.0), 1.0)
            kit.glow_level(light, (1.1 + 0.35 * ((k * 7) % 3) + 5 * flash) * left)
