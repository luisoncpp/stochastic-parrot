"""The bird drawn by drones, every one a lamp on his outline: he moves, they move. Public interface: Likeness, its tones, Flock, and where the points are."""

from .Private import drawn, flock

__all__ = ["Flock", "Likeness", "TONES", "cloud_of", "placed"]

Likeness, Flock = drawn.Likeness, flock.Flock
TONES, cloud_of, placed = flock.TONES, flock.cloud_of, flock.placed
