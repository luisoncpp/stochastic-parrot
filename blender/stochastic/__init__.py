"""Stochastic, the parrot. Public interface: a Pose, the named POSES, anatomy as plain data, where the chalk's tip,
the claw's grasp and the held ribbon are, and Bird in Blender. All in the model's metres: SCALE turns them into the film's."""

from .Private import anatomy as _anatomy
from .Private.pose import POSES, SCALE, Pose

__all__ = ["POSES", "SCALE", "Pose", "anatomy", "chalk_tip", "grasp", "pinch", "ribbon_spot", "Bird"]

anatomy = _anatomy.assemble
chalk_tip, grasp, pinch, ribbon_spot = _anatomy.chalk_tip, _anatomy.grasp, _anatomy.pinch, _anatomy.ribbon_spot


def __getattr__(name):
    """Bird needs bpy, so it loads only when asked for, inside Blender."""
    if name != "Bird":
        raise AttributeError(name)
    from .Private.bird import Bird
    return Bird
