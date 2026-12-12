"""What the Chief's glasses reflect in I3: him on his throne, beak shut (0) to wide open (7). blender -b --factory-startup -P render_echo.py. Overwrites textures/echo/."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import bpy  # noqa: E402
import stochastic  # noqa: E402
from film.Private import kit, lair  # noqa: E402
from film.Private.stage import Stage  # noqa: E402

stage = Stage((stochastic.Bird, stochastic.Pose, stochastic.POSES))
set_ = lair.Lair(stage, door=False)
set_.eyes()
kit.lamp("AREA", ((0.5, 1.0, 1.9), (0, 0, 1.35)), (30, "#FFD9A8", 0.4))
stage.cam((0.0, 1.6, 1.55), (0.0, 0, 1.42), 125)
set_.key.data.energy *= 0.45
scene = bpy.context.scene
scene.render.engine, scene.eevee.taa_render_samples = "BLENDER_EEVEE", 32
scene.render.resolution_x = scene.render.resolution_y = 512
scene.view_settings.view_transform, scene.render.image_settings.file_format = "Standard", "PNG"
for k in range(8):
    set_.king(168.0, jaw=1.0 * k / 7, eye=0.62, breath=0.5, crest=0.45, head_yaw=0.62, head_pitch=-0.12 - 0.12 * k / 7)
    scene.render.filepath = os.path.join(HERE, "textures", "echo", f"{k}.png")
    bpy.ops.render.render(write_still=True)
