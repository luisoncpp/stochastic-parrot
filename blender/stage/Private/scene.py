"""bpy helpers for grey blocking: flat boxes, keyed objects, a keyed camera and Workbench settings."""

import bpy
from mathutils import Matrix

COLORS = {
    "tower": (0.1, 0.105, 0.16), "window": (0.16, 0.18, 0.3), "block_0": (0.06, 0.065, 0.11),
    "block_1": (0.075, 0.08, 0.13), "block_2": (0.095, 0.1, 0.16), "roof": (0.2, 0.2, 0.24),
    "ground": (0.05, 0.05, 0.08), "lit_room": (0.6, 0.38, 0.12), "professor": (0.32, 0.22, 0.14),
    "panel": (0.85, 0.8, 0.68), "skin": (0.9, 0.62, 0.45), "desk": (0.35, 0.2, 0.12), "prop": (0.95, 0.95, 0.95),
    "alarm": (0.9, 0.15, 0.25), "drone": (0.06, 0.05, 0.085), "drone_dark": (0.03, 0.025, 0.045),
    "rotor": (0.1, 0.085, 0.14),
    "lens": (1.0, 0.55, 0.1), "moon": (0.95, 0.9, 0.75), "swarm_body": (0.02, 0.017, 0.03), "drone_light": (1.0, 0.5, 0.15),
}
SKY = (0.06, 0.08, 0.2)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def add(name, data, color):
    thing = bpy.data.objects.new(name, data)
    thing.color = (*COLORS[color], 1.0)
    bpy.context.scene.collection.objects.link(thing)
    return thing


def box_mesh(size):
    x, y, z = (s / 2 for s in size)
    corners = [(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    mesh = bpy.data.meshes.new("box")
    mesh.from_pydata(corners, [], faces)
    return mesh


def add_box(name, corners, color):
    low, high = corners
    thing = add(name, box_mesh(tuple(float(b - a) for a, b in zip(low, high))), color)
    thing.location = [float(a + b) / 2 for a, b in zip(low, high)]
    return thing


def key_location(thing, path, frames):
    for frame in frames:
        thing.location = [float(v) for v in path(frame)]
        thing.keyframe_insert("location", frame=frame)


def add_camera(take, frames):
    data = bpy.data.cameras.new("camera")
    data.sensor_width, data.clip_start, data.clip_end = take.SENSOR_WIDTH_MM, 0.05, 5000.0
    thing = bpy.data.objects.new("camera", data)
    thing.rotation_mode = "QUATERNION"
    bpy.context.scene.collection.objects.link(thing)
    bpy.context.scene.camera = thing
    key_location(thing, take.camera_position, frames)
    previous = None
    for frame in frames:
        turn = Matrix(take.camera_axes(frame).tolist()).to_quaternion()
        if previous is not None:
            turn.make_compatible(previous)
        previous = turn
        thing.rotation_quaternion, data.lens = turn, take.lens_mm(frame)
        thing.keyframe_insert("rotation_quaternion", frame=frame)
        data.keyframe_insert("lens", frame=frame)


def configure(scene, frames):
    scene.frame_start, scene.frame_end = frames[0], frames[-1]
    scene.render.fps = 24
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "FLAT"
    scene.display.shading.show_object_outline = True
    scene.display.shading.object_outline_color = (0.01, 0.01, 0.02)
    scene.display.shading.color_type = "OBJECT"
    scene.display.shading.show_specular_highlight = False
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("sky")
    scene.world.color = SKY
    scene.render.image_settings.file_format = "PNG"
