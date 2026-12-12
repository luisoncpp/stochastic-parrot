"""Renders the bird's C4 motion test as film frames, in EEVEE. Skips frames that exist, so it can resume.

blender -b --factory-startup -P blender/render_bird_clip.py -- <frames dir> [width] [first] [end]
"""

import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import bpy  # noqa: E402

import bird_studio  # noqa: E402
import stochastic  # noqa: E402


def configure(scene, width):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = width, width * 9 // 16
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.eevee.taa_render_samples = 24
    scene.eevee.use_raytracing = True


def main():
    out, *numbers = sys.argv[sys.argv.index("--") + 1:]
    width, first, end = [*map(int, numbers), *(1280, bird_studio.Clip.START, bird_studio.Clip.END)[len(numbers):]]
    os.makedirs(out, exist_ok=True)
    clip = bird_studio.Clip(lambda fields: stochastic.Bird(stochastic.Pose(**fields)))
    configure(clip.scene, width)
    started = time.time()
    for frame in range(first, end):
        path = os.path.join(out, f"{frame:04d}.png")
        if os.path.exists(path):
            continue
        clip.show(frame, stochastic.Pose)
        clip.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
    print(f"CLIP {first}-{end} {time.time() - started:.0f} s")


main()
