"""The video's thumbnail: harmless Stochastic on the bench at the slate, and the shadow he throws on it is the king he becomes.

blender -b --factory-startup -P render_thumbnail.py -- <out.png> [width] [samples] [cycles|eevee]
The title is chalked on the slate: render its picture first (`npx remotion still src/index.ts ThumbnailBoard
../blender/textures/thumbnail/title.png --overwrite` from video/). The shadow is a second bird, crowned with its wings open,
which the camera, the bounce light and every lamp but one ignore.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import bpy  # noqa: E402
import stochastic  # noqa: E402
from film.Private import kit, room, writing  # noqa: E402
from film.Private.stage import Stage  # noqa: E402
from mathutils import Vector  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(ARGS[0]) if ARGS else os.path.join(os.path.dirname(HERE), "assets", "thumbnail", "thumbnail.png")
WIDTH = int(ARGS[1]) if len(ARGS) > 1 else 1920
SAMPLES = int(ARGS[2]) if len(ARGS) > 2 else 256
ENGINE = ARGS[3] if len(ARGS) > 3 else "cycles"

with open(os.path.join(os.path.dirname(HERE), "video", "src", "thumbnail", "patch.json"), encoding="utf-8") as source:
    PATCH = json.load(source)
TITLE = os.path.join(HERE, "textures", "thumbnail", "title.png")

FEET = Vector((-0.42, 4.62, writing.BENCH))  # on the bench, in front of the slate (y = 5)
YAW = -0.55                                  # turned a little toward the title
FACE = FEET + Vector((0, -0.05, 0.3))
DIM = 0.18                                   # what is left of the hall's own lamps


def collection(name, roots, state):
    """Every part of these birds, in a collection that light linking names. state: INCLUDE or EXCLUDE."""
    group = bpy.data.collections.new(name)
    for root in roots:
        for part in root.children_recursive:
            group.objects.link(part)
    for link in group.collection_objects:
        link.light_linking.link_state = state
    return group


def unseen(root):
    """Seen by nothing but shadows."""
    for part in root.children_recursive:
        part.visible_camera = part.visible_diffuse = part.visible_glossy = False
        part.visible_transmission = part.visible_volume_scatter = False


def birds(stage):
    """The meek one we see, and the king whose shadow he throws: same feet, same place."""
    meek = stage.bird(0, named="meek", base="meek", at=FEET, yaw=YAW, dark=0.0, brow=0.0, eye=1.0, crest=0.5,
                      head_yaw=-0.12, head_pitch=-0.06, head_tilt=0.1, breath=0.6, tail_lift=0.1)
    king = stage.bird(0, named="king", base="king", at=FEET, yaw=-0.5, scale=1.25, dark=1.0, fold=0.55, crest=-1.0,
                      posture=1.0, head_yaw=-1.0, head_pitch=0.05, eye=0.7, tail_lift=0.1)
    unseen(king)
    return meek, king


def lamps(meek, king):
    """The hall dimmed; a low warm lamp that throws only the king's shadow; a key and a rim for the bird alone."""
    hall = [thing for thing in bpy.context.scene.objects if thing.type == "LIGHT"]
    ignore_king = collection("ignore king", [king], "EXCLUDE")
    for lamp in hall:
        lamp.data.energy *= DIM
        lamp.light_linking.blocker_collection = ignore_king
    cast = kit.lamp("SPOT", (FEET + Vector((-0.66, -1.1, 0.02)), FACE + Vector((-0.4, 0.3, 0.2))), (110, "#FFE0BC", 84))
    cast.data.shadow_soft_size, cast.data.spot_blend = 0.01, 0.75
    cast.light_linking.receiver_collection = collection("spared", [meek, king], "EXCLUDE")
    cast.light_linking.blocker_collection = collection("only king", [meek], "EXCLUDE")
    alone = collection("him", [meek], "INCLUDE")
    for spot, look in (((-0.5, -0.6, -0.12), (14, "#FFD3A0", 0.3)), ((0.45, 0.35, 0.25), (16, "#8FA4FF", 0.25))):
        lamp = kit.lamp("AREA", (FACE + Vector(spot), FACE), look)
        lamp.light_linking.receiver_collection = alone
        lamp.light_linking.blocker_collection = ignore_king


def configure(scene):
    scene.render.resolution_x, scene.render.resolution_y = WIDTH, WIDTH * 9 // 16
    scene.view_settings.view_transform, scene.view_settings.look = "AgX", "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.35
    scene.render.image_settings.file_format = "PNG"
    if ENGINE == "eevee":
        scene.render.engine, scene.eevee.taa_render_samples, scene.eevee.use_raytracing = "BLENDER_EEVEE", SAMPLES, True
        return
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising = SAMPLES, True
    preferences = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA"):
        try:
            preferences.compute_device_type = kind
        except TypeError:
            continue
        preferences.get_devices()
        for device in preferences.devices:
            device.use = True
        scene.cycles.device = "GPU"
        return


stage = Stage((stochastic.Bird, stochastic.Pose, stochastic.POSES))
room.hall(stage, "dusk", room.Chalked(TITLE, tuple(PATCH["low"]), tuple(PATCH["size"])))
writing.bench()
meek, king = birds(stage)
lamps(meek, king)
stage.cam(FEET + Vector((-0.26, -1.15, 0.15)), FEET + Vector((-0.4, 0.3, 0.41)), 27, focus=FACE, fstop=5.6)
configure(stage.scene)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
stage.scene.render.filepath = OUT
bpy.ops.render.render(write_still=True)
