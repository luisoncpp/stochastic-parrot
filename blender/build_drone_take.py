"""Builds blender/scenes/drone_take.blend: blender -b --factory-startup -P blender/build_drone_take.py"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import drone_take  # noqa: E402
import stage  # noqa: E402

os.makedirs(os.path.join(HERE, "scenes"), exist_ok=True)
stage.build(drone_take, os.path.join(HERE, "scenes", "drone_take.blend"))
