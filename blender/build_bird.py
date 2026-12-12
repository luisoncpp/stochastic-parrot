"""Builds blender/scenes/stochastic.blend to orbit by hand: blender -b --factory-startup -P blender/build_bird.py"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import bpy  # noqa: E402

import bird_studio  # noqa: E402
import stochastic  # noqa: E402

os.makedirs(os.path.join(HERE, "scenes"), exist_ok=True)
still = bird_studio.STILLS["02_upright_daylight"]
bird_studio.prepare(still, lambda: stochastic.Bird(stochastic.POSES[still.pose]))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "scenes", "stochastic.blend"))
