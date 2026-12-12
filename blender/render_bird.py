"""Renders look stills of the bird. Never overwrites an existing image.

blender -b --factory-startup -P blender/render_bird.py -- <out dir> [engine] [width] [samples] [name prefix ...]
"""

import dataclasses
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import bpy  # noqa: E402

import bird_studio  # noqa: E402
import stochastic  # noqa: E402


def use_gpu():
    preferences = bpy.context.preferences.addons["cycles"].preferences
    preferences.compute_device_type = "OPTIX"
    preferences.get_devices()
    for device in preferences.devices:
        device.use = device.type == "OPTIX"


def configure(scene, engine, size):
    width, samples = size
    scene.render.engine = "CYCLES" if engine == "cycles" else "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = width, width * 9 // 16
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    if engine == "cycles":
        use_gpu()
        scene.cycles.device, scene.cycles.samples, scene.cycles.use_denoising = "GPU", samples, True
        return
    scene.eevee.taa_render_samples = samples
    scene.eevee.use_raytracing = True


def pose_of(still):
    return dataclasses.replace(stochastic.POSES[still.pose], **dict(still.changes))


def render(name, out, options):
    path = os.path.join(out, name + ".png")
    if os.path.exists(path):
        print("exists, skipped:", path)
        return
    still = bird_studio.STILLS[name]
    scene = bird_studio.prepare(still, lambda: stochastic.Bird(pose_of(still)))
    configure(scene, *options)
    scene.render.filepath = path
    started = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"STILL {name} {time.time() - started:.1f} s")


def main():
    out, engine, width, samples, *wanted = sys.argv[sys.argv.index("--") + 1:]
    os.makedirs(out, exist_ok=True)
    for name in bird_studio.STILLS:
        if not wanted or name.startswith(tuple(wanted)):
            render(name, out, (engine, (int(width), int(samples))))


main()
