"""The stage a shot is built on: an empty file, a camera, birds, and helpers to move things."""

import math

import bpy
import stochastic
from mathutils import Matrix, Vector

from . import kit
from .clock import darkness, wobble

PLACE = {"named": "main", "at": (0, 0, 0), "yaw": 0.0, "scale": 1.0, "lean": 0.0, "roll": 0.0}


def polar(radius, degrees, z=0.0):
    return (radius * math.cos(math.radians(degrees)), radius * math.sin(math.radians(degrees)), z)


class Stage:
    def __init__(self, bird_maker):
        """bird_maker: (Bird class, Pose class, POSES)."""
        self._maker, self._birds = bird_maker, {}
        bpy.ops.wm.read_factory_settings(use_empty=True)
        kit.forget()
        self.scene = bpy.context.scene
        data = bpy.data.cameras.new("camera")
        data.sensor_width, data.clip_start, data.clip_end = 36, 0.02, 6000
        self.camera = kit.add(data)
        self.scene.camera = self.camera
        self._air = bpy.data.worlds.new("air")
        self.scene.world = self._air

    def air(self, code, strength=1.0):
        background = next(n for n in self._air.node_tree.nodes if n.type == "BACKGROUND")
        background.inputs[0].default_value = (*kit.rgb(code), 1)
        background.inputs[1].default_value = strength

    def cam(self, eye, target, lens, **how):
        """how: focus (a point), fstop, roll (radians), shake (metres), t (for the shake)."""
        data, t, shake = self.camera.data, how.get("t", 0.0), how.get("shake", 0.0)
        offset = Vector((wobble(t * 19, 1), wobble(t * 23, 4), wobble(t * 21, 7))) * shake
        eye, target = Vector(eye) + offset, Vector(target) + offset * 0.5
        turn = (target - eye).to_track_quat("-Z", "Y").to_matrix() @ Matrix.Rotation(how.get("roll", 0.0), 3, "Z")
        self.camera.matrix_world = Matrix.Translation(eye) @ turn.to_4x4()
        data.lens = lens
        data.dof.use_dof = "focus" in how
        if "focus" in how:
            depth = (Vector(how["focus"]) - eye).dot((target - eye).normalized())
            data.dof.focus_distance, data.dof.aperture_fstop = max(depth, 0.05), how.get("fstop", 2.0)

    def bird(self, t, **how):
        """Places and poses a bird. how: any of PLACE, base (a POSES name), any Pose field."""
        place = {key: how.pop(key, value) for key, value in PLACE.items()}
        _, make_pose, named_poses = self._maker
        fields = vars(named_poses[how.pop("base", "upright")]) | {"dark": darkness(t), "breath": 0.5} | how
        pose = make_pose(**fields)
        if place["named"] not in self._birds:
            self._birds[place["named"]] = [*self._hatch(pose), pose]
        record = self._birds[place["named"]]
        if record[2] != pose:
            record[0].pose(pose)
            record[2] = pose
        root = record[1]
        root.location, root.scale = place["at"], [place["scale"] * stochastic.SCALE] * 3
        spin = Matrix.Rotation(place["yaw"], 3, "Z") @ Matrix.Rotation(place["lean"], 3, "X")
        root.rotation_euler = (spin @ Matrix.Rotation(place["roll"], 3, "Y")).to_euler()
        return root

    def _hatch(self, pose):
        before = set(bpy.data.objects)
        rig = self._maker[0](pose)
        children = set(bpy.data.objects) - before
        root = kit.add(None)
        for thing in children:
            if thing.parent is None:
                thing.parent = root
        return rig, root

    def put(self, thing, at=None, **how):
        """how: turn (euler), scale (number or tuple), shown."""
        if at is not None:
            thing.location = at
        if "turn" in how:
            thing.rotation_euler = how["turn"]
        if "scale" in how:
            size = how["scale"]
            thing.scale = size if isinstance(size, (tuple, list)) else [max(size, 1e-4)] * 3
        if "shown" in how:
            thing.hide_render = not how["shown"]
