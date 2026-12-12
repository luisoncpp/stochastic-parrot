"""The film's shots. Public interface: SHOTS, and open_shot(), which builds one and returns a function of the frame."""

from .Private import registry as _registry
from .Private.clock import FPS
from .Private.stage import Stage as _Stage
from .Private import (  # noqa: F401  importing registers the shots
    shots_a, shots_a2, shots_b, shots_b2, shots_b3, shots_b4, shots_c, shots_c2, shots_d1, shots_d2, shots_d3, shots_d4,
    shots_v2_tag, shots_v2_f1, shots_v2_f2, shots_v2_f3, shots_v2_f4, shots_v2_f5, shots_v2_f7, shots_v2_f8,
    shots_g1, shots_g2, shots_g3, shots_h1, shots_h2, shots_h3, shots_h4, shots_h5, shots_h6, shots_h7, shots_h8, shots_i, shots_i1, shots_i2, shots_i3, shots_i4, shots_i5, shots_i6, shots_i8,
    shots_j1, shots_j2, shots_j3, shots_j4, shots_k1, shots_k2_earth, shots_k3, shots_k4, shots_k5, shots_k6, shots_k7, shots_k8,
    shots_l1, shots_l2, shots_l3, shots_l4,
)

__all__ = ["FPS", "SHOTS", "open_shot"]

SHOTS = _registry.SHOTS  # name: (first frame, frame after the last, builder), in film order


def open_shot(name, bird_maker):
    """Empties the Blender file, builds the shot, and returns (scene, show).

    show(frame) moves everything, whole frames or not. show.samples(frame) is how many shutter samples the frame needs.
    """
    stage = _Stage(bird_maker)
    show = SHOTS[name][2](stage)
    blur = getattr(show, "blur", ())

    def at(frame):
        show(frame / FPS)
    at.samples = lambda frame: max((n for a, b, n in blur if a <= frame / FPS <= b), default=1)
    return stage.scene, at
