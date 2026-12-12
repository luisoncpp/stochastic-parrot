"""Swarm report for the drone take. Run from blender/: python stats.py"""

import numpy as np

import drone_take as take
from song_clock import FPS

WATCHED = (3106, 3110, 3122, 3134, 3146, 3158, 3190)


def peak_speeds():
    paths = np.array([take.swarm_positions(f) for f in range(take.BEATS["LIFT_OFF"], take.END)])
    return (np.linalg.norm(np.diff(paths, axis=0), axis=2) * FPS).max(axis=0)


if __name__ == "__main__":
    peaks = peak_speeds()
    for name, (part, _) in take.SWARMS.items():
        speeds = peaks[part]
        print(f"{name}: {len(speeds)} drones, peak speed median {np.median(speeds):.0f} max {speeds.max():.0f} m/s, over 100: {(speeds > 100).sum()}")
    for frame in WATCHED:
        pixels = take.drone_pixels(frame)
        near = np.linalg.norm(take.swarm_positions(frame) - take.camera_position(frame), axis=1).min()
        print(f"f{frame}: roofs shown, launched {take.roofs_launched(frame)}; {len(pixels)} in frame, over 12 px {(pixels > 12).sum()}, over 40 px {(pixels > 40).sum()}; nearest {near:.1f} m; over the lit moon {take.drones_over_open_moon(frame)}")
