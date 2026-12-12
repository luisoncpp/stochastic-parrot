"""The channel's avatar: one of the experts posing for a photo, head and shoulders, on a studio backdrop.

blender -b --factory-startup -P render_avatar.py -- <out.png> [look] [size]
look: the panel's index (0-5, default 1) or "chief". Square, the face centred for YouTube's round crop.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import bpy  # noqa: E402
import stochastic  # noqa: E402
from film.Private import kit, people  # noqa: E402
from film.Private.build import Build  # noqa: E402
from film.Private.stage import Stage  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGS[0] if ARGS else os.path.join(os.path.dirname(HERE), "assets", "channel", "avatar.png")
LOOK = ARGS[1] if len(ARGS) > 1 else "1"   # B4's newspaper reader: black swept hair, blue tie
SIZE = int(ARGS[2]) if len(ARGS) > 2 else 1600
TURN = 0.5   # the body three quarters to the lens; the head turns back to it


def backdrop():
    """A painted portrait backdrop, far enough behind to fall out of focus, lit brighter behind the head."""
    Build().box((0, 1.8, 1.5), (8, 0.02, 5), kit.mat("#3E4C5E", rough=0.9)).obj("backdrop")
    kit.lamp("AREA", ((0, 1.2, 1.4), (0, 1.8, 1.5)), (30, "#C8D8EC", 1.2))


stage = Stage((stochastic.Bird, stochastic.Pose, stochastic.POSES))
stage.air("#20242C", 0.3)
backdrop()
sitter = people.Person(LOOK if LOOK == "chief" else int(LOOK), "stand")
height = sitter.style.height
face = (0.0, 0.0, 1.5 * height)
sitter.put((0, 0, sitter.drop * height), yaw=TURN)
sitter.look(-TURN * 0.85, 0.03, -0.05).glance(-0.1, 0.0).mood(0.25, 0.9).speak(0)
sitter.arm(0, 0.15, 0.05).arm(1, 0.15, 0.05)
kit.lamp("AREA", ((-0.9, -1.3, 2.0 * height), face), (70, "#FFF0DC", 1.0))
kit.lamp("AREA", ((1.2, -1.0, 1.5 * height), face), (14, "#DCE6FF", 1.2))
kit.lamp("AREA", ((0.7, 0.8, 2.1 * height), face), (35, "#FFFFFF", 0.4))
stage.cam((0.08, -2.25, 1.52 * height), (0.03, 0.0, 1.45 * height), 70, focus=face, fstop=2.0)
scene = bpy.context.scene
scene.render.engine, scene.eevee.taa_render_samples, scene.eevee.use_raytracing = "BLENDER_EEVEE", 64, True
scene.render.resolution_x = scene.render.resolution_y = SIZE
scene.view_settings.view_transform, scene.view_settings.look = "AgX", "AgX - Medium High Contrast"
scene.render.filepath = OUT
bpy.ops.render.render(write_still=True)
