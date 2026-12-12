"""Renders the reflections of L3 (the professor in the pane) and L4 (the caged professor, in his eyes) into textures/finale/."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.dont_write_bytecode = True

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from film.Private import kit, l3_plan as plan, people, pictures  # noqa: E402
from film.Private.tempo5 import L3  # noqa: E402
import math  # noqa: E402


def empty(size, alpha):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit.forget()
    scene = bpy.context.scene
    scene.render.engine, scene.eevee.taa_render_samples = "BLENDER_EEVEE", 24
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.view_settings.view_transform, scene.render.film_transparent = "Standard", alpha
    scene.render.image_settings.file_format, scene.render.image_settings.color_mode = "PNG", "RGBA" if alpha else "RGB"
    scene.world = bpy.data.worlds.new("black")
    next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND").inputs[1].default_value = 0.0
    data = bpy.data.cameras.new("camera")
    data.sensor_width = 36
    scene.camera = kit.add(data)
    return scene


def aim(scene, eye, way):
    turn = Vector(way).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    scene.camera.matrix_world = Matrix.Translation(Vector(eye)) @ turn


def ghost():
    scene = empty((512, 512), False)
    chief = people.Person("chief").put(plan.CHIEF, math.pi)
    x, y, z = plan.CHIEF
    kit.lamp("AREA", ((x + 0.5, y + 0.9, 0.5), (x, y, -0.1)), (16, "#FFD9A8", 0.4))
    kit.lamp("AREA", ((x - 0.8, y + 0.2, 0.2), (x, y, -0.1)), (7, "#8FA4FF", 0.4))
    far = plan.FACE - plan.LENS[1]
    aim(scene, (plan.LENS[0], plan.FACE + far, plan.LENS[2]), (0, -1, 0))
    scene.camera.data.lens = 36 * far / (2 * plan.REACH)
    scene.camera.data.shift_y = (plan.CENTRE[1] - plan.LENS[2]) / (2 * plan.REACH)
    for k in range(plan.LAST + 1):
        t = L3 + k / 6
        tip = plan.tip(t)
        chief.look(0.0, -0.1).glance(-9 * (tip[0] - plan.CENTRE[0]), 6 * (tip[1] - plan.CENTRE[1])).mood(brow=0.35)
        scene.render.filepath = pictures.path_of("finale", "l3", f"{k:02d}.png")
        bpy.ops.render.render(write_still=True)


def caged():
    scene = empty((512, 820), True)
    chief = people.Person("chief").put((0, 0, 0), 0)
    chief.arm(0, 0.2).arm(1, 0.2)
    dark = kit.mat("#14101A", rough=0.5)
    from film.Private.build import Build
    for k in range(-4, 5):
        x = 0.16 * k
        Build().rod(((x, -0.42, 0), (x, -0.42, 2.35 - 1.1 * x * x)), 0.03, dark).obj("bar")
    for height in (0.02, 1.95):
        Build().rod(((-0.66, -0.42, height), (0.66, -0.42, height)), 0.04, dark).obj("ring")
    Build().tube([(0.66 * math.sin(a), -0.42, 1.95 + 0.42 * math.cos(a)) for a in [math.pi * (k / 12 - 0.5) for k in range(13)]], 0.04, dark).obj("dome")
    kit.lamp("AREA", ((0.6, -2.5, 2.6), (0, 0, 1.4)), (120, "#FFE6C4", 1.0))
    aim(scene, (0, -9, 1.2), (0, 1, 0))
    scene.camera.data.sensor_fit = "VERTICAL"
    scene.camera.data.sensor_height, scene.camera.data.lens = 24, 24 * 9 / 2.6
    scene.render.filepath = pictures.path_of("finale", "l4", "caged.png")
    bpy.ops.render.render(write_still=True)


ghost()
caged()
