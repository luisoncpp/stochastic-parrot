"""Look stills and a motion test of the bird. Public interface: STILLS, prepare(), and Clip, the C4 motion test."""

import bpy
from mathutils import Vector

from .Private import c4_test as _c4_test
from .Private.sets import SETS as _SETS
from .Private.shots import STILLS

__all__ = ["STILLS", "Clip", "prepare"]


def _aim(camera, view):
    camera.location, target, camera.data.lens = view
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()


def _add_camera(view):
    data = bpy.data.cameras.new("camera")
    data.sensor_width, data.clip_start = 36, 0.02
    thing = bpy.data.objects.new("camera", data)
    bpy.context.scene.collection.objects.link(thing)
    bpy.context.scene.camera = thing
    _aim(thing, view)


def prepare(still, build_bird):
    """Empties the file, then adds the room, the bird (a callable) and the camera."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _SETS[still.room]()
    build_bird()
    _add_camera((still.eye, still.target, still.lens))
    return bpy.context.scene


class Clip:
    """The C4 motion test in the night room."""

    START, END = _c4_test.START, _c4_test.END

    def __init__(self, build_bird):
        """build_bird takes the first frame's pose fields and returns something with a pose() method."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        _SETS["night"]()
        self._bird = build_bird(_c4_test.pose_fields(self.START))
        _add_camera(_c4_test.camera(self.START))
        self.scene = bpy.context.scene

    def show(self, frame, make_pose):
        """Puts the bird and the camera where they are on a film frame."""
        self._bird.pose(make_pose(**_c4_test.pose_fields(frame)))
        _aim(self.scene.camera, _c4_test.camera(frame))
