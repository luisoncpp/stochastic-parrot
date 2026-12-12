"""Scans rendered frames: missing, flat (blank) frames, and one-frame pops inside a shot. Needs ffmpeg and numpy.

python check_frames.py <frames dir> [planted]   "planted" corrupts a copy of the data first, to prove the scan can fail.
"""

import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WIDTH, HEIGHT, COUNT = 96, 54, 5654


def load(folder):
    command = ["ffmpeg", "-v", "error", "-start_number", "0", "-i", os.path.join(folder, "%05d.jpg"), "-vf",
               f"scale={WIDTH}:{HEIGHT},format=gray", "-f", "rawvideo", "-"]
    raw = subprocess.run(command, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, HEIGHT, WIDTH).astype(float)


def shots():
    folder, found = os.path.join(HERE, "film", "Private"), []
    for name in os.listdir(folder):
        if not name.startswith("shots_"):
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as source:
            found += re.findall(r'^@shot\("(\w+)", ([\d.]+), ([\d.]+)\)', source.read(), re.M)
    return sorted((round(float(a) * 24), round(float(b) * 24), name) for name, a, b in found)


def flat(frames):
    return [i for i, frame in enumerate(frames) if frame.std() < 1.0]


def pops(frames, span):
    """Frames that differ from both neighbours much more than the neighbours differ from each other."""
    first, end = span
    found = []
    for i in range(first + 1, min(end, len(frames)) - 1):
        before, here, after = frames[i - 1], frames[i], frames[i + 1]
        out, back = np.abs(here - before).mean(), np.abs(here - after).mean()
        if min(out, back) > 3.0 and min(out, back) > 2.5 * np.abs(after - before).mean():
            found.append(i)
    return found


def report(frames):
    print("frames:", len(frames), "of", COUNT)
    blank = flat(frames)
    for first, end, name in shots():
        dull = [i for i in blank if first <= i < end]
        bad = pops(frames, (first, end))
        if dull or bad:
            print(name, "flat:", (dull[0], dull[-1], len(dull)) if dull else "-", "pops:", bad[:12], len(bad))


def main():
    frames = load(sys.argv[1])
    if "planted" in sys.argv:
        frames = frames.copy()
        frames[1000], frames[2000] = 0, 255 - frames[2000]
    report(frames)


main()
