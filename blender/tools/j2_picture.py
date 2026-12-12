"""The broadcast picture of J2: him on the rim, and B8's box drawn round him in 16 steps. blender -b --factory-startup -P tools/j2_picture.py"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import stochastic  # noqa: E402
from film.Private import kit, pictures, stage  # noqa: E402
from render_settings import configure  # noqa: E402

BOX, THICK = (225, 30, 415, 332), 5                # left, low, right, high, in pixels of 640 x 360


def photograph(path):
    s = stage.Stage((stochastic.Bird, stochastic.Pose, stochastic.POSES))
    s.air("#232A55", 0.6)
    s.bird(187.5, base="upright", at=(0, 0, 0), yaw=0.35, dark=1.0, posture=0.8, crest=0.6, eye=0.7)
    for spot, watts, code in (((0.6, -1.2, 0.9), 14, "#FFE2BC"), ((-0.7, 0.5, 0.7), 12, "#8FA6FF"), ((0.6, 0.7, 0.5), 10, "#FFB060")):
        kit.lamp("AREA", (spot, (0, 0, 0.28)), (watts, code, 0.4))
    s.cam((0, -1.6, 0.42), (0, 0, 0.235), 80)
    configure(s.scene, 640, 16)
    s.scene.render.image_settings.file_format, s.scene.render.filepath = "PNG", path
    bpy.ops.render.render(write_still=True)


def strokes(pixels, step):
    """As B8's: down the left side, along the bottom, up the right side, back along the top."""
    left, low, right, high = BOX
    for k in range(4):
        share = min(max(step / 4 - k, 0), 1)
        wide, tall = int((right - left) * share), int((high - low) * share)
        if not share:
            continue
        area = ((high - tall, high, left), (low, low, left, left + wide), (low, low + tall, right), (high, high, right - wide, right))[k]
        rows, columns = (slice(area[0], area[1]), slice(area[2], area[2] + THICK)) if k % 2 == 0 else (slice(area[0], area[0] + THICK), slice(area[2], area[3]))
        pixels[rows, columns, :3] = (1.0, 0.93, 0.8)


folder = pictures.path_of("j2_box")
os.makedirs(folder, exist_ok=True)
still = os.path.join(folder, "00.png")
photograph(still)
source = bpy.data.images.load(still)
pixels = np.array(source.pixels[:], dtype=np.float32).reshape(360, 640, 4)
for step in range(1, 17):
    made = pixels.copy()
    strokes(made, step)
    image = bpy.data.images.new(f"step{step}", 640, 360)
    image.pixels = made.ravel()
    image.filepath_raw, image.file_format = os.path.join(folder, f"{step:02d}.png"), "PNG"
    image.save()
