"""What the bird is made of: feathers, swept solids and balls. Plain data, no bpy."""

from dataclasses import dataclass, field, replace

import numpy as np

from . import vec


@dataclass(frozen=True)
class Feather:
    kind: str           # id of a path in feathers.svg
    tone: str           # key of palette.TONES
    root: np.ndarray
    along: np.ndarray
    up: np.ndarray      # the outer face
    length: float
    width: float
    curl: float = 0.0   # radians over the length, positive bends towards `up`
    arch: float = 0.12  # height of the cross-section, as a share of the half width
    flip: bool = False  # swaps the leading and trailing vanes
    floor: float = 0.003  # no point of it goes lower: the floor under his feet

    def mirrored(self):
        return replace(self, root=vec.mirror(self.root), along=vec.mirror(self.along), up=vec.mirror(self.up),
                       flip=not self.flip)


@dataclass(frozen=True)
class Sweep:
    """Elliptical rings along a line of centres."""
    name: str
    material: str
    centres: np.ndarray
    radii: np.ndarray   # one (side, front) pair per centre
    side: np.ndarray = field(default_factory=lambda: vec.X.copy())  # one for all, or one per centre

    def mirrored(self):
        return replace(self, name=self.name + "_r", centres=vec.mirror(self.centres), side=vec.mirror(self.side))


@dataclass(frozen=True)
class Ball:
    name: str
    material: str
    centre: np.ndarray
    axes: np.ndarray    # columns are the half axes


@dataclass(frozen=True)
class Shell:
    """Any other mesh."""
    name: str
    material: str
    points: np.ndarray
    faces: np.ndarray


def both_sides(parts):
    return [*parts, *(part.mirrored() for part in parts)]
