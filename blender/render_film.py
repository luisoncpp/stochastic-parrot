"""Renders film frames in EEVEE as JPEG. Skips frames that exist, so it can resume and run in parallel on different shots.

blender -b --factory-startup -P blender/render_film.py -- <frames dir> <width> <samples> <shots|all> [step|mid|draft]
shots: comma list of names. step: every nth frame, default 1. "mid": stills at 20, 60 and 95 % of each shot only.
"draft": every frame without motion blur. Iterate with it at 960 wide and 8 samples; blur and full size are for the final render.
"""

import os
import subprocess
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import bpy  # noqa: E402

import film  # noqa: E402
import stochastic  # noqa: E402
from render_settings import configure  # noqa: E402

MAKER = (stochastic.Bird, stochastic.Pose, stochastic.POSES)


SHUTTER = 0.5  # how much of the frame the shutter is open


def shoot(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def render(show, frame, path):
    count = show.samples(frame)
    if count == 1:
        show(frame)
        return shoot(path)
    scene = bpy.context.scene
    full, parts = scene.eevee.taa_render_samples, [f"{path}.{k}.png" for k in range(count)]
    scene.eevee.taa_render_samples, scene.render.image_settings.file_format = max(full // 2, 8), "PNG"
    for k, part in enumerate(parts):
        show(frame + SHUTTER * (k / count - 0.5))
        shoot(part)
    scene.eevee.taa_render_samples, scene.render.image_settings.file_format = full, "JPEG"
    average(parts, path)


def average(parts, path):
    """Joins shutter samples into one frame, then deletes them."""
    inputs = [word for part in parts for word in ("-i", part)]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", f"mix=inputs={len(parts)}", "-frames:v", "1", "-q:v", "2", path], check=True)
    for part in parts:
        os.remove(part)


def frames_of(name, mode):
    first, end, _ = film.SHOTS[name]
    if mode == "mid":
        return [first + int((end - 1 - first) * share) for share in (0.2, 0.6, 0.95)]
    return range(first, end, 1 if mode == "draft" else int(mode))


def render_shot(name, job):
    """job: (out dir, width, samples, mode)."""
    out, width, samples, mode = job
    prefix = f"{name}_" if mode == "mid" else ""
    todo = [(f, os.path.join(out, f"{prefix}{f:05d}.jpg")) for f in frames_of(name, mode)]
    todo = [(f, path) for f, path in todo if not os.path.exists(path)]
    if not todo:
        return
    started = time.time()
    scene, show = film.open_shot(name, MAKER)
    configure(scene, width, samples)
    if mode == "draft":
        show.samples = lambda frame: 1
    for frame, path in todo:
        render(show, frame, path)
    spent = time.time() - started
    print(f"SHOT {name} {len(todo)} frames {spent:.0f} s {spent / len(todo):.2f} s/frame", flush=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    out, width, samples, names = os.path.abspath(args[0]), int(args[1]), int(args[2]), args[3]
    mode = args[4] if len(args) > 4 else "1"
    os.makedirs(out, exist_ok=True)
    for name in film.SHOTS if names == "all" else names.split(","):
        try:
            render_shot(name, (out, width, samples, mode))
        except Exception:
            print(f"FAILED {name}", traceback.format_exc(), flush=True)


main()
