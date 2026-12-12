"""Blank frames, one-frame flashes and jumps in a rendered section: python tools/scan.py <frames dir> <first frame>. Needs ffmpeg.

It first corrupts a copy of one frame and reports on that, to show it can fail. Cuts and fast moves show up as spikes: look at each.
"""

import subprocess
import sys

import numpy as np

WIDE, TALL = 320, 180


def load(folder, first):
    command = ["ffmpeg", "-v", "error", "-start_number", str(first), "-i", f"{folder}/%05d.jpg", "-vf", f"scale={WIDE}:{TALL},format=gray", "-f", "rawvideo", "-"]
    raw = subprocess.run(command, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, TALL, WIDE).astype(float)


def report(frames, first):
    steps = np.abs(np.diff(frames, axis=0)).mean((1, 2))
    spikes = [(first + i + 1, round(float(v), 1)) for i, v in enumerate(steps) if v > 1.0 and v > 2.6 * np.median(steps[max(0, i - 6):i + 7])]
    flashes = []
    for i in range(1, len(frames) - 1):
        near = min(steps[i - 1], steps[i])
        if near > 3 and near > 2.2 * np.abs(frames[i + 1] - frames[i - 1]).mean():
            flashes.append(first + i)
    flat = [first + i for i, frame in enumerate(frames) if frame.std() < 3]
    print("spikes", spikes, "\nflashes", flashes, "\nflat", flat, "\nmost black %", round(100 * max((f < 16).mean() for f in frames), 1))


START = int(sys.argv[2])
FRAMES = load(sys.argv[1], START)
PLANTED = FRAMES.copy()
PLANTED[len(FRAMES) // 2] = 0
print(f"{len(FRAMES)} frames. With frame {START + len(FRAMES) // 2} blanked on purpose:")
report(PLANTED, START)
print("\nAs rendered:")
report(FRAMES, START)
