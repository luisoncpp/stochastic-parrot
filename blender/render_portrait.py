"""His portrait in tones, which the banners of H6 are printed from: blender -b --factory-startup -P render_portrait.py. Overwrites assets/film/portrait.png."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import bpy  # noqa: E402
import stochastic  # noqa: E402
from film.Private import kit  # noqa: E402
from film.Private.build import Build  # noqa: E402
from film.Private.stage import Stage  # noqa: E402
from mathutils import Vector  # noqa: E402

stage = Stage((stochastic.Bird, stochastic.Pose, stochastic.POSES))
stage.air("#FFFFFF", 0.32)
Build().poly([(-3, 1.5, -3), (3, 1.5, -3), (3, 1.5, 3), (-3, 1.5, 3)], kit.mat("#FFFFFF", glow=1.0)).obj("paper")
stage.bird(0, base="king", dark=0.7, crest=-1.0, eye=0.9, brow=1.0, yaw=0.5, head_yaw=-0.12, head_pitch=0.02)
face = Vector((0, 0, 0.38))
kit.lamp("AREA", (face + Vector((-0.8, -0.8, 0.7)), face), (5, "#FFFFFF", 0.4))
kit.lamp("AREA", (face + Vector((0.9, 0.2, 0.3)), face), (2.5, "#FFFFFF", 0.3))
stage.cam((0, -1.6, 0.4), (0.012, 0, 0.405), 170)
scene = bpy.context.scene
scene.render.engine, scene.eevee.taa_render_samples = "BLENDER_EEVEE", 32
scene.render.resolution_x, scene.render.resolution_y = 600, 1040
scene.view_settings.view_transform, scene.render.image_settings.color_mode = "Standard", "BW"
scene.render.filepath = os.path.join(os.path.dirname(HERE), "assets", "film", "portrait.png")
bpy.ops.render.render(write_still=True)
