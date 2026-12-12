"""The parliament. Public interface: Chamber(stage), the room full of members; TOP, the height of the rostrum's desk; his seal and its wax.

The floor's centre is the origin and the rostrum's desk stands on it. The tiers climb toward +Y. Members look at the desk.
"""

from .Private.chamber import Chamber
from .Private.crest import SIZE
from .Private.rostrum import TOP
from .Private.seal import FACE, LEAN, NECK, WAX, seal, shade, wax

__all__ = ["Chamber", "FACE", "LEAN", "NECK", "SIZE", "TOP", "WAX", "seal", "shade", "wax"]
