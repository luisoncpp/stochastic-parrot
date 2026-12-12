"""Renders chosen frames of chosen shots, fast: blender -b --factory-startup -P tools/stills.py -- <abs out dir> <width> B1:332,348 B2:420

"all" instead of shots only opens every shot and shows its middle frame, without rendering: what still builds?
"""

import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.dont_write_bytecode = True

import bpy  # noqa: E402

import film  # noqa: E402
import stochastic  # noqa: E402
from render_settings import configure  # noqa: E402

MAKER = (stochastic.Bird, stochastic.Pose, stochastic.POSES)


def open_all():
    for name, (first, end, _) in film.SHOTS.items():
        try:
            film.open_shot(name, MAKER)[1]((first + end) // 2)
            print("OPEN", name, flush=True)
        except Exception:
            print("BROKEN", name, traceback.format_exc(), flush=True)


def render(spec, out, width):
    name, _, frames = spec.partition(":")
    scene, show = film.open_shot(name, MAKER)
    configure(scene, width, 16)
    for frame in frames.split(","):
        show(float(frame))
        scene.render.filepath = os.path.join(out, f"{int(float(frame)):05d}.jpg")
        bpy.ops.render.render(write_still=True)


args = sys.argv[sys.argv.index("--") + 1:]
if args == ["all"]:
    open_all()
else:
    for shot in args[2:]:
        render(shot, args[0], int(args[1]))
